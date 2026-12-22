# Evaluation run

Live status **measured**. Provider `gemini`, model `gemini-3.5-flash-lite`, fallback `None`.
AI-mode coverage **12 / 12** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.842 | 0.865 | 0.853 | 1.000 |
| span_overlap | 0.947 | 0.973 | 0.960 | 1.000 |

- Exact quote validity: 1.000 (38/38)
- Latency (AI cases): mean 12614.9 ms, median 13960 ms, p90 17052 ms
- Confirmed items needing manual adjudication: 1 (listed in report.json)
- Counts: {'expected': 37, 'predicted': 38, 'exact_quotes': 38}
