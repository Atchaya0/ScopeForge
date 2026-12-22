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

The earlier [baseline](../evaluation/results/initial-live/report.json) completed 5/30 in AI mode. All runs remain available. V3 and the extended rerun both completed all 30 cases. A separate 15-case benchmark is described below. Final post-fix testing is targeted.

## Extended Round 2 fresh benchmark

The 15 synthetic cases in [fresh_round2.json](../evaluation/datasets/fresh_round2.json) were annotated before model output was observed. They include 46 reference labels. The provider chain used Groq GPT-OSS 120B with 20B fallback and optional Gemini backup. These cases were unseen during the prompt refinements based on the earlier 30-case evaluation.

| Metric | Result |
|---|---:|
| AI-mode coverage | 14/15 |
| Strict precision | 32/42 (76.2%) |
| Strict recall | 32/46 (69.6%) |
| Strict F1 | 72.7% |
| Strict classification accuracy | 29/32 (90.6%) |
| Span precision | 36/42 (85.7%) |
| Span recall | 36/46 (78.3%) |
| Span F1 | 81.8% |
| Exact quote validity | 42/42 (100%) |
| Mean / median latency (AI cases) | 4342 / 2646 ms |

One timed-out case entered manual review and remains in the recall denominator. Manual inspection of all 27 confirmations found zero invented or unsupported claim meanings, with two category errors (B09 quality tagged functionality and B10 data tagged functionality). Misclassifications also occurred among unclear and exclusion records. Precision and recall targets remain unmet.

After reviewing the fresh run, a sentence-boundary bug was fixed: a conditional marker in the next sentence could downgrade scope when its evidence ended in a full stop (B04). The test suite covers this fix. The saved fresh run measures the revision before that fix; it must not be represented as an unseen measurement of the final revision.

[Raw fresh-case outputs and metrics](../evaluation/results/extended-fresh/report.json)

## Extended Round 2 original-case rerun

All 30 cases completed in AI mode on commit 60555dd, with 84 predicted items and 86 reference labels. The model chain used the prior 120B primary and 20B fallback with optional Gemini. The dataset influenced prompt and rule changes, so this is a tuned benchmark.

| Metric | V3 | Extended rerun |
|---|---:|---:|
| AI coverage | 30/30 | 30/30 |
| Strict precision | 66.7% | 64.3% (54/84) |
| Strict recall | 51.2% | 62.8% (54/86) |
| Strict F1 | 57.9% | 63.5% |
| Span precision | 81.8% | 73.8% (62/84) |
| Span recall | 62.8% | 72.1% (62/86) |
| Span F1 | 71.1% | 72.9% |
| Exact quote validity | 100% (66/66) | 100% (84/84) |
| Median latency | 2822 ms | 2896 ms |

The gain in recall comes with lower precision; the original quality targets remain unmet. Manual review of all 58 confirmations found one unsafe confirmation (A03, conditional location data), with the remaining claims grounded in the text, including some category errors, additional explicit claims and duplicate evidence. The same issue was corrected by a deterministic conditional-prefix check and regression test in ea5e2d4. The final deployment returned AI mode for a targeted route-planner request, confirming its scope and leaving maps unclear, while a second request entered manual review. A subsequent signed-out browser test confirmed a real rate-limit warning and usable manual review in 1.931 seconds. These results do not establish the final revision's full-set performance; the 30 recorded cases were generated before the targeted fix.

[Full rerun report](../evaluation/results/extended-tuned/report.json)

## Accuracy refinement: new validation set

A further 12-case, 37-label validation set was annotated in [accuracy_validation.json](../evaluation/datasets/accuracy_validation.json) before observing any output on those cases. Prompt changes use the previous evaluation findings and specify atomicity, category distinctions, and consistent evidence granularity. A verifier may correct a category only where the claim itself is supported. Exact lexical suggestions for named platforms, technologies, monetary values and deadlines are sent to the same semantic verifier. Incomplete verification is retried once within the bounded stage timeout.

| Metric | Gemini 3.5 Flash-Lite | Groq-first chain (GPT-OSS 120B medium, 20B and Gemini backups) |
|---|---:|---:|
| AI-mode coverage | 12/12 | 10/12 |
| Strict precision | 32/38 (84.2%) | 30/34 (88.2%) |
| Strict recall | 32/37 (86.5%) | 30/37 (81.1%) |
| Strict F1 | 85.3% | 84.5% |
| Span precision | 36/38 (94.7%) | 34/34 (100%) |
| Span recall | 36/37 (97.3%) | 34/37 (91.9%) |
| Span F1 | 96.0% | 95.8% |
| Exact quote validity | 38/38 (100%) | 34/34 (100%) |
| Strict classification accuracy | 32/32 (100%) | 30/30 (100%) |
| Median AI-mode latency | 13.960s | 10.078s |

