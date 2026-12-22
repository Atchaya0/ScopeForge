# BriefReady — Round 2

**CodeWarriors India 2026 · ScopeForge · Atchaya**

**Clarity before commitment.** BriefReady helps freelancers and small software teams translate vague client messages into source-grounded project briefs, confirmed deliverables and ranked clarification questions.

## Implementation

- A React/TypeScript workspace for consent, request entry, evidence review and editable outputs.
- FastAPI and Pydantic for validation, bounded provider calls and structured contracts.
- Two configurable providers and an explicitly labelled rule-based manual fallback.
- Evidence Lock verifies exact unique spans, semantic support, polarity, optionality and conflicts.
- Readiness derives from applicable decisions. Question priority derives from fixed impact ratings.
- The review workspace supports checklist progress, copying and session reset.

## Architecture and testing

Browser → FastAPI → structured extraction → server-derived evidence spans → semantic review → Python decision rules and composer → browser.

See the [test report](TEST_REPORT.md) for actual local results and the [evaluation report](EVALUATION_REPORT.md) for methodology. Groq GPT-OSS 120B completed 30/30 cases in v3. Strict precision was 66.7%, recall 51.2%, F1 57.9% and exact quote validity 66/66. Median latency was 2.822 seconds. The subsequent v4 run completed 12/30 in AI mode. Prompts and rules were tuned on this dataset.

![Actual request workspace](screenshots/deployed-entry.png)

![Deployed evidence review](screenshots/deployed-evidence.png)

## Changes and limitations

The original proposal's planned interaction and three differentiators are implemented. A separate semantic pass, two provider options, and a manual outage path extend the initial architecture. Semantic correctness requires human review. Repeated excerpts need a unique quotation, and the decision and impact rules are heuristics.

## Round 3

Interactive client clarification would preserve decision provenance. Scope change detection would compare revised source requests. Requirement-to-acceptance traceability would connect approved scope to measurable checks.

## Links

- https://scopeforgebridge.vercel.app
- https://github.com/Atchaya0/ScopeForge
- User trials are pending. ChatGPT and Codex assisted with planning, implementation, testing and documentation.

Extended Round 2 testing: 43 Python tests and eight browser tests passed. The tuned 30-case rerun had 64.3% strict precision, 62.8% recall, 63.5% F1, 100% quote validity and 30/30 AI coverage. Fifteen fresh cases achieved 76.2% precision, 69.6% recall and 72.7% F1 (14/15 AI coverage). Prompt tuning and subsequent conditional fixes are documented in EVALUATION_REPORT.md. The final deployed revision ea5e2d4 passed a live conditional-scope request and a real provider-rate-limit recovery check. User trials remain pending because participants were unavailable.
