# Evaluation report

The 30-case synthetic dataset contains manually authored ground truth for negation, conditions, optionality, conflicts, injected instructions and varied software project types. It is separate from the three UI examples and the eight acceptance scenarios. Labels specify classification, evidence anchors and category. Annotation was completed before the evaluation runner was executed. This is a single-author synthetic dataset.

The runner greedily pairs each output with one reference label in the same category using quote-token Jaccard overlap of at least 0.5. Precision, recall and F1 use those pairs, with classification evaluated separately. Quote validity checks the original source slice. The runner captures per-case latency and tracks provider fallback separately. Unmatched or misclassified confirmed items are flagged for adjudication. The automatic matcher can disagree with a human reviewer, especially on paraphrases and multi-clause quotes.

**Live coverage: 0 / 30.** No provider credential was available. Precision, recall, F1, quote validity, unsupported-confirmed performance, classification and latency are unmeasured on live output. Proposal targets remain precision ≥90%, recall ≥80%, exact quotes 100%, and zero unsupported confirmed items in the evaluated set. A simulated provider error did recover to manual review without any confirmed items.

Run `python evaluation/run.py` with a configured key. See [JSON](../evaluation/results/report.json), [CSV](../evaluation/results/cases.csv) and [summary](../evaluation/results/SUMMARY.md).

## User trial protocol and feedback form

Recruit 3–5 consenting freelancers or developers. Use anonymised synthetic prompts and have each participant develop a brief manually for one prompt and use BriefReady for a comparably difficult prompt. Rotate task order. Record completion and elapsed time, missed open decisions, and any unsupported commitments. Ask permission before collecting feedback, identify sessions by participant code, and replace any volunteered client data with synthetic details.

Collect: participant code, role, task order, completion in each condition, elapsed times, missed fields, unsupported commitments, confidence in the evidence review (1–5), ease of editing (1–5), and free-text feedback on the most confusing interaction. User trials are pending.
