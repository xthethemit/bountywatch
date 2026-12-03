"""Diffing + material-change classification.

A raw text diff is noisy. BountyWatch classifies every changed hunk by
weighted keywords so a hunter is alerted when a *scope*, *rules*,
*deadline* or *reward* line moves — and not when a footer word changes.

Categories (checked in this priority order):
  deadline — dates and closing language ("closes", "deadline", "ends on")
  scope    — in/out of scope, eligible assets, exclusions
  rules    — policy, safe harbor, disclosure, testing rules
  reward   — bounty amounts, rewards, payouts
Anything else is cosmetic.
"""

from __future__ import annotations

import difflib
import re
from dataclasses import dataclass, field

CATEGORY_PATTERNS: dict[str, list[str]] = {
    "deadline": [
        r"\bdeadline\b", r"\bcloses?\b", r"\bclosing\b", r"\bends? on\b",
        r"\bsubmit by\b", r"\b\d{1,2} (jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)",
        r"\b(january|february|march|april|may|june|july|august|september|october|november|december)\b",
        r"\b20\d{2}-\d{2}-\d{2}\b",
    ],
    "scope": [
        r"\bin scope\b", r"\bout of scope\b", r"\bscope\b", r"\beligib",
        r"\bexcluded\b", r"\bexclusion", r"\bassets?\b", r"\bdomains?\b",
    ],
    "rules": [
        r"\brules?\b", r"\bpolicy\b", r"\bsafe harbou?r\b", r"\bdisclos",
        r"\bprohibit", r"\bnot allowed\b", r"\btesting\b",
    ],
    "reward": [
        r"\$\s?\d", r"\bbounty\b", r"\bbounties\b", r"\brewards?\b",
        r"\bpayout", r"\bpaid\b", r"\bup to\b",
    ],
}

_COMPILED = {
    category: [re.compile(p, re.IGNORECASE) for p in patterns]
    for category, patterns in CATEGORY_PATTERNS.items()
}


@dataclass
class Hunk:
    removed: list[str] = field(default_factory=list)
    added: list[str] = field(default_factory=list)
    categories: list[str] = field(default_factory=list)

    @property
    def material(self) -> bool:
        return bool(self.categories)


@dataclass
class DiffReport:
    changed: bool
    hunks: list[Hunk] = field(default_factory=list)

    @property
    def material_hunks(self) -> list[Hunk]:
        return [h for h in self.hunks if h.material]

    @property
    def has_material(self) -> bool:
        return any(h.material for h in self.hunks)


def _classify(lines: list[str]) -> list[str]:
    found: list[str] = []
    for category, patterns in _COMPILED.items():
        if any(p.search(line) for line in lines for p in patterns):
            found.append(category)
    return found


def classify_lines(lines: list[str]) -> list[str]:
    """Public wrapper: which material categories appear in these lines?

    Shared with BountyBoard's fact extraction so both apps agree on what
    counts as a deadline / scope / rules / reward mention.
    """
    return _classify(lines)


def diff_lines(old: list[str], new: list[str]) -> DiffReport:
    """Line-diff two snapshots and classify each changed hunk."""
    if old == new:
        return DiffReport(changed=False)
    matcher = difflib.SequenceMatcher(a=old, b=new, autojunk=False)
    hunks: list[Hunk] = []
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        removed = old[i1:i2]
        added = new[j1:j2]
        hunks.append(Hunk(removed=removed, added=added,
                          categories=_classify(removed + added)))
    return DiffReport(changed=True, hunks=hunks)


def render_report(name: str, url: str, report: DiffReport) -> str:
    """Human-readable Markdown report for one target."""
    out = [f"## {name} — {url}"]
    if not report.changed:
        out.append("No changes.")
        return "\n".join(out)
    material = report.material_hunks
    if material:
        cats = sorted({c for h in material for c in h.categories})
        out.append(f"**MATERIAL CHANGE** — categories: {', '.join(cats)}")
    else:
        out.append("Cosmetic changes only.")
    for hunk in report.hunks:
        label = f"[{', '.join(hunk.categories)}]" if hunk.categories else "[cosmetic]"
        out.append(f"\n### Hunk {label}")
        for line in hunk.removed:
            out.append(f"- {line}")
        for line in hunk.added:
            out.append(f"+ {line}")
    return "\n".join(out)
