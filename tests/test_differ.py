"""Unit tests for the differ/classifier (stdlib unittest)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bountywatch.differ import classify_lines, diff_lines, render_report  # noqa: E402


class TestDiffer(unittest.TestCase):
    def test_no_change(self):
        lines = ["Scope: the web app.", "Rewards up to $5,000."]
        report = diff_lines(lines, list(lines))
        self.assertFalse(report.changed)
        self.assertFalse(report.has_material)

    def test_scope_change_is_material(self):
        old = ["Out of scope: the marketing site."]
        new = ["In scope: the marketing site."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        self.assertIn("scope", report.material_hunks[0].categories)

    def test_deadline_change_is_material(self):
        old = ["Submissions close on December 10, 2026."]
        new = ["Submissions close on December 20, 2026."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        self.assertIn("deadline", report.material_hunks[0].categories)

    def test_cosmetic_change_is_not_material(self):
        old = ["Welcome to our program page."]
        new = ["Welcome to our brand new program page."]
        report = diff_lines(old, new)
        self.assertTrue(report.changed)
        self.assertFalse(report.has_material)

    def test_rules_change_is_material(self):
        old = ["Disclosure: email reports to security@example.com."]
        new = ["Disclosure: reports are prohibited until further notice."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        self.assertIn("rules", report.material_hunks[0].categories)

    def test_reward_change_is_material(self):
        old = ["Critical vulnerabilities pay a bounty of $2,000."]
        new = ["Critical vulnerabilities pay a bounty of $4,000."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        self.assertIn("reward", report.material_hunks[0].categories)

    def test_safe_harbor_edit_is_rules(self):
        old = ["We offer safe harbor for good-faith testing."]
        new = ["Safe harbor no longer applies to automated testing."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        self.assertIn("rules", report.material_hunks[0].categories)

    def test_multi_category_hunk(self):
        old = ["Out of scope: mobile apps. Submissions close on December 10, 2026."]
        new = ["In scope: mobile apps. Submissions close on December 20, 2026."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        cats = report.material_hunks[0].categories
        self.assertIn("scope", cats)
        self.assertIn("deadline", cats)

    def test_mixed_material_and_cosmetic_hunks(self):
        old = ["Header line.", "Welcome to the program.", "Middle anchor.",
               "Rewards up to $1,000.", "Footer anchor."]
        new = ["Header line.", "Welcome to our program.", "Middle anchor.",
               "Rewards up to $9,000.", "Footer anchor."]
        report = diff_lines(old, new)
        self.assertTrue(report.changed)
        self.assertTrue(report.has_material)
        material = report.material_hunks
        cosmetic = [h for h in report.hunks if not h.material]
        self.assertEqual(len(material), 1)
        self.assertIn("reward", material[0].categories)
        self.assertTrue(cosmetic, "expected at least one cosmetic hunk")

    def test_insert_only_hunk(self):
        old = ["Scope: the web app."]
        new = ["Scope: the web app.", "Out of scope: third-party plugins."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        hunk = report.material_hunks[0]
        self.assertEqual(hunk.removed, [])
        self.assertEqual(len(hunk.added), 1)

    def test_delete_only_hunk(self):
        old = ["Scope: the web app.", "Submissions close on December 10, 2026."]
        new = ["Scope: the web app."]
        report = diff_lines(old, new)
        self.assertTrue(report.has_material)
        hunk = report.material_hunks[0]
        self.assertEqual(hunk.added, [])
        self.assertIn("deadline", hunk.categories)

    def test_empty_old_snapshot(self):
        report = diff_lines([], ["In scope: everything.", "Just a footer line."])
        self.assertTrue(report.changed)
        self.assertTrue(report.has_material)
        self.assertEqual(len(report.hunks), 1)

    def test_iso_date_counts_as_deadline(self):
        old = ["Program ends 2026-12-10."]
        new = ["Program ends 2026-12-24."]
        report = diff_lines(old, new)
        self.assertIn("deadline", report.material_hunks[0].categories)

    def test_classify_lines_public_api(self):
        self.assertEqual(classify_lines(["A plain footer line."]), [])
        self.assertIn("reward", classify_lines(["Payout is $500 per report."]))
        self.assertIn("scope", classify_lines(["Eligible assets are listed below."]))

    def test_render_report_material_header(self):
        old = ["Out of scope: the marketing site."]
        new = ["In scope: the marketing site."]
        text = render_report("example", "https://example.com/bb", diff_lines(old, new))
        self.assertIn("MATERIAL CHANGE", text)
        self.assertIn("scope", text)
        self.assertIn("- Out of scope: the marketing site.", text)
        self.assertIn("+ In scope: the marketing site.", text)

    def test_render_report_cosmetic_and_unchanged(self):
        old = ["Welcome to our program page."]
        new = ["Welcome to our brand new program page."]
        text = render_report("example", "https://example.com/bb", diff_lines(old, new))
        self.assertIn("Cosmetic changes only.", text)
        same = render_report("example", "https://example.com/bb",
                             diff_lines(old, list(old)))
        self.assertIn("No changes.", same)


if __name__ == "__main__":
    unittest.main()
