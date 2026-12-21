# Evaluation run

Live status **measured**. Provider `groq`, model `openai/gpt-oss-120b`, fallback `None`.
AI-mode coverage **12 / 30** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.524 | 0.128 | 0.206 | 0.909 |
| span_overlap | 0.762 | 0.186 | 0.299 | 0.938 |

- Exact quote validity: 1.000 (21/21)
- Latency (AI cases): mean 2591.0 ms, median 2713 ms, p90 3390 ms
- Confirmed items needing manual adjudication: 3 (listed in report.json)
- Counts: {'expected': 86, 'predicted': 21, 'exact_quotes': 21}
