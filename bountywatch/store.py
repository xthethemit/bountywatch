"""Snapshot storage: one JSON file per target under data/snapshots/.

A snapshot keeps the full normalized text (for diffing), its SHA-256 hash
(for the cheap no-change check), the page title and the fetch time.
"""

from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

SNAPSHOT_DIR = Path(__file__).resolve().parent.parent / "data" / "snapshots"


def _slug(name: str) -> str:
    return re.sub(r"[^a-z0-9-]+", "-", name.lower()).strip("-")


def content_hash(lines: list[str]) -> str:
    return hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest()


def load_snapshot(name: str) -> dict | None:
    path = SNAPSHOT_DIR / f"{_slug(name)}.json"
    if not path.exists():
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def save_snapshot(name: str, url: str, title: str, lines: list[str], fetched_at: str) -> dict:
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    snapshot = {
        "name": name,
        "url": url,
        "title": title,
        "fetched_at": fetched_at,
        "sha256": content_hash(lines),
        "lines": lines,
    }
    path = SNAPSHOT_DIR / f"{_slug(name)}.json"
    path.write_text(json.dumps(snapshot, indent=2, ensure_ascii=False), encoding="utf-8")
    return snapshot
