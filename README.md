# humanizer

[![ci](https://github.com/bhushanasati25/humanizer/actions/workflows/ci.yml/badge.svg)](https://github.com/bhushanasati25/humanizer/actions/workflows/ci.yml)

A Claude Agent Skill that strips AI writing tells out of prose.

Most "humanizer" prompts are banned-word filters. They swap out `delve`, delete a few em dashes, and hand back text that dodges the checklist while still reading hollow. This one works in a different order: cut what isn't load-bearing, replace vague claims with specifics, and only then fix the verbal habits. The deepest tell isn't vocabulary, it's a sentence that would still be true if the topic were something else.

## What it does

The skill loads automatically when Claude is writing or revising prose you'll publish as your own words: emails, README files, cover letters, blog posts, PR descriptions, documentation. It also triggers when you say something "sounds like AI."

Five-step pass:

1. Delete sentences that survive topic substitution
2. Replace abstractions with numbers, names, versions, and consequences
3. Fix the surface tells
4. Vary sentence rhythm
5. Check that consecutive paragraphs don't open the same way

Applied to a typical AI-drafted project description:

```text
This project is not just a caching layer, it's a comprehensive solution
designed to seamlessly enhance your application's performance. It plays a
crucial role in reducing latency and boasts a robust, cutting-edge
architecture. Whether you're a startup or an enterprise, it empowers your
team to unlock significant performance gains.
```

```text
An in-process cache for Postgres query results. It memoizes reads behind
a TTL and invalidates on write, which removes the round trip that
dominated request time. Built for one workload: read-heavy dashboards
that tolerate thirty seconds of staleness.
```

The first paragraph could describe any caching project ever written. The second could only describe this one. That substitution test is the whole method; the phrase cleanup is just what's left over.

## What it won't do

Two failure modes are ruled out explicitly.

The first is overcorrection. Humanizer prompts usually swing into performed casualness: fragments for punch, "Here's the thing," rhetorical questions inserted for texture, contractions forced into formal documents. That reads as someone imitating a person, which is its own tell. A precise, formal paragraph is not evidence of a machine.

The second is register collapse. Resumes and technical docs get the tightening but keep their formality. Blog posts get the rhythm work. The skill treats these differently instead of flattening everything toward one "human" voice.

It also won't make claims true. On a resume or an application, tighter phrasing can quietly turn an unverifiable claim into a confident one. The skill flags those rather than polishing them.

## Install

**Claude Code.** Clone into your personal skills directory. The folder name should stay `humanizer` to match the `name` field in the frontmatter:

```bash
git clone https://github.com/bhushanasati25/humanizer.git ~/.claude/skills/humanizer
```

For a single project instead, use `.claude/skills/humanizer` in the repo root. Start a new session and type `/humanizer` to confirm it loaded; every installed skill gets a slash command named after its folder.

**claude.ai.** Download [`humanizer.skill`](https://github.com/bhushanasati25/humanizer/releases/latest/download/humanizer.skill) from the latest release and upload it in your skill settings. Building it yourself works too: zip the repo contents and rename the archive to `humanizer.skill`.

**ChatGPT, or any model without skill support.** [`PROMPT.md`](PROMPT.md) is the skill compressed to fit an instructions field. Paste the block into custom instructions or a system prompt. It carries the method and the high-signal tells; the full catalog stays behind in `references/tells.md`, so it catches less than the skill proper.

## Checking a draft

`scripts/tell_check.py` flags the mechanical tells with line numbers. Stdlib only, no install, Python 3.9+.

```bash
python scripts/tell_check.py draft.md
python scripts/tell_check.py draft.md --strict   # fail on medium severity too
cat draft.md | python scripts/tell_check.py -
```

Sample output:

```
   3  [high  ] negative-parallelism   is not just a monitoring tool, it's
        The 'not X, it's Y' frame. Say what it is.
   4  [high  ] weasel-attribution     Studies show
        Name the source or drop the claim.
   -  [medium] flat-rhythm            18 sentences, mean 7 words, stdev 3.6
        Sentence lengths are clustered. Break one short, let one run long.
```

Beyond phrase matching it computes three things that are hard to see by eye: sentence-length variance, repeated paragraph openers, and em-dash density. Fenced code blocks, inline code, and URLs are masked before scanning, so a variable named `robust` won't trip the puffery rule.

Exit code is 1 on any high-severity finding, which makes it usable as a pre-commit hook or a CI step. With the [pre-commit](https://pre-commit.com) framework, that's:

```yaml
repos:
  - repo: https://github.com/bhushanasati25/humanizer
    rev: v0.1.1
    hooks:
      - id: tell-check
```

Known limitation: it has no way to tell that a phrase is quoted as an example rather than used. Running it on `SKILL.md` or `references/tells.md` produces dozens of findings, all of them correct and all of them irrelevant.

## Layout

```
humanizer/
├── SKILL.md                    # pass order, high-signal tells, register rules
├── references/
│   └── tells.md                # full catalog by category, with before/after rewrites
└── scripts/
    ├── tell_check.py           # linter
    └── test_tell_check.py      # 23 tests, stdlib unittest
```

`SKILL.md` loads whenever the skill triggers. `references/tells.md` loads only when a thorough edit pass calls for it, which keeps the always-on context cost small.

## Source

The pattern catalog is built from [Wikipedia:Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing), maintained by WikiProject AI Cleanup, along with its talk-page archives, which are more useful than the page itself for knowing which signals have decayed. That page is licensed CC BY-SA 4.0. The text here is reorganized and rewritten, and the before/after examples are original, but the underlying observations are theirs.

Worth repeating their own caveat: no single item in the catalog proves anything. Humans use em dashes. Humans write in threes. The signals are useful in combination and in context, never as a single-strike test.

The vocabulary section perishes fast. `delve` is spent, `underscore` is fading. Treat the word lists as dated and the structural patterns as durable.

## Tests

```bash
python -m unittest discover -s scripts -p "test_*.py" -v
```

The suite covers detection and false positives in roughly equal measure. A linter that cries wolf gets ignored, and an ignored linter is worse than no linter.

## License

MIT.
