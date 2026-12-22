# Evaluation run

Live status **measured**. Provider `groq`, model `openai/gpt-oss-120b`, fallback `gemini:gemini-3.5-flash-lite`.
AI-mode coverage **8 / 8** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.769 | 0.833 | 0.800 | 1.000 |
| span_overlap | 0.808 | 0.875 | 0.840 | 1.000 |

- Exact quote validity: 1.000 (26/26)
- Latency (AI cases): mean 11819.5 ms, median 13809 ms, p90 18259 ms
- Confirmed items needing manual adjudication: 2 (listed in report.json)
- Counts: {'expected': 24, 'predicted': 26, 'exact_quotes': 26}
