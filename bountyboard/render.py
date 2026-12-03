"""Renderers for BountyBoard: one self-contained HTML board + a JSON index.

The HTML is a single file with inline CSS and no external assets, so it
can be published anywhere (GitHub Pages, a static host, an email
attachment). All page-derived text is html.escape()d — program pages are
untrusted input.
"""

from __future__ import annotations

import html

from .board import BoardEntry

_STATUS_LABELS = {
    "new": "New baseline",
    "unchanged": "Unchanged",
    "changed-cosmetic": "Changed (cosmetic)",
    "changed-material": "Changed — MATERIAL",
    "error": "Error",
}

_CSS = """
body { font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 64rem;
       padding: 0 1rem; color: #1a1a1a; }
h1 { font-size: 1.5rem; } .meta { color: #666; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(19rem, 1fr));
        gap: 1rem; }
.card { border: 1px solid #ccc; border-radius: 8px; padding: 1rem; }
.card h2 { font-size: 1.05rem; margin: 0 0 0.25rem; }
.chip { display: inline-block; padding: 0.1rem 0.5rem; border-radius: 999px;
        font-size: 0.78rem; font-weight: 600; background: #e8f5e9; }
.chip.changed-material { background: #b3261e; color: #fff; }
.chip.changed-cosmetic { background: #f9ab00; }
.chip.new { background: #bbdefb; }
.chip.error { background: #b3261e; color: #fff; }
.facts { font-size: 0.85rem; margin: 0.5rem 0 0; padding-left: 1.1rem; }
.small { color: #666; font-size: 0.8rem; }
"""


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _render_card(entry: BoardEntry) -> str:
    label = _STATUS_LABELS.get(entry.status, entry.status)
    parts = ['<article class="card">']
    heading = entry.title or entry.name
    parts.append(f"<h2>{_esc(heading)}</h2>")
    parts.append(f'<p class="small">{_esc(entry.name)} — '
                 f'<a href="{_esc(entry.url)}">{_esc(entry.url)}</a></p>')
    parts.append(f'<p><span class="chip {entry.status}">{_esc(label)}</span>')
    if entry.categories:
        parts.append(f" <span>categories: {_esc(', '.join(entry.categories))}</span>")
    parts.append("</p>")
    if entry.error:
        parts.append(f"<p>ERROR: {_esc(entry.error)}</p>")
    if entry.facts:
        mentions = ([("⏰", line) for line in entry.facts.deadline_mentions]
                    + [("💰", line) for line in entry.facts.reward_mentions])
        if mentions:
            parts.append('<ul class="facts">')
            for icon, line in mentions:
                parts.append(f"<li>{icon} {_esc(line)}</li>")
            parts.append("</ul>")
    when = entry.fetched_at
    if entry.previous_fetched_at and entry.status.startswith("changed"):
        when = f"changed since snapshot of {entry.previous_fetched_at}; seen {when}"
    parts.append(f'<p class="small">Last checked: {_esc(when)}</p>')
    parts.append("</article>")
    return "\n".join(parts)


def render_board_html(entries: list[BoardEntry], generated_at: str) -> str:
    """Render the full board document for one build."""
    material = sum(1 for e in entries if e.status == "changed-material")
    cards = "\n".join(_render_card(e) for e in entries)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>BountyBoard — watched bounty programs</title>
<style>{_CSS}</style>
</head>
<body>
<h1>BountyBoard</h1>
<p class="meta">Generated {html.escape(generated_at)} — {len(entries)} program(s),
{material} with material changes.</p>
<div class="grid">
{cards}
</div>
</body>
</html>
"""


def board_index(entries: list[BoardEntry], generated_at: str) -> dict:
    """Machine-readable index of the same board (JSON-serializable)."""
    programs = []
    for e in entries:
        programs.append({
            "name": e.name,
            "url": e.url,
            "title": e.title,
            "status": e.status,
            "categories": e.categories,
            "last_checked": e.fetched_at,
            "previous_snapshot": e.previous_fetched_at,
            "deadline_mentions": e.facts.deadline_mentions if e.facts else [],
            "reward_mentions": e.facts.reward_mentions if e.facts else [],
            "error": e.error,
        })
    return {"generated_at": generated_at, "programs": programs}
