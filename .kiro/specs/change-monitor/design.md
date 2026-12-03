# Design — Change Monitor

## Overview
A batch CLI pipeline: for each watchlist target, fetch → extract →
hash-compare → (diff + classify) → store → alert/report. Stateless
between runs except for the snapshot JSON files, which makes it safe
under cron and trivial to reason about.

## Components

### Fetcher (`fetcher.py`)
- `fetch(url, fetched_at) -> FetchResult{url, status, html, fetched_at}`
- urllib with a default SSL context, 30s timeout, honest User-Agent.

### Extractor (`extract.py`)
- `extract_text(html) -> (title, lines)`
- html.parser subclass that skips script/style/noscript/svg/head,
  inserts line breaks at block tags, collapses whitespace, drops empty
  lines. Deterministic output for unchanged input.

### Store (`store.py`)
- `load_snapshot(name)`, `save_snapshot(...)`, `content_hash(lines)`
- One JSON per target under `data/snapshots/`, keyed by a slug of the
  target name.

### Differ (`differ.py`)
- `diff_lines(old, new) -> DiffReport{changed, hunks[]}`
- SequenceMatcher opcodes → hunks of removed/added lines; each hunk is
  classified by the category pattern table (deadline, scope, rules,
  reward — regexes, case-insensitive).
- `render_report(name, url, report) -> str` produces the Markdown
  report with `[category]` / `[cosmetic]` hunk labels.

### Alerter (`alert.py`)
- `alert(name, message, material)` — console line always; webhook POST
  (JSON) only when material and `BOUNTYWATCH_WEBHOOK_URL` is set.

### CLI (`__main__.py`)
- argparse subcommands: `add`, `list`, `check [name]`.
- `check_target()` orchestrates one target end-to-end and returns its
  report; per-target exceptions are caught and rendered as ERROR
  sections so one dead page cannot kill the run.

## Data model
Snapshot JSON: `{name, url, title, fetched_at, sha256, lines[]}`.
Watchlist JSON: `[{name, url}]`.

## Correctness notes
- The hash short-circuit guarantees an unchanged page can never produce
  a false diff.
- Classification is deliberately conservative: it labels hunks, it does
  not hide them — cosmetic hunks still appear in the report, just
  without an alert.
