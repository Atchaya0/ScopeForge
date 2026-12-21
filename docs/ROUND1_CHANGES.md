# Changes since Round 1

- The planning wireframes became a working review workspace with source highlighting, draft restoration, section copying and reorderable questions.
- The unspecified LLM provider became two selectable structured-output adapters. A second model call reviews evidence independently from extraction.
- The original weighted readiness example produces 60/100 for scope and functionality alone on the base project type. Project-type and evidenced decision rules extend the denominator where applicable.
- The original ranking formula is implemented with critical decisions first and deterministic ties.
- Repeated quotes require a uniquely locatable span. The manual fallback now produces evidence-linked ambiguity flags and preserves a usable draft.
- The proposed evaluation has a 30-case hand-annotated dataset and a reproducible runner. Live results and the proposed user trials are pending.
