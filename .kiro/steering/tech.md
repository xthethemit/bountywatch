# Tech steering — BountyWatch

## Stack
- Python 3.10+, **standard library only** (urllib, html.parser, difflib,
  hashlib, json). No pip installs, no build step.
- Entry point: `python -m bountywatch …` with a `targets.json` watchlist
  in the repo root.

## Key decisions
- **Normalized text snapshots, not raw HTML.** HTML is reduced to visible
  text lines (script/style stripped, whitespace collapsed) before hashing
  and diffing, so markup churn does not masquerade as a content change.
- **SHA-256 short-circuit.** If the normalized-text hash is unchanged,
  the check ends — diffing only runs on real changes.
- **Line diff + keyword classification.** `difflib.SequenceMatcher`
  produces hunks; each hunk is scanned with weighted keyword patterns
  for four material categories: deadline, scope, rules, reward.
  Priority order when rendering: deadline, scope, rules, reward.
- **Snapshots as JSON** under `data/snapshots/<target>.json` (runtime
  data, git-ignored). One file per target keeps the tool trivially
  inspectable and cron-friendly.
- **Alerts**: console + optional user-owned webhook
  (`BOUNTYWATCH_WEBHOOK_URL`). Webhook failures never fail a run.

## Non-goals (v0.1)
- No JavaScript rendering; pages that require JS are out of scope for
  the stdlib core (noted honestly in the README).
- Scheduling is deliberately thin: cron / Task Scheduler, or the
  built-in `check --watch --interval` loop (implemented 3 Dec 2026) —
  no daemon framework, no service manager integration.
