from __future__ import annotations

import unittest

from backend.ml.extraction.claim_extractor import split_sentences


class SplitSentencesTest(unittest.TestCase):
    def test_heading_without_full_stop_is_not_glued_to_next_sentence(self) -> None:
        text = "Acme Energy 2024 Sustainability Report\n\nAcme Energy reduced Scope 1 emissions by 30%."
        self.assertEqual(
            split_sentences(text),
            ["Acme Energy 2024 Sustainability Report", "Acme Energy reduced Scope 1 emissions by 30%."],
        )

    def test_windows_line_endings_also_mark_paragraphs(self) -> None:
        text = "Climate Report\r\n\r\nWe cut emissions by 10%."
        self.assertEqual(split_sentences(text)[-1], "We cut emissions by 10%.")

    def test_single_line_break_inside_a_sentence_is_joined(self) -> None:
        # PDF extraction wraps long sentences; a lone newline is not a boundary.
        text = "Acme reduced Scope 3 emissions\nby 18% since 2020. Next sentence."
        self.assertEqual(
            split_sentences(text),
            ["Acme reduced Scope 3 emissions by 18% since 2020.", "Next sentence."],
        )

    def test_blank_input(self) -> None:
        self.assertEqual(split_sentences("  \n\n  "), [])


if __name__ == "__main__":
    unittest.main()
