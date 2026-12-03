"""Unit tests for the HTML check report (stdlib unittest)."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from bountywatch.differ import diff_lines  # noqa: E402
from bountywatch.htmlreport import TargetOutcome, render_html_report  # noqa: E402


def _outcome(status, **kw):
    base = dict(name="example", url="https://example.com/bug-bounty",
                status=status, fetched_at="2026-12-03T00:00:00+00:00")
    base.update(kw)
    return TargetOutcome(**base)


class TestHtmlReport(unittest.TestCase):
    def test_unchanged_outcome(self):
        html = render_html_report([_outcome("unchanged")], "2026-12-03T00:00:00+00:00")
        self.assertIn("No changes", html)
        self.assertIn("example", html)
        self.assertTrue(html.startswith("<!DOCTYPE html>"))

    def test_baseline_outcome(self):
        html = render_html_report([_outcome("baseline", line_count=42)],
                                  "2026-12-03T00:00:00+00:00")
        self.assertIn("Baseline saved", html)
        self.assertIn("42 lines", html)

    def test_material_outcome_shows_categories_and_lines(self):
        report = diff_lines(["Out of scope: the marketing site."],
                            ["In scope: the marketing site."])
        html = render_html_report([_outcome("changed", report=report)],
                                  "2026-12-03T00:00:00+00:00")
        self.assertIn("MATERIAL CHANGE", html)
        self.assertIn("scope", html)
        self.assertIn("In scope: the marketing site.", html)

    def test_error_outcome(self):
        html = render_html_report([_outcome("error", error="boom")],
                                  "2026-12-03T00:00:00+00:00")
        self.assertIn("ERROR: boom", html)

    def test_page_content_is_escaped(self):
        report = diff_lines(["plain"], ["<script>alert(1)</script> scope"])
        html = render_html_report([_outcome("changed", report=report)],
                                  "2026-12-03T00:00:00+00:00")
        self.assertNotIn("<script>alert(1)</script>", html)
        self.assertIn("&lt;script&gt;", html)

    def test_summary_counts(self):
        outcomes = [
            _outcome("unchanged"),
            _outcome("changed", report=diff_lines(["a $1 bounty"], ["a $2 bounty"])),
            _outcome("error", error="x"),
        ]
        html = render_html_report(outcomes, "2026-12-03T00:00:00+00:00")
        self.assertIn("3 target(s)", html)
        self.assertIn("1 material", html)
        self.assertIn("1 error(s)", html)


if __name__ == "__main__":
    unittest.main()
