"""Key-fact extraction for BountyBoard.

From the same normalized text lines the foundation's extractor produces,
pull the facts a hunter scans for first: the page title, the lines that
mention deadlines, and the lines that mention rewards. Category matching
reuses bountywatch.differ.classify_lines so both apps share one
definition of a deadline / reward mention.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from bountywatch.differ import classify_lines

MAX_MENTIONS = 5


@dataclass
class Facts:
    title: str
    line_count: int
    deadline_mentions: list[str] = field(default_factory=list)
    reward_mentions: list[str] = field(default_factory=list)


def extract_facts(title: str, lines: list[str]) -> Facts:
    """Extract deadline / reward mention lines (capped, in page order)."""
    facts = Facts(title=title, line_count=len(lines))
    for line in lines:
        categories = classify_lines([line])
        if "deadline" in categories and len(facts.deadline_mentions) < MAX_MENTIONS:
            facts.deadline_mentions.append(line)
        if "reward" in categories and len(facts.reward_mentions) < MAX_MENTIONS:
            facts.reward_mentions.append(line)
    return facts
