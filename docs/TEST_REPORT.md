# Test report

## Local results

| Check | Result |
| --- | --- |
| Python unit and API integration suite | 23 passed. Includes the eight acceptance scenarios, request validation, rate limiting, evidence offsets, response validation, fallback, readiness and rankings. |
| Chromium desktop and mobile emulation | 4 passed. Both viewport profiles tested manual fallback and a verified-result flow using the real frontend and API with an isolated mocked provider. |
| Production frontend | TypeScript and Vite build passed. |
| npm advisories | 0 reported by `npm audit` for the installed lockfile. |
| Python advisories | No known vulnerabilities reported by `pip-audit -r backend/requirements.txt`. |
| Provider requests | HTTP payload construction, schema parsing and retry exercised with mocked Gemini and Groq transports. Live provider requests pending credentials. |
| Held-out model evaluation | 0 of 30 live cases. Simulated outage recovered to manual review with zero confirmed items. |
| Public smoke test | Pending hosting and repository publication. |
| User trials | Pending recruitment and consent. |

The browser exercises paste, consent, analysis, evidence selection, readiness, checking a confirmed deliverable, editing, clipboard access, original evidence, explicit reset, reanalysis, question reordering and viewport overflow. The test backend is isolated from the normal FastAPI entry point. The checklist fixture demonstrates application behaviour with a predetermined provider result.

## Screenshots

- [Request workspace](screenshots/workspace.png)
- [Manual review](screenshots/manual-review.png)
- [Checklist with mocked provider data](screenshots/checklist-fixture.png)
