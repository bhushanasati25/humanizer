"""Tests for tell_check.

Two things matter roughly equally here: that real tells get caught, and that
ordinary writing does not light up. A linter with a high false-positive rate
gets ignored, and an ignored linter is worse than none.
"""

import unittest

from tell_check import HIGH, check


def rules(text: str) -> set:
    return {f.rule for f in check("<test>", text)}


class TestDetection(unittest.TestCase):
    def test_negative_parallelism_with_but(self):
        self.assertIn(
            "negative-parallelism",
            rules("This is not just a linter but a philosophy of writing."),
        )

    def test_negative_parallelism_without_but(self):
        self.assertIn(
            "negative-parallelism",
            rules("It's not a monitoring tool, it's a platform."),
        )

    def test_negative_parallelism_across_a_line_wrap(self):
        wrapped = "The system is not just a cache,\nit's a full storage layer."
        self.assertIn("negative-parallelism", rules(wrapped))

    def test_throat_clearing(self):
        self.assertIn("throat-clearing", rules("It's important to note that it fails."))

    def test_weasel_attribution(self):
        self.assertIn("weasel-attribution", rules("Studies show that this works."))

    def test_filler_transition_at_sentence_start(self):
        self.assertIn("filler-transition", rules("It broke. Moreover, it broke again."))

    def test_filler_transition_opening_a_paragraph_after_a_heading(self):
        # Headings don't end in sentence punctuation, so the lookbehind
        # alone never fires here; the line anchor has to catch it.
        md = "## Results\n\nMoreover, the cache helped.\n"
        self.assertIn("filler-transition", rules(md))

    def test_significance_tail(self):
        self.assertIn(
            "significance-tail",
            rules("Latency fell 40%, demonstrating the value of the cache."),
        )

    def test_false_range(self):
        self.assertIn(
            "false-range", rules("Services range from consulting to support.")
        )

    def test_leftover_machinery(self):
        self.assertIn("leftover-machinery", rules("Done. I hope this helps!"))

    def test_unfilled_template_slot(self):
        self.assertIn("leftover-machinery", rules("Contact [Your Name] to proceed."))

    def test_bolded_label_bullet(self):
        md = "- **Performance:** The system is fast.\n- **Safety:** The system is safe.\n"
        self.assertIn("bolded-label-bullet", rules(md))

    def test_emoji_heading(self):
        self.assertIn("emoji-heading", rules("# Getting started \U0001F680\n"))

    def test_flat_rhythm(self):
        flat = " ".join(f"The team shipped release number {i} on time." for i in range(12))
        self.assertIn("flat-rhythm", rules(flat))


class TestFalsePositives(unittest.TestCase):
    def test_plain_prose_is_clean(self):
        text = (
            "The migration ran for six hours. Two indexes had to be rebuilt "
            "afterward because the online build timed out on the largest table. "
            "We caught it in staging first, which is the only reason the "
            "production window held.\n"
        )
        self.assertEqual(rules(text), set())

    def test_fenced_code_is_ignored(self):
        text = "Normal line.\n\n```python\nrobust = 'not just a value, but more'\n```\n"
        self.assertEqual(rules(text), set())

    def test_inline_code_is_ignored(self):
        self.assertEqual(rules("Set `robust = True` in the config."), set())

    def test_urls_are_ignored(self):
        self.assertEqual(rules("See https://example.com/robust-seamless-guide"), set())

    def test_legitimate_not_only_across_sentences_is_not_flagged(self):
        # Sentence boundary between them, so this is not the parallelism frame.
        self.assertNotIn(
            "negative-parallelism",
            rules("It did not just fail. But recovery worked."),
        )

    def test_short_text_skips_density_heuristics(self):
        self.assertNotIn("rule-of-three", rules("Fast, cheap, and good."))

    def test_em_dashes_in_code_blocks_are_not_counted(self):
        prose = "word " * 210 + "end.\n"
        code = "```\n" + ("x — y — z\n" * 30) + "```\n"
        self.assertNotIn("em-dash-density", rules(prose + "\n" + code))


class TestExitBehavior(unittest.TestCase):
    def test_severity_is_assigned(self):
        findings = check("<test>", "It's important to note that this failed.")
        self.assertTrue(any(f.severity == HIGH for f in findings))

    def test_line_numbers_are_one_indexed(self):
        findings = check("<test>", "Clean line.\nStudies show it works.\n")
        weasel = [f for f in findings if f.rule == "weasel-attribution"]
        self.assertEqual(weasel[0].line, 2)


if __name__ == "__main__":
    unittest.main()
