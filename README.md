# BountyWatch Foundation — BountyWatch + BountyBoard

**One foundation, two applications** for bug bounty hunters who track
many programs at once. The shared foundation snapshots program pages,
extracts their normalized text, diffs snapshots, and classifies changes
as **material** (scope / rules / deadline / reward) or cosmetic. Two
distinct apps sit on top of it:

| App | Shape | What it does |
|---|---|---|
| **BountyWatch** | monitor + alert | Diffs every watched page on each check and alerts you only when something material changes, so you never hunt against stale program terms. |
| **BountyBoard** | aggregate + publish | Publishes the whole watchlist as one self-contained HTML board + JSON index — every program's key facts and change status at a glance. |

Built with [Kiro](https://kiro.dev) for **Kiroween 2026**, **Skeleton
Crew** category — the category is about building multiple distinct
applications from one shared foundation ("skeleton crew"), which is
exactly the structure above. The `/.kiro` folder in this repo holds the
steering files and specs the project was built from; it is part of the
deliverable and is never git-ignored.

## Why

Program pages change silently. Scope expands, an asset drops out of
scope, a deadline moves, a reward table is edited — and nobody emails
the researchers. Hunters burn days on out-of-scope assets or miss
freshly in-scope ones. The foundation turns "remember to re-read the
program page" into an alert (BountyWatch) and a portfolio view
(BountyBoard).

## The foundation

```
targets.json ──► fetch ──► extract visible text ──► SHA-256 changed?
                                                      │ no ──► "unchanged"
                                                      │ yes
                                                      ▼
                                          line diff + classify hunks
                                          (deadline / scope / rules /
                                           reward = MATERIAL)
                                                      │
                                                      ▼
                                    store new snapshot ──► apps consume
```

- **Zero dependencies.** Python 3.10+ standard library only
  (`urllib`, `html.parser`, `difflib`, `hashlib`, `json`).
- **Normalized text snapshots** — markup churn never fakes a content
  change; a SHA-256 short-circuit skips diffing unchanged pages.
- **One shared store.** Both apps read the same `targets.json` and
  `data/snapshots/`, so they never disagree about a program's status.

Package map: `bountywatch/fetcher.py` (HTTPS fetch, honest User-Agent),
`extract.py` (HTML → normalized text), `store.py` (snapshot JSON +
SHA-256), `differ.py` (diff + classification + report rendering),
`alert.py` (console + optional webhook).

## App 1 — BountyWatch (monitor + alert)

```bash
python -m bountywatch add https://example.com/bug-bounty --name example
python -m bountywatch list
python -m bountywatch check            # all targets, once
python -m bountywatch check example    # one target
python -m bountywatch check --watch --interval 3600   # daemon loop
python -m bountywatch check --html report.html        # + HTML report
```

A real material-change report (produced from the live Danny Wallet
snapshot with a controlled scope + deadline edit — full evidence in
`SMOKE-TEST.md`):

```
## danny-wallet — https://dannywallet.com/bug-bounty/
**MATERIAL CHANGE** — categories: deadline, scope

### Hunk [deadline, scope]
+ Out of scope: the mobile apps are excluded from this program.
+ Submissions close on December 20, 2026.
```

Console alerts are always on. For a push alert on material changes,
point `BOUNTYWATCH_WEBHOOK_URL` at any JSON webhook you own (a
Telegram/Discord/Slack gateway, ntfy, etc.):

```bash
BOUNTYWATCH_WEBHOOK_URL=https://your-gateway.example/hook python -m bountywatch check
```

## App 2 — BountyBoard (aggregate + publish)

```bash
python -m bountyboard build                       # board/board.html + board/board.json
python -m bountyboard build --out board.html --index board.json
```

Each program card shows the page title, up to five deadline mentions
and five reward mentions lifted from the page text, and a status chip —
`New baseline`, `Unchanged`, `Changed (cosmetic)`, or
`Changed — MATERIAL` with its categories and the snapshot it changed
since. Live example (3 Dec 2026, this repo's watchlist): Danny Wallet's
card surfaces its real reward tiers — "Critical … up to $10,000",
"High … $1,000–$5,000" — straight from the program page. See
`bountyboard/README.md` and `SMOKE-TEST-BOARD.md`.

## How it was built with Kiro (spec-driven workflow)

The repo was developed spec-first in Kiro's workflow; the artifacts
live in `/.kiro` and are the real working documents, not decoration:

- `/.kiro/steering/` — `product.md` (who/why/principles), `tech.md`
  (stack + key decisions), `structure.md` (the two-app layout and
  conventions above).
- `/.kiro/specs/change-monitor/` — requirements (EARS-style acceptance
  criteria), design, and tasks for BountyWatch; completed tasks are
  checked off in `tasks.md`.
- `/.kiro/specs/board-publisher/` — the same trio for BountyBoard.

The workflow per app: steering sets the constraints → requirements pin
the behavior → design maps components to the foundation → tasks are
implemented and tested against the acceptance criteria.

## Tests

```bash
python -m unittest discover -s tests                  # foundation + BountyWatch (22)
python -m unittest discover -s bountyboard/tests -t . # BountyBoard (16)
```

## Honest limitations

- Pages that only render with JavaScript are not readable by the stdlib
  fetcher; both apps report what the raw HTML contains. Some
  chunked-response servers also break the stdlib client (documented in
  `SMOKE-TEST.md`).
- Classification is keyword-based: it labels every changed hunk and
  never hides one, but nav boilerplate can surface among BountyBoard
  "mentions", and a human should still read a material diff before
  acting.

## License

MIT — see [LICENSE](LICENSE).
