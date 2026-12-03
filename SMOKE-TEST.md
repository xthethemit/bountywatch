# Smoke test — 2 Dec 2026 (local foundation)

Environment: Python 3.12.3, stdlib only, run from the repo root.

## Unit tests
```
$ python3 -m unittest discover -s tests -v
test_deadline_change_is_material ... ok
test_no_change ... ok
test_scope_change_is_material ... ok
test_cosmetic_change_is_not_material ... ok
Ran 4 tests — OK
```

## Live pages (real public program pages)
```
$ python -m bountywatch add https://dannywallet.com/bug-bounty/ --name danny-wallet
Added danny-wallet -> https://dannywallet.com/bug-bounty/
$ python -m bountywatch check danny-wallet
## danny-wallet — https://dannywallet.com/bug-bounty/
Baseline snapshot saved (46 lines).
$ python -m bountywatch check danny-wallet
## danny-wallet — https://dannywallet.com/bug-bounty/
No changes.

$ python -m bountywatch add https://www.mozilla.org/en-US/security/bug-bounty/ --name mozilla-bug-bounty
$ python -m bountywatch check mozilla-bug-bounty
Baseline snapshot saved (118 lines).
$ python -m bountywatch check mozilla-bug-bounty
No changes.
```

Honest failure note: `https://immunefi.com/bug-bounty/` failed to fetch
(`IncompleteRead` — the server closed the chunked response early for the
stdlib client). The error was reported per-target and did not affect other
targets; the target was removed from the example watchlist. JS-heavy /
hostile-to-stdlib pages are a documented limitation in the README.

## Controlled-change fixture (against the real Danny Wallet snapshot)
Fixture A — scope + deadline lines appended to the snapshot text:
```
## danny-wallet — https://dannywallet.com/bug-bounty/
**MATERIAL CHANGE** — categories: deadline, scope

### Hunk [deadline, scope]
+ Out of scope: the mobile apps are excluded from this program.
+ Submissions close on December 20, 2026.
has_material: True
```

Fixture B — cosmetic-only change (one punctuation mark):
```
## danny-wallet — https://dannywallet.com/bug-bounty/
Cosmetic changes only.

### Hunk [cosmetic]
- Danny Wallet
+ Danny Wallet!
has_material: False
```

Result: fetch → extract → snapshot → hash short-circuit → diff →
classification → report all verified end-to-end.

---

# Smoke test — 3 Dec 2026 (Tahap B local completion)

Environment: Python 3.12.3, stdlib only, run from the repo root.

## Unit tests (expanded)
```
$ python3 -m unittest discover -s tests
Ran 22 tests — OK
```
16 differ/classifier tests (was 4): rules, reward and safe-harbor
categories, multi-category hunks, mixed material+cosmetic hunks,
insert-only and delete-only hunks, ISO-date deadlines, the public
`classify_lines` API, and Markdown report rendering. Plus 6 tests for
the new HTML report (statuses, summary counts, XSS escaping of page
content).

## `--watch` daemon mode (live, interval 3s, killed by timeout after 3 passes)
```
$ timeout 9 python3 -u -m bountywatch check danny-wallet --watch --interval 3
[bountywatch] watch mode: checking every 3s — Ctrl+C to stop.

=== check at 2026-12-03T11:31:28+00:00 ===
## danny-wallet — https://dannywallet.com/bug-bounty/
No changes.

=== check at 2026-12-03T11:31:32+00:00 ===
## danny-wallet — https://dannywallet.com/bug-bounty/
No changes.

=== check at 2026-12-03T11:31:37+00:00 ===
(exit 124 — the timeout kill, expected; Ctrl+C exits cleanly in a terminal)
```

## HTML report output (live, both watchlist targets)
```
$ python3 -m bountywatch check --html /tmp/bountywatch-report.html
## danny-wallet — https://dannywallet.com/bug-bounty/
No changes.

## mozilla-bug-bounty — https://www.mozilla.org/en-US/security/bug-bounty/
No changes.

HTML report written to /tmp/bountywatch-report.html
```
The generated file is a single self-contained HTML document
(`<title>BountyWatch check report</title>`) with one card per target —
2 cards for the 2-target watchlist.
