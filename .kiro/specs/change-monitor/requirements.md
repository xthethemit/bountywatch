# Requirements — Change Monitor (core feature)

## Introduction
BountyWatch watches public bug bounty program pages and alerts the user
when a page changes materially (scope, rules, deadline, reward), so a
hunter never hunts against stale program terms.

## Requirements

### Requirement 1: Watchlist management
**User story:** As a hunter, I want to register the program pages I hunt,
so that the tool monitors exactly my targets.

#### Acceptance criteria
1. WHEN the user runs `add <url> --name <name>` THEN the target is stored
   in `targets.json` and confirmed on the console.
2. WHEN the user adds a name that already exists THEN the tool refuses
   and leaves the watchlist unchanged.
3. WHEN the user runs `list` THEN all targets are shown with their last
   snapshot time, or "no snapshot yet".

### Requirement 2: Snapshot capture
**User story:** As a hunter, I want each check to record the page as it
is now, so that changes can be measured against a baseline.

#### Acceptance criteria
1. WHEN `check` runs for a target with no snapshot THEN the tool fetches
   the page, extracts normalized visible text, stores a snapshot
   (text + SHA-256 + timestamp) and reports "baseline saved".
2. WHEN the fetched page's normalized hash equals the stored hash THEN
   the tool reports "No changes" and does not diff.
3. WHEN a fetch fails THEN the tool reports the error for that target
   and continues with the remaining targets.

### Requirement 3: Material-change classification
**User story:** As a hunter, I want alerts only for changes that affect
my hunting decisions, so that I can trust and keep the alerts on.

#### Acceptance criteria
1. WHEN a changed hunk mentions scope terms (in scope, out of scope,
   eligible, excluded) THEN it is classified MATERIAL with category
   `scope`.
2. WHEN a changed hunk mentions dates or closing language THEN it is
   classified MATERIAL with category `deadline`.
3. WHEN a changed hunk mentions policy, safe harbor or disclosure terms
   THEN it is classified MATERIAL with category `rules`.
4. WHEN a changed hunk mentions amounts, bounties or payouts THEN it is
   classified MATERIAL with category `reward`.
5. WHEN no changed hunk matches any category THEN the change is reported
   as cosmetic and no material alert is raised.

### Requirement 4: Alerting and reporting
**User story:** As a hunter, I want a readable report and an immediate
alert on material change, wherever I already receive messages.

#### Acceptance criteria
1. WHEN a check completes THEN a Markdown report per target is printed,
   listing each hunk with its category label and -/+ lines.
2. WHEN a material change is detected AND `BOUNTYWATCH_WEBHOOK_URL` is
   set THEN a JSON alert is POSTed to that webhook.
3. WHEN webhook delivery fails THEN the check still completes and the
   failure is noted on the console.
