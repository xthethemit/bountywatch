# Tasks — Change Monitor

## Done (local foundation, 2 Dec 2026)
- [x] 1. Project scaffold: package layout, CLI skeleton, LICENSE, README draft
- [x] 2. Fetcher with honest User-Agent and timeout
- [x] 3. HTML → normalized text extractor (stdlib html.parser)
- [x] 4. Snapshot store (JSON + SHA-256 short-circuit)
- [x] 5. Line differ with material classification (deadline/scope/rules/reward)
- [x] 6. Markdown report rendering + console alert
- [x] 7. Optional webhook alert (BOUNTYWATCH_WEBHOOK_URL)
- [x] 8. Smoke test against live public program pages + controlled-change fixture

## Done (local completion, 3 Dec 2026)
- [x] 10. `--watch` interval mode for hands-free monitoring
      (`check --watch --interval <seconds>`, Ctrl+C exits cleanly)
      _Requirements: 2.1_
- [x] 11. Expanded unit tests for differ/classifier edge cases
      (rules/reward/safe-harbor categories, multi-category and mixed
      hunks, insert/delete-only hunks, ISO dates, report rendering —
      16 differ tests in tests/)
      _Requirements: 3.1–3.5_
- [x] 12. HTML summary report alongside the Markdown report
      (`bountywatch/htmlreport.py`; `check --html <path>`; 6 tests)
      _Requirements: 4.1_
- [x] 13. README final pass with the real material-change report example
      (from the live Danny Wallet snapshot fixture in SMOKE-TEST.md)
      _Requirements: 4.1_

## To do in the Kiro live session (app.kiro.dev)
- [ ] 9. Review this spec inside Kiro; refine requirements/design with
       Kiro's spec workflow and record accepted changes here
       _Requirements: 1–4 (review pass)_
- [ ] 13b. Demo screenshot for the README (capture during the live
       session / demo recording)
       _Requirements: 4.1_

## Final stage (after Kiro session)
- [ ] 14. Publish public GitHub repo with `/.kiro` visible at root
- [ ] 15. Record demo video (<3 min) and publish on YouTube
- [ ] 16. Submit the Devpost Kiroween form (Skeleton Crew) before
       5 Dec 2026 05:00 WIB
