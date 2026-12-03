"""Unit tests for BountyBoard board building (stdlib unittest).

Uses a fake fetcher and a temporary snapshot dir — no network, and the
real data/snapshots/ store is never touched.
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from bountywatch import store  # noqa: E402
from bountywatch.fetcher import FetchResult  # noqa: E402
from bountyboard.board import build_board, build_entry  # noqa: E402

PAGE_V1 = """<html><head><title>Example Program</title></head><body>
<h1>Example Program</h1>
<p>Out of scope: the marketing site.</p>
<p>Submissions close on December 10, 2026.</p>
<p>Rewards up to $1,000.</p>
</body></html>"""

PAGE_V2_COSMETIC = PAGE_V1.replace("Example Program</h1>", "Example Program!</h1>")
PAGE_V2_MATERIAL = PAGE_V1.replace("Out of scope: the marketing site.",
                                   "In scope: the marketing site.")

TARGET = {"name": "example", "url": "https://example.com/bug-bounty"}
NOW = "2026-12-03T00:00:00+00:00"


def fake_fetch(pages):
    def _fetch(url, fetched_at):
        html = pages[url]
        if isinstance(html, Exception):
            raise html
        return FetchResult(url=url, status=200, html=html, fetched_at=fetched_at)
    return _fetch


class TestBoard(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self._old_dir = store.SNAPSHOT_DIR
        store.SNAPSHOT_DIR = Path(self._tmp.name)

    def tearDown(self):
        store.SNAPSHOT_DIR = self._old_dir
        self._tmp.cleanup()

    def test_first_build_is_new_with_facts(self):
        entry = build_entry(TARGET, NOW, fake_fetch({TARGET["url"]: PAGE_V1}))
        self.assertEqual(entry.status, "new")
        self.assertEqual(entry.title, "Example Program")
        self.assertTrue(entry.facts.deadline_mentions)
        self.assertTrue(entry.facts.reward_mentions)

    def test_second_build_unchanged(self):
        fetch = fake_fetch({TARGET["url"]: PAGE_V1})
        build_entry(TARGET, NOW, fetch)
        entry = build_entry(TARGET, NOW, fetch)
        self.assertEqual(entry.status, "unchanged")
        self.assertEqual(entry.previous_fetched_at, NOW)

    def test_cosmetic_change(self):
        build_entry(TARGET, NOW, fake_fetch({TARGET["url"]: PAGE_V1}))
        entry = build_entry(TARGET, NOW, fake_fetch({TARGET["url"]: PAGE_V2_COSMETIC}))
        self.assertEqual(entry.status, "changed-cosmetic")
        self.assertEqual(entry.categories, [])

    def test_material_change(self):
        build_entry(TARGET, NOW, fake_fetch({TARGET["url"]: PAGE_V1}))
        entry = build_entry(TARGET, NOW, fake_fetch({TARGET["url"]: PAGE_V2_MATERIAL}))
        self.assertEqual(entry.status, "changed-material")
        self.assertIn("scope", entry.categories)

    def test_fetch_error_becomes_error_entry(self):
        entry = build_entry(TARGET, NOW,
                            fake_fetch({TARGET["url"]: RuntimeError("boom")}))
        self.assertEqual(entry.status, "error")
        self.assertIn("boom", entry.error)

    def test_build_board_multiple_targets(self):
        targets = [TARGET, {"name": "other", "url": "https://other.example/bb"}]
        pages = {TARGET["url"]: PAGE_V1, "https://other.example/bb": PAGE_V1}
        entries = build_board(targets, NOW, fake_fetch(pages))
        self.assertEqual([e.name for e in entries], ["example", "other"])
        self.assertTrue(all(e.status == "new" for e in entries))


if __name__ == "__main__":
    unittest.main()
