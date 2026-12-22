# BriefReady

[Open BriefReady](https://scopeforgebridge.vercel.app) · [Submission PDF](output/pdf/BriefReady_ScopeForge_Round2.pdf) · [Evaluation](docs/EVALUATION_REPORT.md)

**Clarity before commitment.** Built by Atchaya, ScopeForge, for CodeWarriors India 2026 Round 2.

Freelancers, developers and small agencies receive project requests with vague features, missing decisions and unstated assumptions. BriefReady turns one English-language software request into an evidence-linked review, a confirmed deliverables checklist and an editable project brief. It also provides ranked clarification questions for the client.

![BriefReady request workspace](docs/screenshots/deployed-entry.png)

## Run locally on Windows

Use Python 3.10+ and Node 18.20+ (Node 22 LTS recommended for deployment). In PowerShell from the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
Copy-Item .env.example .env
npm.cmd --prefix frontend ci
.\.venv\Scripts\python.exe -m uvicorn app.main:app --app-dir backend --host 127.0.0.1 --port 8000 --no-access-log
```

In a second PowerShell window from the same folder:

```powershell
npm.cmd --prefix frontend run dev
```

Open [BriefReady locally](http://localhost:5173). The dev server proxies requests to port 8000. If another service occupies that port, start Uvicorn on a free port and set `BRIEFREADY_PROXY_TARGET` to its origin before starting Vite.

| Variable | Purpose |
| --- | --- |
| `AI_PROVIDER` | `groq` or `gemini`. Groq is the default. |
| `AI_MODEL` | Structured-output model ID for the selected provider. Default `openai/gpt-oss-20b` for Groq and `gemini-3.5-flash-lite` for Gemini. |
| `GROQ_API_KEY` / `GEMINI_API_KEY` | Set only the selected provider's key server-side. |
| `CORS_ORIGINS` | Comma-separated frontend origins, with no trailing slashes. |
| `VITE_API_URL` | HTTPS backend origin at production frontend build time. Empty in local development. |

Without a key, the application opens a labelled manual review with ambiguity flags, unresolved decisions and a draft template. See the [Groq structured-output docs](https://console.groq.com/docs/structured-outputs) and [Gemini structured-output docs](https://ai.google.dev/gemini-api/docs/structured-output).

## Architecture

```mermaid
flowchart LR
    A["React + TypeScript + Vite + Tailwind"] --> B["FastAPI /analyse"]
    B --> C["Gemini or Groq structured extraction"]
    C --> D["Pydantic + exact unique source spans"]
    D --> E["Separate semantic verification"]
    E --> F["Polarity, conditions, conflicts and deduplication"]
    B --> G["Manual ambiguity review on provider failure"]
    F --> H["Decision rules, ranked questions and brief composer"]
    G --> H
    H --> A
```

**Evidence Lock.** The server derives offsets from each exact, unique quote. It drops candidates with absent or repeated evidence, then sends the span and context through a separate semantic review. The final decision also considers polarity, conditions, conflict and ambiguity. User edits are kept in the draft. The original request and analysis remain read-only.

**Readiness.** 100 × resolved applicable weight ÷ total applicable weight. Scope and functionality each weigh 3, delivery weighs 2, ownership and acceptance weigh 1, and relevant project-type decisions extend the denominator. Unresolved critical fields override the status with **Needs clarification**. Empty field sets score 0.

**Question ranking.** 3 × scope impact + 2 × cost impact + 2 × time impact + dependency impact, each rated 0–2. Critical decisions come first, followed by score and stable decision ID ordering. Both scores are heuristics.

## API

| Endpoint | Behaviour |
| --- | --- |
| `GET /health` | Returns status and the configured provider name, if any. |
| `POST /analyse` | Takes JSON `{"text":"Build a website.","consent":true}` with 1–6,000 Unicode code points. Returns project type, confirmed/unclear/missing/exclusions, evidence, deliverables, readiness, decisions, blockers, questions, brief, mode and warnings. |
| `GET /docs` | OpenAPI explorer. |

Requests can return 408 for an upload timeout, 413 for an oversized body, 415 for unsupported content type, 422 for invalid requests, 429 for rate limits and 503 for concurrency limits. Provider errors return an explicitly labelled manual analysis. Offsets are zero-based Unicode code points with an exclusive end.

## Testing and evaluation

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe evaluation/run.py
npm.cmd --prefix frontend run build
npm.cmd --prefix frontend exec -- playwright install chromium
$env:Path = (Resolve-Path .\.venv\Scripts).Path + ";" + $env:Path
npm.cmd --prefix frontend test
```

See the [test report](docs/TEST_REPORT.md), [evaluation methodology](docs/EVALUATION_REPORT.md) and [actual evaluation output](evaluation/results/v3-gpt-oss-120b/SUMMARY.md). Groq GPT-OSS 120B completed 30/30 cases in v3. Strict precision was 66.7%, recall 51.2%, F1 57.9% and exact quote validity 66/66. Median latency was 2.822 seconds. The subsequent v4 run completed 12/30 in AI mode. Prompts and rules were tuned on this dataset. The 30-case dataset was annotated independently of provider output.

## Privacy and limitations

The application uses in-memory state and disables backend access logs in its start commands. It validates consent, payload size and schema, uses bounded retries and timeouts, rate-limits by peer IP and globally, and renders source and model text through React text nodes. The selected provider receives request text for extraction and verification. Remove confidential and personal information first.

Groq documents default non-retention of inference inputs/outputs with exceptions for reliability, abuse investigations and features that require retention. It retains usage metadata. Google's treatment differs for paid and unpaid Gemini services. Unpaid services may use inputs and outputs for product improvement, with human review subject to terms and regional provisions. Paid services state that prompts and responses are excluded from product improvement but may be logged for limited abuse and legal purposes. [Groq data controls](https://console.groq.com/docs/your-data) · [Gemini API terms](https://ai.google.dev/gemini-api/terms)

Semantic verification is probabilistic and repeated evidence is conservatively discarded unless the model supplies a unique quotation. Decision applicability and risk are heuristics. Rate limits are per process. Provider quotas, retention and response latency depend on account and plan. The public workflow passed a signed-out Chrome check. Free hosting can delay the first request.

See [deployment](docs/DEPLOYMENT.md), [features](docs/FEATURES.md), [Round 2 submission](docs/ROUND2_SUBMISSION.md) and the [Round 3 roadmap](docs/ROUND3_ROADMAP.md).

## Extended Round 2 evaluation

The complete tuned rerun improved strict recall from 51.2% to 62.8% and F1 from 57.9% to 63.5%, with precision decreasing from 66.7% to 64.3%. Fresh cases achieved 76.2% precision, 69.6% recall, 72.7% F1 and 100% quote validity with 14/15 cases in AI mode. See [evaluation evidence](docs/EVALUATION_REPORT.md) for methodology, limitations and final targeted fixes. The 43 Python and eight browser tests passed.

### Accuracy refinement

A new 12-case validation yielded 88.2% strict precision, 81.1% recall and 84.5% F1 for the Groq-first provider chain, with 100% span precision and exact quote validity. The original 30-case rerun yielded 71.4% strict precision, 64.0% recall and 67.5% F1. A further eight-case validation yielded 76.9% strict precision and 83.3% recall. All metrics, denominators, limitations and model availability are in [the evaluation report](docs/EVALUATION_REPORT.md). 51 backend tests passed.
