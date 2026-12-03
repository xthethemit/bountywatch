# Tasks — Board Publisher (BountyBoard)

## Done (local build, 3 Dec 2026)
- [x] 1. Fact extraction reusing the foundation classifier
      (`bountyboard/facts.py`: title, deadline/reward mentions, cap 5)
      _Requirements: 2.1–2.4_
- [x] 2. Board builder with shared-store change status
      (`bountyboard/board.py`: new / unchanged / changed-cosmetic /
      changed-material / error; injectable fetcher for tests)
      _Requirements: 1.1–1.2, 3.1–3.6_
- [x] 3. Self-contained HTML board renderer (escaped, inline CSS)
      _Requirements: 4.1, 4.3_
- [x] 4. JSON index renderer
      _Requirements: 4.2_
- [x] 5. CLI `build` with --targets / --out / --index
      _Requirements: 1.1, 1.3, 4.4_
- [x] 6. Unit tests: facts, board (fake fetcher + temp store), render
      (16 tests, bountyboard/tests/)
- [x] 7. Live smoke build against the repo watchlist (2 real targets);
      evidence in SMOKE-TEST-BOARD.md
- [x] 8. App README (bountyboard/README.md) + root README two-app pass

## Final stage (with the rest of the submission)
- [ ] 9. Publish the generated board alongside the public repo
      (optional demo artifact)
