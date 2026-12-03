# Requirements — Board Publisher (BountyBoard)

## Introduction
BountyBoard is the second application built on the BountyWatch
foundation. Where BountyWatch *monitors and alerts*, BountyBoard
*aggregates and publishes*: it reads the same watchlist, fetches every
program page, extracts the key facts a hunter scans for, marks each
program's change status from the shared snapshot store, and publishes
one self-contained HTML board plus a JSON index.

## Requirements

### Requirement 1: Board building
**User story:** As a hunter, I want one command that builds a board of
all my watched programs, so that I can see the whole portfolio at a
glance instead of running per-program checks.

#### Acceptance criteria
1. WHEN the user runs `python -m bountyboard build` THEN the tool reads
   the shared `targets.json` watchlist and processes every target.
2. WHEN a target's page cannot be fetched THEN the board still builds,
   that program's entry shows status `error` with the failure message,
   and the remaining programs are unaffected.
3. WHEN the watchlist is missing or empty THEN the tool refuses with a
   clear message and a non-zero exit code.

### Requirement 2: Key-fact extraction
**User story:** As a hunter, I want each board card to show the facts I
scan for first — deadlines and rewards — so that I do not have to open
every program page.

#### Acceptance criteria
1. WHEN a program page is extracted THEN its card shows the page title.
2. WHEN the page text mentions deadlines (dates, closing language) THEN
   up to five of those lines appear on the card as deadline mentions.
3. WHEN the page text mentions rewards (amounts, bounties, payouts)
   THEN up to five of those lines appear on the card as reward mentions.
4. Deadline / reward matching SHALL reuse the foundation's classifier
   (`bountywatch.differ.classify_lines`) so both apps share one
   definition of a mention.

### Requirement 3: Change status from the shared store
**User story:** As a hunter, I want each card to tell me whether the
program changed since the last snapshot — and whether the change is
material — so that the board doubles as a change radar.

#### Acceptance criteria
1. WHEN no snapshot exists for a program THEN its status is `new` and a
   baseline snapshot is saved.
2. WHEN the fetched text hash equals the snapshot hash THEN the status
   is `unchanged`.
3. WHEN the text changed and the diff contains a material category
   (deadline / scope / rules / reward) THEN the status is
   `changed-material` and the categories are listed.
4. WHEN the text changed with no material category THEN the status is
   `changed-cosmetic`.
5. WHEN a status is `changed-*` THEN the card shows the timestamp of
   the snapshot it changed since.
6. Building a board SHALL refresh the snapshot store with the same
   semantics as a BountyWatch `check`, so both apps agree on status.

### Requirement 4: Publishing outputs
**User story:** As a hunter, I want the board as a single portable HTML
file plus a machine-readable index, so that I can publish it anywhere
and feed it to other tools.

#### Acceptance criteria
1. WHEN a build completes THEN one self-contained HTML file is written
   (inline CSS, no external assets) with one card per program.
2. WHEN a build completes THEN a JSON index is written with, per
   program: name, url, title, status, categories, last-checked time,
   previous snapshot time, deadline mentions, reward mentions, error.
3. ALL page-derived text in the HTML output SHALL be escaped — program
   pages are untrusted input.
4. Output paths SHALL be configurable via `--out` / `--index`, and the
   watchlist via `--targets`.
