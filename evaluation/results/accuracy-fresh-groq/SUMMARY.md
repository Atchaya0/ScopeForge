# Evaluation run

Live status **measured**. Provider `groq`, model `openai/gpt-oss-120b`, fallback `gemini:gemini-3.5-flash-lite`.
AI-mode coverage **10 / 12** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.882 | 0.811 | 0.845 | 1.000 |
| span_overlap | 1.000 | 0.919 | 0.958 | 1.000 |

- Exact quote validity: 1.000 (34/34)
- Latency (AI cases): mean 9207.4 ms, median 10078 ms, p90 14157 ms
- Confirmed items needing manual adjudication: 0 (listed in report.json)
- Counts: {'expected': 37, 'predicted': 34, 'exact_quotes': 34}
