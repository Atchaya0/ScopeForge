# Changes since Round 1

- The planning wireframes became a working review workspace with source highlighting, draft restoration, section copying and reorderable questions.
- The unspecified LLM provider became two selectable structured-output adapters. A second model call reviews evidence independently from extraction.
- The original weighted readiness example produces 60/100 for scope and functionality alone on the base project type. Project-type and evidenced decision rules extend the denominator where applicable.
- The original ranking formula is implemented with critical decisions first and deterministic ties.
- Repeated quotes require a uniquely locatable span. The manual fallback now produces evidence-linked ambiguity flags and preserves a usable draft.
- The proposed evaluation has a 30-case hand-annotated dataset and a reproducible runner. Groq GPT-OSS 120B completed 30/30 cases in v3. Strict precision was 66.7%, recall 51.2%, F1 57.9% and exact quote validity 66/66. Median latency was 2.822 seconds. The subsequent v4 run completed 12/30 in AI mode. Prompts and rules were tuned on this dataset. User trials remain pending.
