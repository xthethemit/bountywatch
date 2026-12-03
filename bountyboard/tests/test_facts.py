"""Unit tests for BountyBoard fact extraction (stdlib unittest)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bountyboard.facts import MAX_MENTIONS, extract_facts  # noqa: E402


class TestFacts(unittest.TestCase):
    def test_title_and_line_count(self):
        facts = extract_facts("Example Program", ["a", "b", "c"])
        self.assertEqual(facts.title, "Example Program")
        self.assertEqual(facts.line_count, 3)

    def test_deadline_mentions(self):
        lines = ["Welcome.", "Submissions close on December 20, 2026.", "Footer."]
        facts = extract_facts("t", lines)
        self.assertEqual(facts.deadline_mentions,
                         ["Submissions close on December 20, 2026."])

    def test_reward_mentions(self):
        lines = ["Rewards up to $5,000 for critical issues.", "Nothing here."]
        facts = extract_facts("t", lines)
        self.assertEqual(facts.reward_mentions,
                         ["Rewards up to $5,000 for critical issues."])

    def test_no_mentions(self):
        facts = extract_facts("t", ["Just prose.", "More prose."])
        self.assertEqual(facts.deadline_mentions, [])
        self.assertEqual(facts.reward_mentions, [])

    def test_mentions_capped(self):
        lines = [f"Submissions close on December {d}, 2026." for d in range(1, 10)]
        facts = extract_facts("t", lines)
        self.assertEqual(len(facts.deadline_mentions), MAX_MENTIONS)


if __name__ == "__main__":
    unittest.main()
