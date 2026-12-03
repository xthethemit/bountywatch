# Product steering — BountyWatch

## Who it is for
Independent bug bounty hunters and small security teams who track many
programs at once and cannot re-read every program page every day.

## The problem
Bug bounty program pages change silently: scope expands or shrinks, rules
and safe-harbor wording are edited, deadlines move, reward tables are
adjusted. A hunter who misses a scope change may waste days on an
out-of-scope asset — or miss a newly in-scope asset that is still unpicked.
Platforms rarely notify researchers about page edits.

## What BountyWatch does
- Snapshots the public program pages a hunter chooses to watch.
- Diffs each new snapshot against the previous one.
- Classifies changes as **material** (scope / rules / deadline / reward)
  or **cosmetic**, and alerts only on material changes.
- Produces a readable Markdown report per check run.

## The crew (Skeleton Crew shape)
The foundation grew a second application, as the category intends —
two distinct apps from one crew of shared parts:

- **BountyWatch** — monitor + alert (this product).
- **BountyBoard** — aggregate + publish: the same watchlist rendered as
  one HTML board + JSON index, each program card showing key facts
  (title, deadline/reward mentions) and its change status from the same
  snapshot store. Spec: `/.kiro/specs/board-publisher/`.

## Principles
1. **Signal over noise** — an alert that fires on footer edits will be
   muted within a week. Material-only alerting is the core feature.
2. **Public pages only** — BountyWatch fetches pages the user lists; it
   never logs in, never scrapes behind authentication, and identifies
   itself with an honest User-Agent.
3. **Zero dependencies** — Python standard library only, so it runs
   anywhere Python 3.10+ runs and is trivial to audit.
4. **The user owns the watchlist** — no built-in target list is pushed
   on anyone; hunters add the programs they actually hunt.
