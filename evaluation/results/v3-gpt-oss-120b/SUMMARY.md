# Evaluation run

Live status **measured**. Provider `groq`, model `openai/gpt-oss-120b`, fallback `None`.
AI-mode coverage **30 / 30** cases.
Simulated provider outage switched to manual review without confirming items: True.

| Matcher | Precision | Recall | F1 | Classification accuracy |
|---|---|---|---|---|
| strict_jaccard | 0.667 | 0.512 | 0.579 | 0.977 |
| span_overlap | 0.818 | 0.628 | 0.711 | 0.963 |

- Exact quote validity: 1.000 (66/66)
- Latency (AI cases): mean 2714.3 ms, median 2822 ms, p90 3460 ms
- Confirmed items needing manual adjudication: 10 (listed in report.json)
- Counts: {'expected': 86, 'predicted': 66, 'exact_quotes': 66}
