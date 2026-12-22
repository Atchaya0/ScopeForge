# Evaluation run

Live status **measured**. Provider `groq`, model `openai/gpt-oss-120b`, fallback `gemini:gemini-3.5-flash-lite`.
AI-mode coverage **26 / 30** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.714 | 0.640 | 0.675 | 0.964 |
| span_overlap | 0.831 | 0.744 | 0.785 | 0.969 |

- Exact quote validity: 1.000 (77/77)
- Latency (AI cases): mean 10578.7 ms, median 8906 ms, p90 19324 ms
- Confirmed items needing manual adjudication: 8 (listed in report.json)
- Counts: {'expected': 86, 'predicted': 77, 'exact_quotes': 77}
