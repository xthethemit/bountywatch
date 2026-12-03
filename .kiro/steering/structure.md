# Structure steering — BountyWatch foundation + two apps (Skeleton Crew)

One shared foundation, two distinct applications. The foundation package
is `bountywatch/` (minus its CLI); the apps are the BountyWatch CLI and
`bountyboard/`.

```
bountywatch/               SHARED FOUNDATION + App 1
  __init__.py      package version
  fetcher.py       HTTPS fetch, honest User-Agent        [foundation]
  extract.py       HTML -> normalized visible-text lines [foundation]
  store.py         snapshot JSON load/save + SHA-256     [foundation]
  differ.py        line diff + material classification   [foundation]
  alert.py         console + optional webhook alerts     [foundation]
  htmlreport.py    self-contained HTML check report      [app 1]
  __main__.py      APP 1 CLI: add / list / check [--watch] [--html]
bountyboard/               APP 2 — aggregate + publish
  __init__.py      package version
  facts.py         key-fact extraction (title, deadline/reward mentions)
  board.py         board building + change status vs the snapshot store
  render.py        self-contained HTML board + JSON index renderers
  __main__.py      APP 2 CLI: build [--targets] [--out] [--index]
  README.md        app-2 readme
  tests/           app-2 unit tests (stdlib unittest)
targets.json       the shared watchlist (name + url) both apps read
data/snapshots/    shared runtime snapshots (git-ignored)
board/             generated BountyBoard output (git-ignored)
tests/             foundation + app-1 unit tests (stdlib unittest)
.kiro/             steering + specs — NEVER git-ignored; this folder is
                   part of the deliverable (built-with-Kiro evidence)
```

## The two applications
- **BountyWatch** (monitor + alert): `python -m bountywatch check` —
  diffs every watched page against its snapshot, alerts only on material
  change; `--watch` loops on an interval; `--html` also writes the HTML
  check report.
- **BountyBoard** (aggregate + publish): `python -m bountyboard build` —
  fetches every watched page, extracts key facts, marks each program's
  change status from the same snapshot store, and publishes one HTML
  board + JSON index.

## Conventions
- Every module is stdlib-only; adding a third-party import needs a
  steering update here first.
- Functions that touch the network live only in `fetcher.py` and the
  webhook branch of `alert.py`; everything else is pure and unit-testable.
- Snapshot JSON keys stay stable: name, url, title, fetched_at, sha256,
  lines.
- Both apps share `targets.json` and `data/snapshots/`; a BountyBoard
  build refreshes baselines with the same semantics as a BountyWatch
  check, so the two apps never disagree about status.