The existing strict matcher and targets are unchanged. The Groq-first chain exceeded the strict recall goal but remains 1.8 percentage points below the strict precision goal. Both runs meet the numerical targets under the separately disclosed span matcher. One Gemini-confirmed item was a duplicate data action, and an exclusion was categorized incorrectly. All 29 Gemini confirmations were semantically supported. The Groq-first chain had zero flagged confirmed claims and no span-matched classification errors. Two requests fell back to manual mode, so availability remains a limitation.

A five-case diagnostic pilot using Qwen completed 2/5 in AI mode and produced no extracted items. It was rejected. A five-case Gemini pilot achieved 75.0% strict precision and 70.6% strict recall (4/5 AI coverage). Results are preserved. Provider-specific attribution was not recorded for the first chain validation, so the chain metrics cannot be attributed solely to GPT-OSS 120B. The subsequent original-case rerun records the successful provider/model/schema for each stage.

[Gemini validation](../evaluation/results/accuracy-fresh-gemini/report.json) | [Groq-first chain validation](../evaluation/results/accuracy-fresh-groq/report.json) | [Qwen pilot](../evaluation/results/qwen-pilot/report.json) | [Gemini pilot](../evaluation/results/gemini-accuracy-pilot/report.json)

## Accuracy refinement: complete rerun and final validation

The original 30-case set was rerun with the new extraction prompt, lexical suggestions, category correction and bounded verification retry. The provider chain completed 26/30 in AI mode, with four manual fallbacks. The 52 successful structured calls were recorded individually: 50 Gemini Flash-Lite, one GPT-OSS 120B and one GPT-OSS 20B. This was a chain evaluation under real Groq quota pressure.

| Original-set metric | Previous extended rerun | Accuracy refinement |
|---|---:|---:|
| Strict precision | 64.3% | 71.4% (55/77) |
| Strict recall | 62.8% | 64.0% (55/86) |
| Strict F1 | 63.5% | 67.5% |
| Span precision | 73.8% | 83.1% |
| Span recall | 72.1% | 74.4% |
| Span F1 | 72.9% | 78.5% |
| Exact quote validity | 100% (84/84) | 100% (77/77) |
| Median AI latency | 2.896 s | 8.906 s |

Review of 53 confirmed records identified one subjective accessibility claim (A24) erroneously marked confirmed and an inferred community audience (A26) that warrants clarification. The accessibility issue was repaired with a deterministic suffix check and regression test. Other flagged items included genuine but unmatched or redundant claims. These are tuned results and do not establish independent generalization.

After reviewing the fresh chain's broad scope/integration quotes, we added focused exact spans for those categories while preserving optionality, negation and correction context. A separate [eight-case dataset](../evaluation/datasets/evidence_focus_validation.json) was annotated before output. All 8/8 completed in AI mode. Strict precision 76.9% (20/26), recall 83.3% (20/24), F1 80.0%; span precision 80.8%, recall 87.5%, F1 84.0%; exact quotations 26/26. Both flagged confirmations (JSON format and Ubuntu users) were supported by the source, but were additional to the reference labels. Category and phrasing mismatches remained. Median latency was 13.809 s. The final accessibility suffix fix was applied after this live run and verified by regression test.

The 90% strict precision target is unmet. The fresh 12-case chain met strict recall and both span targets, and the separate eight-case validation met the strict recall target. Performance varies by request and provider availability. Preserve all measured results rather than selecting a favorable subset.

[Original-set rerun](../evaluation/results/accuracy-tuned-groq/report.json) | [Final eight-case validation](../evaluation/results/accuracy-evidence-focus/report.json)

## User trial protocol and feedback form

Recruit 3–5 consenting freelancers or developers. Use anonymised synthetic prompts and have each participant develop a brief manually for one prompt and use BriefReady for a comparably difficult prompt. Rotate task order. Record completion and elapsed time, missed open decisions, and any unsupported commitments. Ask permission before collecting feedback, identify sessions by participant code, and replace any volunteered client data with synthetic details.

Collect: participant code, role, task order, completion in each condition, elapsed times, missed fields, unsupported commitments, confidence in the evidence review (1–5), ease of editing (1–5), and free-text feedback on the most confusing interaction. User trials are pending because Atchaya could not recruit participants before the deadline. The [trial protocol](USER_TRIAL.md) and [recording sheet](user_trial_results.csv) are available.
