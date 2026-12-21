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

See the [test report](TEST_REPORT.md) for actual local results and the [evaluation report](EVALUATION_REPORT.md) for methodology. Live model evaluation is blocked at 0/30 pending credentials. The Round 1 quality targets remain unmeasured.

![Actual request workspace](screenshots/workspace.png)

![Actual manual review](screenshots/manual-review.png)

## Changes and limitations

The original proposal's planned interaction and three differentiators are implemented. A separate semantic pass, two provider options, and a manual outage path extend the initial architecture. Semantic correctness requires human review. Repeated excerpts need a unique quotation, and the decision and impact rules are heuristics.

## Round 3

Interactive client clarification would preserve decision provenance. Scope change detection would compare revised source requests. Requirement-to-acceptance traceability would connect approved scope to measurable checks.

## Links

- Public application — pending verified deployment.
- Public source repository — pending publication.
- Live model evaluation and consented user trials — pending.
