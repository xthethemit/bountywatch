# BountyBoard

**The publish half of the BountyWatch foundation.** BountyWatch watches
program pages and alerts on material change; BountyBoard takes the same
watchlist and publishes the whole portfolio as **one self-contained HTML
board plus a JSON index** — every program's title, deadline mentions,
reward mentions, and change status at a glance.

Part of the Kiroween 2026 **Skeleton Crew** entry: one shared foundation
(`bountywatch/` fetcher / extractor / snapshot store / differ), two
distinct applications on top of it. See the root `README.md` and the
spec in `/.kiro/specs/board-publisher/`.

## Run it

```bash
# from the repo root, using the same targets.json as BountyWatch
python -m bountyboard build

# custom locations
python -m bountyboard build --targets my-targets.json \
                            --out board/board.html \
                            --index board/board.json
```

Output per program card:

- **Status chip** — `New baseline`, `Unchanged`, `Changed (cosmetic)`,
  `Changed — MATERIAL` (with the hit categories: deadline / scope /
  rules / reward), or `Error`.
- **Facts** — up to five deadline-mention lines (⏰) and five
  reward-mention lines (💰) lifted from the page's normalized text.
- **When** — last check time; for changed programs, the timestamp of the
  snapshot it changed since.

## How it relates to BountyWatch

Both apps read and write the same snapshot store (`data/snapshots/`), so
running a board build refreshes baselines exactly like a BountyWatch
`check` does — the board's statuses are the same facts BountyWatch would
alert on, presented for publishing instead of paging.

## Tests

```bash
python -m unittest discover -s bountyboard/tests -t .
```

## License

MIT — see the root `LICENSE`.
