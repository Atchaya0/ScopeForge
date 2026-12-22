# Evaluation run

Live status **measured**. Provider `groq`, model `openai/gpt-oss-120b`, fallback `gemini:gemini-3.5-flash-lite`.
AI-mode coverage **30 / 30** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.643 | 0.628 | 0.635 | 0.963 |
| span_overlap | 0.738 | 0.721 | 0.729 | 0.935 |

- Exact quote validity: 1.000 (84/84)
- Latency (AI cases): mean 2801.1 ms, median 2896 ms, p90 3755 ms
- Confirmed items needing manual adjudication: 13 (listed in report.json)
- Counts: {'expected': 86, 'predicted': 84, 'exact_quotes': 84}
