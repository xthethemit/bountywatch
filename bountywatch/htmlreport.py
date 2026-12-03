"""Concise HTML report for a BountyWatch check run.

One self-contained HTML file (inline CSS, no external assets): a summary
header plus one card per target with its status — baseline, unchanged,
cosmetic change, material change (with categories) or error — and the
changed lines. Everything is html.escape()d; page content is untrusted.
"""

from __future__ import annotations

import html
from dataclasses import dataclass

from .differ import DiffReport

_STATUS_LABELS = {
    "baseline": "Baseline saved",
    "unchanged": "No changes",
    "changed": "Changed",
    "error": "Error",
}

_CSS = """
body { font-family: system-ui, sans-serif; margin: 2rem auto; max-width: 60rem;
       padding: 0 1rem; color: #1a1a1a; }
h1 { font-size: 1.4rem; } .meta { color: #666; }
.card { border: 1px solid #ccc; border-radius: 8px; padding: 1rem; margin: 1rem 0; }
.chip { display: inline-block; padding: 0.1rem 0.5rem; border-radius: 999px;
        font-size: 0.8rem; font-weight: 600; background: #eee; }
.chip.material { background: #b3261e; color: #fff; }
.chip.changed { background: #f9ab00; }
.chip.error { background: #b3261e; color: #fff; }
.hunk { background: #fafafa; border-left: 3px solid #ccc; padding: 0.5rem 0.8rem;
        margin: 0.5rem 0; font-family: ui-monospace, monospace; font-size: 0.85rem;
        white-space: pre-wrap; word-break: break-word; }
.removed { color: #b3261e; } .added { color: #137333; }
"""


@dataclass
class TargetOutcome:
    """Structured result of checking one target (drives both renderers)."""

    name: str
    url: str
    status: str  # baseline | unchanged | changed | error
    fetched_at: str = ""
    report: DiffReport | None = None
    error: str | None = None
    line_count: int = 0

    @property
    def material(self) -> bool:
        return bool(self.report and self.report.has_material)

    @property
    def categories(self) -> list[str]:
        if not self.report:
            return []
        return sorted({c for h in self.report.material_hunks for c in h.categories})


def _esc(text: str) -> str:
    return html.escape(text, quote=True)


def _render_card(outcome: TargetOutcome) -> str:
    label = _STATUS_LABELS.get(outcome.status, outcome.status)
    chip_class = outcome.status
    if outcome.status == "changed" and outcome.material:
        label = "MATERIAL CHANGE"
        chip_class = "material"
    elif outcome.status == "changed":
        label = "Cosmetic changes only"
    parts = [
        '<section class="card">',
        f"<h2>{_esc(outcome.name)}</h2>",
        f'<p><a href="{_esc(outcome.url)}">{_esc(outcome.url)}</a></p>',
        f'<p><span class="chip {chip_class}">{_esc(label)}</span>',
    ]
    if outcome.categories:
        parts.append(f" <span>categories: {_esc(', '.join(outcome.categories))}</span>")
    parts.append("</p>")
    if outcome.status == "baseline":
        parts.append(f"<p>Baseline snapshot saved ({outcome.line_count} lines).</p>")
    if outcome.error:
        parts.append(f"<p>ERROR: {_esc(outcome.error)}</p>")
    if outcome.report:
        for hunk in outcome.report.hunks:
            hlabel = ", ".join(hunk.categories) if hunk.categories else "cosmetic"
            parts.append(f'<div class="hunk"><div>[{_esc(hlabel)}]</div>')
            for line in hunk.removed:
                parts.append(f'<div class="removed">- {_esc(line)}</div>')
            for line in hunk.added:
                parts.append(f'<div class="added">+ {_esc(line)}</div>')
            parts.append("</div>")
    parts.append("</section>")
    return "\n".join(parts)


def render_html_report(outcomes: list[TargetOutcome], generated_at: str) -> str:
    """Render the full HTML document for one check run."""
    material = sum(1 for o in outcomes if o.material)
    changed = sum(1 for o in outcomes if o.status == "changed")
    errors = sum(1 for o in outcomes if o.status == "error")
    cards = "\n".join(_render_card(o) for o in outcomes)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>BountyWatch check report</title>
<style>{_CSS}</style>
</head>
<body>
<h1>BountyWatch check report</h1>
<p class="meta">Generated {html.escape(generated_at)} — {len(outcomes)} target(s),
{changed} changed, {material} material, {errors} error(s).</p>
{cards}
</body>
</html>
"""
