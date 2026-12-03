# Smoke test — BountyBoard, 3 Dec 2026 (live build)

Environment: Python 3.12.3, stdlib only, run from the repo root against
the repo's real watchlist (`targets.json`: Danny Wallet + Mozilla).

## Unit tests
```
$ python3 -m unittest discover -s bountyboard/tests -t .
Ran 16 tests — OK
```
Facts extraction (5), board building with a fake fetcher + temporary
snapshot store (6: new → unchanged → changed-cosmetic →
changed-material lifecycle, per-target error isolation, multi-target),
renderers (5: HTML contents, escaping, material label, error entry,
JSON index structure + serializability).

## Live build (run twice — statuses stable)
```
$ python3 -m bountyboard build
- danny-wallet: unchanged
- mozilla-bug-bounty: unchanged
Board written to .../repo/board/board.html
Index written to .../repo/board/board.json

$ python3 -m bountyboard build        # second run, identical result
- danny-wallet: unchanged
- mozilla-bug-bounty: unchanged
```
Both pages were fetched live and compared against the snapshots
BountyWatch saved on 2 Dec 2026 (`previous_snapshot`:
2026-12-02T15:01:02Z / 15:01:28Z) — neither page changed in between, so
`unchanged` is the true status, and the second build confirms the
store/board stay consistent.

## Extracted facts (from board/board.json, excerpts)
- **danny-wallet** — title "Bug Bounty — Danny Wallet"; reward mentions
  include the program's real tiers: "Critical (key/fund compromise,
  RCE): up to $10,000." and "High (signing bypass, serious data
  exposure): $1,000–$5,000."; deadline mention: "Last updated:
  October 21, 2026".
- **mozilla-bug-bounty** — title "Security Bug Bounty Program —
  Mozilla"; reward mentions include its Client / Web Bug Bounty lines.

## Honest noise note
Keyword classification is literal: on nav-heavy pages, boilerplate can
surface as a "mention" (e.g. Mozilla's "Close Products menu" matched
the deadline pattern via "close", and repeated nav links appear among
reward mentions). Mentions are leads for a human scan, not verdicts —
the same documented limitation as the differ's classification.
