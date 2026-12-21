# Round 2 compliance audit

The baseline is the supplied 15-page Round 1 proposal and the organizer selection-email requirements supplied by Atchaya in this conversation. The public event page was also checked. The email sets December 23, 2026 at 10 AM IST and team-leader submission. The public page currently describes December 24 and individual submissions. Use the earlier email deadline for preparation and obtain organizer clarification before filing. This audit preserves both sources.

[Official event page](https://wecodecoders.in/events/codewarriors-india)

| Requirement | Implementation and evidence | Evidence or outstanding work |
| --- | --- | --- |
| Main workflow from request to editable brief | React workspace, FastAPI analysis and deterministic composer | Live Chrome passed |
| Confirmed, unclear and missing decisions | Evidence review and Python applicability rules | V3 complete, v4 partial |
| Quote original request | Server-derived spans and interactive highlighting | Deployed evidence screenshot |
| Confirmed-only checklist | Positive verified scope/functionality records, checkboxes and progress | Two dashboard deliverables verified |
| Client questions | Weighted impact ranking, decision links and manual reorder | Deployed questions screenshot |
| Edit and copy | Per-section editing, provenance labels, restore, copy and reset | Eight local browser tests passed |
| Three differentiators | Evidence Lock, explainable readiness and ranked questions | See EVALUATION_REPORT.md |
| Core product accessible without assistance | No app authentication, clear consent and fallback | Signed-out Chrome passed |
| Working project link | Render and Vercel configuration | Production URL returned 200, older build |
| Public repository link | Dedicated local ScopeForge repository, ignored secrets | Public HTTP 200 |
| Updated PDF | Existing four-page PDF and generator | Updated with production evidence |
| Completed features and technical implementation | FEATURES.md and ARCHITECTURE.md | Recorded |
| Changes from Round 1 | ROUND1_CHANGES.md | Recorded |
| Three substantive Round 3 additions | Client clarifications, scope change detection, acceptance traceability | Proposed future work |
| User trials | Protocol and feedback fields prepared | 3–5 consenting participants |

The public event rules require disclosure of significant AI assistance. The submission should disclose ChatGPT/Codex assistance with implementation, testing, evaluation analysis and documentation. Atchaya should supply her role and contribution in her own words.

## Audit findings

- API keys had been entered in the tracked template. They were moved to ignored local .env before any commit. An exact-key scan found no matches in publishable files.
- Both provider keys authenticated. Gemini initially rejected schema complexity. Provider-side bounds were reduced while server validation was retained.
- The first real request exposed exclusion misclassification. Prompt changes now describe inclusion polarity, ownership and atomic evidence explicitly.
- The initial 30-case run had 25 manual fallbacks. Initial outputs and implementation are preserved. Final evaluation must report availability separately from extraction performance.
- The automatic evaluation matcher uses category plus quote-token overlap. Long but valid quotes can fail a match. Unsupported confirmed items require semantic adjudication, rather than treating all matcher misses as hallucinations.
- Decision weights and priority values are transparent heuristics. Repeated quotations are discarded unless an unambiguous extended quote is provided.
- Rate limiting is per process. A public deployment must retain a single process or use a shared limiter if scaled.
- The free Render backend can sleep. Test the first request after idle before claiming public usability.

## Verdict

Core product accessible. Publication of the latest frontend and final PDF link verification remain release checks. The complete benchmark missed precision and recall targets. See TEST_REPORT.md and EVALUATION_REPORT.md.
