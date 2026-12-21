# Round 2 compliance audit

The baseline is the supplied 15-page Round 1 proposal and the organizer selection-email requirements supplied by Atchaya in this conversation. The public event page was also checked. The email sets December 23, 2026 at 10 AM IST and team-leader submission. The public page currently describes December 24 and individual submissions. Use the earlier email deadline for preparation and obtain organizer clarification before filing. This audit preserves both sources.

[Official event page](https://wecodecoders.in/events/codewarriors-india)

| Requirement | Implementation and evidence | Remaining verification |
| --- | --- | --- |
| Main workflow from request to editable brief | React workspace, FastAPI analysis and deterministic composer | Public deployment smoke test |
| Confirmed, unclear and missing decisions | Evidence review and Python applicability rules | Final live evaluation and adjudication |
| Quote original request | Server-derived spans and interactive highlighting | Public browser verification |
| Confirmed-only checklist | Positive verified scope/functionality records, checkboxes and progress | Final live evaluation |
| Client questions | Weighted impact ranking, decision links and manual reorder | Public browser verification |
| Edit and copy | Per-section editing, provenance labels, restore, copy and reset | Expanded browser tests |
| Three differentiators | Evidence Lock, explainable readiness and ranked questions | Quantitative performance disclosure |
| Core product accessible without assistance | No app authentication, clear consent and fallback | Actual public URL and signed-out test |
| Working project link | Render and Vercel configuration | Account authorization and deployment |
| Public repository link | Dedicated local ScopeForge repository, ignored secrets | Account authorization and publication |
| Updated PDF | Existing four-page PDF and generator | Final results and deployed screenshots |
| Completed features and technical implementation | FEATURES.md and ARCHITECTURE.md | Final status reconciliation |
| Changes from Round 1 | ROUND1_CHANGES.md | Add live-evaluation fixes |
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

## Publication gates

Publish the full initial and final results, disclose tuning on these 30 cases, and reserve a fresh independent dataset for future generalization claims. Record actual public URLs only after signed-out verification. Keep pending checklist entries open until their evidence exists.
