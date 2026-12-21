# Evaluation report

The 30-case synthetic dataset contains manually authored ground truth for negation, conditions, optionality, conflicts, injected instructions and varied software project types. It is separate from the three UI examples and the eight acceptance scenarios. Labels specify classification, evidence anchors and category. Annotation was completed before the evaluation runner was executed. This is a single-author synthetic dataset.

The runner greedily pairs each output with one reference label in the same category using quote-token Jaccard overlap of at least 0.5. Precision, recall and F1 use those pairs, with classification evaluated separately. Quote validity checks the original source slice. The runner captures per-case latency and tracks provider fallback separately. Unmatched or misclassified confirmed items are flagged for adjudication. The automatic matcher can disagree with a human reviewer, especially on paraphrases and multi-clause quotes.

Groq GPT-OSS 120B completed 30/30 cases in v3. Strict precision was 66.7%, recall 51.2%, F1 57.9% and exact quote validity 66/66. Median latency was 2.822 seconds. The subsequent v4 run completed 12/30 in AI mode. Prompts and rules were tuned on this dataset.

| Run | AI coverage | Strict P / R / F1 | Span P / R / F1 | Valid quotes | Mean / median latency in AI mode |
|---|---|---|---|---|---|
| [v3](../evaluation/results/v3-gpt-oss-120b/report.json) | 30/30 | 66.7 / 51.2 / 57.9% | 81.8 / 62.8 / 71.1% | 66/66 | 2714 / 2822 ms |
| [v4](../evaluation/results/v4-gpt-oss-120b-final/report.json) | 12/30 | 52.4 / 12.8 / 20.6% | 76.2 / 18.6 / 29.9% | 21/21 | 2591 / 2713 ms |

Strict matches were 44/66 and 11/21. Both recall denominators include all 86 labels, including missed cases during fallback. The secondary matcher checks coverage of at least half the reference span with category agreement. It matched 54 and 16 respectively. Neither run met 90% precision or 80% recall. Both met the exact quotation target.

Review of the saved confirmations found one unsupported commitment among 48 in v3 (A05 treated a disputed XML change as settled). A24 also treated subjective accessibility as resolved. These count as two unsafe confirmations under a conservative definition. The source supports the words of the other records, although broad claims such as A10 and A15 retain subjective adjectives. In v4 the 15 confirmations contain no invented feature. A10 still includes a subjective adjective and A12 states an external shipping responsibility, which needs exclusion review. The 18 manual fallbacks preclude a full-set v4 quality claim. This is a single review of saved claims, without independent human adjudication.

The earlier [baseline](../evaluation/results/initial-live/report.json) completed 5/30 in AI mode. All runs remain available. V3 is the latest complete benchmark, not a measurement of the current deployed revision. No new full Gemini run was made to conserve quota. Use a new unseen set for independent testing.

## User trial protocol and feedback form

Recruit 3–5 consenting freelancers or developers. Use anonymised synthetic prompts and have each participant develop a brief manually for one prompt and use BriefReady for a comparably difficult prompt. Rotate task order. Record completion and elapsed time, missed open decisions, and any unsupported commitments. Ask permission before collecting feedback, identify sessions by participant code, and replace any volunteered client data with synthetic details.

Collect: participant code, role, task order, completion in each condition, elapsed times, missed fields, unsupported commitments, confidence in the evidence review (1–5), ease of editing (1–5), and free-text feedback on the most confusing interaction. User trials are pending.
