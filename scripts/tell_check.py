#!/usr/bin/env python3
"""Flag mechanical AI writing tells in a text or Markdown file.

This is a backstop for the humanizer skill, not a judge. Every rule here is
a pattern that correlates with generated text, and every one of them has
legitimate uses. Read the findings as candidates for revision. A clean run
does not mean the writing is good, and a noisy run does not mean it is bad.

Usage:
    python scripts/tell_check.py draft.md
    python scripts/tell_check.py draft.md other.md --quiet
    cat draft.md | python scripts/tell_check.py -

Exit codes:
    0  no findings above the fail threshold
    1  findings at 'high' severity (or 'medium' with --strict)
    2  bad usage / unreadable file
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
from dataclasses import dataclass
from pathlib import Path

HIGH, MED, LOW = "high", "medium", "low"

# (rule name, severity, pattern, note)
RULES: list[tuple[str, str, re.Pattern, str]] = [
    (
        "negative-parallelism",
        HIGH,
        re.compile(r"\bnot (?:just|only|merely|simply)\b[^.!?]{0,70}?\bbut\b", re.I),
        "State the positive claim and stop.",
    ),
    (
        "negative-parallelism",
        HIGH,
        re.compile(
            r"\b(?:is|are|was|were|it(?:'|\u2019)?s) not\b[^.!?]{0,70}?,\s*"
            r"(?:it(?:'|\u2019)?s|they(?:'|\u2019)?re|is|are)\b",
            re.I,
        ),
        "The 'not X, it's Y' frame. Say what it is.",
    ),
    (
        "throat-clearing",
        HIGH,
        re.compile(
            r"\b(?:it(?:'|\u2019)?s|it is) (?:important|worth) (?:to note|noting|remembering|mentioning)\b"
            r"|\bno discussion would be complete\b",
            re.I,
        ),
        "Delete the phrase, keep the sentence.",
    ),
    (
        "weasel-attribution",
        HIGH,
        re.compile(
            r"\b(?:studies show|research suggests|experts (?:say|agree)|it has been described as"
            r"|(?:some|many) (?:critics|observers|analysts|experts) (?:argue|note|say|believe)"
            r"|many believe|widely regarded as|is considered to be)\b",
            re.I,
        ),
        "Name the source or drop the claim.",
    ),
    (
        "filler-transition",
        MED,
        re.compile(
            r"(?:^|(?<=[.!?]\s))\s*(?:Moreover|Furthermore|Additionally|In conclusion"
            r"|In summary|To sum up|All in all|In essence|Ultimately|Notably|Importantly)\b",
            re.M,
        ),
        "Spacer, not a transition. Cut it or replace with a real logical connective.",
    ),
    (
        "puffery",
        MED,
        re.compile(
            r"\b(?:pivotal|groundbreaking|transformative|seamless(?:ly)?|robust"
            r"|cutting-edge|state-of-the-art|world-class|game-chang\w+|unparalleled"
            r"|best-in-class|revolutioniz\w+)\b",
            re.I,
        ),
        "Delete it. If the sentence loses no information, it was puffery.",
    ),
    (
        "significance-tail",
        MED,
        re.compile(
            r",\s*(?:underscoring|highlighting|reflecting|emphasizing|showcasing"
            r"|demonstrating|cementing|solidifying|illustrating|signaling)\b",
            re.I,
        ),
        "Participle tail that restates the sentence. Cut from the comma.",
    ),
    (
        "false-range",
        MED,
        re.compile(r"\b(?:rang(?:e|es|ing)|everything) from\b[^.!?]{0,60}?\bto\b", re.I),
        "Implies a spectrum where none exists. List the actual items.",
    ),
    (
        "ai-vocabulary",
        MED,
        re.compile(
            r"\b(?:delve|delving|tapestry|testament to|myriad|plethora|boasts"
            r"|ever-evolving|fast-paced|deep dive|holistic|multifaceted|meticulous(?:ly)?"
            r"|intricate|embark|elevate your|unlock the|harness the|foster a)\b",
            re.I,
        ),
        "Perishable list, but these still read as generated.",
    ),
    (
        "copula-inflation",
        LOW,
        re.compile(r"\b(?:serves as|stands as|marks a|represents a)\b", re.I),
        "Consider 'is'.",
    ),
    (
        "hedge-stack",
        LOW,
        re.compile(r"\b(?:may potentially|could possibly|might perhaps|somewhat likely)\b", re.I),
        "One hedge is enough.",
    ),
    (
        "leftover-machinery",
        HIGH,
        re.compile(
            r"\b(?:I hope this helps|let me know if you (?:need|have)|feel free to reach out"
            r"|as an AI language model)\b|\[(?:Your Name|Company|insert[^\]]*)\]",
            re.I,
        ),
        "Chat scaffolding or an unfilled template slot survived into the draft.",
    ),
    (
        "curly-quotes",
        LOW,
        re.compile(r"[\u2018\u2019\u201c\u201d]"),
        "Straight quotes are the safer default in plain text and code contexts.",
    ),
    (
        "bolded-label-bullet",
        MED,
        re.compile(r"^[ \t]*[-*+][ \t]+\*\*[^*\n]{1,50}\*\*[ \t]*:?[ \t]+\S", re.M),
        "If the sentence after the label restates the label, write prose instead.",
    ),
]

FENCE = re.compile(r"^\s*(?:```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")
URL = re.compile(r"https?://\S+")
LINK_TARGET = re.compile(r"\]\([^)]*\)")
SENT_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z\"'(])")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF]")
TRIPLET = re.compile(r"\b([A-Za-z]{4,}), ([A-Za-z]{4,}),? and ([A-Za-z]{4,})\b")


@dataclass
class Finding:
    line: int
    severity: str
    rule: str
    text: str
    note: str


def mask(line: str) -> str:
    """Blank out spans where a match would be a false positive."""
    for pat in (INLINE_CODE, URL, LINK_TARGET):
        line = pat.sub(lambda m: " " * len(m.group(0)), line)
    return line


def strip_fences(lines: list[str]) -> list[str]:
    """Replace fenced code block contents with blanks, preserving line numbers."""
    out, inside = [], False
    for raw in lines:
        if FENCE.match(raw):
            inside = not inside
            out.append("")
            continue
        out.append("" if inside else raw)
    return out


def scan_lines(lines: list[str]) -> list[Finding]:
    """Phrase rules run over the whole masked text so they survive line wrapping.

    Markdown prose is hard-wrapped, so 'not just a tool, it's a platform' is
    routinely split across two lines. Scanning line by line silently misses
    those. Offsets map back to line numbers via the newline count before them.
    """
    findings = []
    masked = "\n".join(mask(ln) for ln in lines)

    for rule, sev, pat, note in RULES:
        for m in pat.finditer(masked):
            hit = " ".join(m.group(0).split())
            if not hit:
                continue
            line_no = masked.count("\n", 0, m.start()) + 1
            findings.append(Finding(line_no, sev, rule, hit, note))

    for i, raw in enumerate(lines, start=1):
        h = HEADING.match(raw)
        if h:
            title = h.group(2)
            if EMOJI.search(title):
                findings.append(
                    Finding(i, MED, "emoji-heading", title.strip(), "Drop the emoji.")
                )
            words = [w for w in re.findall(r"[A-Za-z][\w'-]*", title) if len(w) > 3]
            if len(words) >= 3 and sum(w[0].isupper() for w in words) / len(words) > 0.75:
                findings.append(
                    Finding(i, LOW, "title-case-heading", title.strip(), "Sentence case reads less generated.")
                )
    return findings


def prose_blocks(lines: list[str]) -> list[str]:
    """Paragraphs of running prose: no headings, bullets, tables, or blank lines."""
    paras, buf = [], []
    for raw in lines:
        s = raw.strip()
        skip = not s or s.startswith(("#", "-", "*", "+", ">", "|")) or re.match(r"^\d+\.", s)
        if skip:
            if buf:
                paras.append(" ".join(buf))
                buf = []
        else:
            buf.append(mask(s))
    if buf:
        paras.append(" ".join(buf))
    return paras


def scan_structure(lines: list[str]) -> list[Finding]:
    findings = []
    paras = prose_blocks(lines)
    # Density metrics run on the same masked view as the phrase rules, so
    # em dashes and words inside code blocks never enter the ratios.
    prose_text = "\n".join(mask(ln) for ln in lines)

    sentences = [s for p in paras for s in SENT_SPLIT.split(p) if len(s.split()) > 2]
    if len(sentences) >= 8:
        lengths = [len(s.split()) for s in sentences]
        sd = statistics.pstdev(lengths)
        if sd < 4.5:
            findings.append(
                Finding(
                    0, MED, "flat-rhythm",
                    f"{len(sentences)} sentences, mean {statistics.mean(lengths):.0f} words, stdev {sd:.1f}",
                    "Sentence lengths are clustered. Break one short, let one run long.",
                )
            )

    if len(paras) >= 4:
        openers: dict[str, int] = {}
        for p in paras:
            key = " ".join(p.split()[:2]).lower().strip(".,")
            openers[key] = openers.get(key, 0) + 1
        for key, n in openers.items():
            if n >= 3 and key:
                findings.append(
                    Finding(0, MED, "repeated-opener", f"{n} paragraphs start with '{key}'",
                            "Vary how paragraphs begin.")
                )

    words = len(prose_text.split())
    if words >= 200:
        per_k = prose_text.count("\u2014") / (words / 1000)
        if per_k > 4:
            findings.append(
                Finding(0, LOW, "em-dash-density", f"{per_k:.1f} per 1000 words",
                        "Reduce, don't purge. This signal has largely decayed.")
            )
        triplets = len(TRIPLET.findall(" ".join(paras)))
        if triplets / (words / 1000) > 3:
            findings.append(
                Finding(0, LOW, "rule-of-three", f"{triplets} 'X, Y, and Z' lists",
                        "Low-confidence heuristic. Check whether three is the true count.")
            )
    return findings


def check(path: str, text: str) -> list[Finding]:
    lines = strip_fences(text.splitlines())
    findings = scan_lines(lines) + scan_structure(lines)
    return sorted(findings, key=lambda f: (f.line, f.rule))


def main() -> int:
    ap = argparse.ArgumentParser(description="Flag mechanical AI writing tells.")
    ap.add_argument("paths", nargs="+", help="files to check, or - for stdin")
    ap.add_argument("--strict", action="store_true", help="fail on medium severity too")
    ap.add_argument("--quiet", action="store_true", help="counts only, no per-line output")
    args = ap.parse_args()

    total: dict[str, int] = {HIGH: 0, MED: 0, LOW: 0}
    for path in args.paths:
        try:
            text = sys.stdin.read() if path == "-" else Path(path).read_text(encoding="utf-8")
        except OSError as e:
            print(f"cannot read {path}: {e}", file=sys.stderr)
            return 2

        findings = check(path, text)
        label = "<stdin>" if path == "-" else path
        if not findings:
            print(f"{label}: clean")
            continue

        print(f"\n{label}")
        for f in findings:
            total[f.severity] += 1
            if args.quiet:
                continue
            loc = f"{f.line}" if f.line else "-"
            print(f"  {loc:>4}  [{f.severity:<6}] {f.rule:<22} {f.text}")
            print(f"        {f.note}")

    print(
        f"\n{total[HIGH]} high, {total[MED]} medium, {total[LOW]} low.  "
        "Findings are candidates, not commands."
    )
    threshold = total[HIGH] + (total[MED] if args.strict else 0)
    return 1 if threshold else 0


if __name__ == "__main__":
    sys.exit(main())
