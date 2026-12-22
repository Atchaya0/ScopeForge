# Evaluation run

Live status **measured**. Provider `groq`, model `openai/gpt-oss-120b`, fallback `gemini:gemini-3.5-flash-lite`.
AI-mode coverage **14 / 15** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.762 | 0.696 | 0.727 | 0.906 |
| span_overlap | 0.857 | 0.783 | 0.818 | 0.917 |

- Exact quote validity: 1.000 (42/42)
- Latency (AI cases): mean 4342.3 ms, median 2646 ms, p90 3309 ms
- Confirmed items needing manual adjudication: 2 (listed in report.json)
- Counts: {'expected': 46, 'predicted': 42, 'exact_quotes': 42}
