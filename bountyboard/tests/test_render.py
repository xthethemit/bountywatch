"""Unit tests for BountyBoard renderers (stdlib unittest)."""

import json
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bountyboard.board import BoardEntry  # noqa: E402
from bountyboard.facts import Facts  # noqa: E402
from bountyboard.render import board_index, render_board_html  # noqa: E402

NOW = "2026-12-03T00:00:00+00:00"


def _entry(status, **kw):
    base = dict(name="example", url="https://example.com/bb", status=status,
                fetched_at=NOW,
                facts=Facts(title="Example <Program>", line_count=3,
                            deadline_mentions=["Submissions close on December 10, 2026."],
                            reward_mentions=["Rewards up to $1,000."]))
    base.update(kw)
    return BoardEntry(**base)


class TestRender(unittest.TestCase):
    def test_html_board_contents(self):
        html = render_board_html([_entry("unchanged")], NOW)
        self.assertTrue(html.startswith("<!DOCTYPE html>"))
        self.assertIn("Unchanged", html)
        self.assertIn("Submissions close on December 10, 2026.", html)
        self.assertIn("Rewards up to $1,000.", html)

    def test_html_escapes_page_text(self):
        html = render_board_html([_entry("unchanged")], NOW)
        self.assertNotIn("Example <Program>", html)
        self.assertIn("Example &lt;Program&gt;", html)

    def test_material_status_label_and_categories(self):
        html = render_board_html(
            [_entry("changed-material", categories=["deadline", "scope"])], NOW)
        self.assertIn("Changed — MATERIAL", html)
        self.assertIn("deadline, scope", html)
        self.assertIn("1 with material changes", html)

    def test_error_entry(self):
        html = render_board_html([_entry("error", facts=None, error="boom")], NOW)
        self.assertIn("ERROR: boom", html)

    def test_index_structure_and_json(self):
        index = board_index([_entry("changed-material", categories=["scope"],
                                    previous_fetched_at="2026-12-01T00:00:00+00:00")], NOW)
        self.assertEqual(index["generated_at"], NOW)
        program = index["programs"][0]
        self.assertEqual(program["name"], "example")
        self.assertEqual(program["status"], "changed-material")
        self.assertEqual(program["categories"], ["scope"])
        self.assertEqual(program["previous_snapshot"], "2026-12-01T00:00:00+00:00")
        self.assertEqual(program["deadline_mentions"],
                         ["Submissions close on December 10, 2026."])
        json.dumps(index)  # must be JSON-serializable


if __name__ == "__main__":
    unittest.main()
