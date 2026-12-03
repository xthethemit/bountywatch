"""Board building: fetch every watchlist program, extract its facts,
and mark its change status against the shared snapshot store.

Status vocabulary (shared with the renderers):
  new               — no snapshot existed; a baseline was just saved
  unchanged         — normalized-text hash identical to the snapshot
  changed-cosmetic  — text changed, no material category in the diff
  changed-material  — text changed and the diff hits deadline / scope /
                      rules / reward (categories listed on the entry)
  error             — the fetch or extraction failed for this target

Building a board also refreshes the snapshot store (same semantics as a
BountyWatch check), so the two apps stay consistent views of one store.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable

from bountywatch import store
from bountywatch.differ import diff_lines
from bountywatch.extract import extract_text
from bountywatch.fetcher import FetchResult, fetch

from .facts import Facts, extract_facts


@dataclass
class BoardEntry:
    name: str
    url: str
    status: str  # new | unchanged | changed-cosmetic | changed-material | error
    fetched_at: str = ""
    previous_fetched_at: str | None = None
    categories: list[str] = field(default_factory=list)
    facts: Facts | None = None
    error: str | None = None

    @property
    def title(self) -> str:
        return self.facts.title if self.facts else ""


def build_entry(target: dict, fetched_at: str,
                fetch_fn: Callable[[str, str], FetchResult] = fetch) -> BoardEntry:
    """Build one board entry; failures become status="error", never raise."""
    name, url = target["name"], target["url"]
    try:
        result = fetch_fn(url, fetched_at)
        title, lines = extract_text(result.html)
    except Exception as exc:
        return BoardEntry(name=name, url=url, status="error",
                          fetched_at=fetched_at, error=str(exc))

    facts = extract_facts(title, lines)
    previous = store.load_snapshot(name)

    if previous is None:
        store.save_snapshot(name, url, title, lines, result.fetched_at)
        return BoardEntry(name=name, url=url, status="new",
                          fetched_at=result.fetched_at, facts=facts)

    if previous["sha256"] == store.content_hash(lines):
        return BoardEntry(name=name, url=url, status="unchanged",
                          fetched_at=result.fetched_at,
                          previous_fetched_at=previous["fetched_at"], facts=facts)

    report = diff_lines(previous["lines"], lines)
    store.save_snapshot(name, url, title, lines, result.fetched_at)
    if report.has_material:
        categories = sorted({c for h in report.material_hunks for c in h.categories})
        status = "changed-material"
    else:
        categories = []
        status = "changed-cosmetic"
    return BoardEntry(name=name, url=url, status=status,
                      fetched_at=result.fetched_at,
                      previous_fetched_at=previous["fetched_at"],
                      categories=categories, facts=facts)


def build_board(targets: list[dict], fetched_at: str,
                fetch_fn: Callable[[str, str], FetchResult] = fetch) -> list[BoardEntry]:
    return [build_entry(t, fetched_at, fetch_fn) for t in targets]
