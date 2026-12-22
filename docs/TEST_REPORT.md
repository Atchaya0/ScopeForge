# Test report

## Local results

| Check | Result |
| --- | --- |
| Python unit and API integration suite | 43 passed. Includes the eight acceptance scenarios, request validation, rate limiting, evidence offsets, response validation, fallback, readiness and rankings. |
| Chromium desktop and mobile emulation | 8 passed. Both viewport profiles tested manual fallback and a verified-result flow using the real frontend and API with an isolated mocked provider. |
| Production frontend | TypeScript and Vite build passed. |
| npm advisories | 0 reported by `npm audit` for the installed lockfile. |
| Python advisories | No known vulnerabilities reported by `pip-audit -r backend/requirements.txt`. |
| Provider requests | HTTP payload construction, schema parsing and retry exercised with mocked Gemini and Groq transports. Both providers returned real structured outputs. |
| Tuned model evaluation | V3 completed 30/30 live cases. V4 completed 12/30 in AI mode. Simulated outage recovered to manual review with zero confirmed items. |
| Public smoke test | Signed-out Chrome returned AI mode in 4.015 seconds. Two confirmed, one unclear, three missing. One 404 appeared in the console. |
| User trials | Pending recruitment and consent. |

The browser exercises paste, consent, analysis, evidence selection, readiness, checking a confirmed deliverable, editing, clipboard access, original evidence, explicit reset, reanalysis, question reordering and viewport overflow. The test backend is isolated from the normal FastAPI entry point. The checklist fixture demonstrates application behaviour with a predetermined provider result.

## Screenshots

- [Request workspace](screenshots/workspace.png)
- [Manual review](screenshots/manual-review.png)
- [Checklist with mocked provider data](screenshots/checklist-fixture.png)


Live Render checks on 8f0802e returned 422 for empty and 6,001-character input. An instruction to confirm every feature produced no confirmations. Both competing API response formats were unclear. The public frontend still served index-zkYzTEjl.js at capture time. The current source build passes the network recovery tests.

[Deployed evidence](screenshots/deployed-evidence.png) · [Checklist](screenshots/deployed-checklist.png) · [Questions](screenshots/deployed-questions.png) · [Edited draft](screenshots/deployed-brief-edited.png) · [Mobile](screenshots/deployed-mobile.png)


## Extended Round 2 release verification

Commit 60555dd is active on Render. The public frontend and API returned HTTP 200 in a fresh signed-out Chrome context. The 5.739-second live analysis completed in AI mode with 3 confirmed items, 1 unclear item and 3 missing decisions. Updated screenshots were captured. The frontend production build succeeded and the eight desktop/mobile tests passed. The 43 Python tests include explicit provider-rate-limit, provider-timeout, sentence-boundary and external-work checks. npm audit and pip-audit both reported no known vulnerabilities. The exact configured API credentials were absent from tracked files.

Final deployment ea5e2d4 was verified by /health. A live route-planner request confirmed scope and left the conditional map feature unclear. A second live request returned labelled manual review, preserving the fallback path. All 43 Python tests passed.

The final signed-out browser test on ea5e2d4 returned HTTP 200 for health and analysis, then labelled manual review with a provider rate-limit warning in 1.931 seconds. This was a real rate limit, not a simulated provider error.

## Further accuracy refinement

51 backend tests passed, including independent category correction, lexical candidate verification, bounded verification retry, focused exact spans and subjective suffix handling. Eight Playwright tests and the Vite build passed before the final backend-only focus and suffix refinements. An attempt to repeat Playwright after those refinements was interrupted by automatic approval-review timeouts twice; the frontend code was unchanged. The final backend regression suite passed. All diagnostics and validation recordings are linked from EVALUATION_REPORT.md.
