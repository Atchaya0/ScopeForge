# Evaluation run

Live status **measured**. Provider `gemini`, model `gemini-3.5-flash-lite`, fallback `None`.
AI-mode coverage **4 / 5** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.750 | 0.706 | 0.727 | 0.917 |
| span_overlap | 0.688 | 0.647 | 0.667 | 0.909 |

- Exact quote validity: 1.000 (16/16)
- Latency (AI cases): mean 11092.5 ms, median 11108 ms, p90 21266 ms
- Confirmed items needing manual adjudication: 3 (listed in report.json)
- Counts: {'expected': 17, 'predicted': 16, 'exact_quotes': 16}
