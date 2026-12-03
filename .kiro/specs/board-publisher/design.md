# Design — Board Publisher (BountyBoard)

## Overview
A batch publisher pipeline over the BountyWatch foundation: for each
watchlist target, fetch → extract → extract facts → compare against the
shared snapshot store → render. Outputs are static artifacts (HTML +
JSON), so the board can be published on any static host and rebuilt on
any schedule (cron, CI, by hand).

## Components

### Facts (`bountyboard/facts.py`)
- `extract_facts(title, lines) -> Facts{title, line_count,
  deadline_mentions[], reward_mentions[]}`
- Each normalized line is classified with the foundation's
  `bountywatch.differ.classify_lines`; lines hitting the `deadline` or
  `reward` categories become mentions, capped at 5 per kind, in page
  order. Reusing the classifier keeps one shared definition of a
  mention across both apps.

### Board builder (`bountyboard/board.py`)
- `build_entry(target, fetched_at, fetch_fn=fetch) -> BoardEntry`
- `build_board(targets, fetched_at, fetch_fn=fetch) -> list[BoardEntry]`
- `BoardEntry{name, url, status, fetched_at, previous_fetched_at,
  categories[], facts, error}` with `status` in {new, unchanged,
  changed-cosmetic, changed-material, error}.
- Status logic mirrors BountyWatch's check exactly: no snapshot →
  save baseline, `new`; hash equal → `unchanged`; otherwise diff via
  `bountywatch.differ.diff_lines`, save the new snapshot, and label by
  `has_material`. Fetch/extract failures are caught per target and
  become `error` entries — one dead page cannot kill a build.
- The fetcher is injectable (`fetch_fn`) so unit tests run offline
  against canned pages.

### Renderers (`bountyboard/render.py`)
- `render_board_html(entries, generated_at) -> str` — one HTML
  document, inline CSS, card grid; status chips color-coded (material
  red, cosmetic amber, new blue, error red); all page text escaped.
- `board_index(entries, generated_at) -> dict` — the JSON index shape:
  `{generated_at, programs: [{name, url, title, status, categories,
  last_checked, previous_snapshot, deadline_mentions, reward_mentions,
  error}]}`.

### CLI (`bountyboard/__main__.py`)
- argparse subcommand: `build [--targets] [--out] [--index]`.
- Defaults: repo `targets.json`, `board/board.html`, `board/board.json`.
- Prints one summary line per program plus the output paths.

## Data model
Reads the shared watchlist `[{name, url}]` and the shared snapshot
store (`data/snapshots/<target>.json`, keys: name, url, title,
fetched_at, sha256, lines) — the same store BountyWatch maintains.

## Correctness notes
- The hash short-circuit is shared with BountyWatch, so an unchanged
  page can never show a phantom change on the board.
- A board build is also a monitoring pass: baselines advance exactly as
  they do under `bountywatch check`, by design (Requirement 3.6).
