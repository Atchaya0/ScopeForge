# Deploy BriefReady

You need permission to publish a GitHub repository, a Render account, a Vercel account, and one Groq or Gemini API key. Live deployment: frontend https://scopeforgebridge.vercel.app, backend https://briefready-api-plxu.onrender.com, repository https://github.com/Atchaya0/ScopeForge (a dedicated repository rooted at ScopeForge). Review the staged paths before publishing. Exclude local environments, `.env`, dependency folders and test output.

1. Create a public repository on GitHub and push only the ScopeForge files. Use `git init -b main` in the dedicated checkout if needed, stage the project files, review with `git diff --cached --stat`, commit, then push to the repository URL provided by GitHub.
2. In Render, connect the repository using **New → Blueprint** and use the included `render.yaml`. Set `GROQ_API_KEY` in the Render dashboard. For Gemini, set `AI_PROVIDER=gemini`, choose a documented model and set `GEMINI_API_KEY`. The Python build runs `pip install -r requirements.txt` from `backend`.
3. In Vercel import the same repository and set Root Directory to `frontend`, framework Vite, build `npm run build`, output directory `dist`, and a currently supported Node LTS. Set `VITE_API_URL` to the actual Render HTTPS origin and deploy.
4. In Render set `CORS_ORIGINS` to the Vercel HTTPS origin and redeploy. Set exact origins without paths or trailing slashes. Vercel's site must be publicly accessible with deployment protection disabled for the public production URL.
5. From a signed-out browser, load the public site, call the backend's `/health`, and analyse “Build a dashboard. No login required.” Check that the app reports AI mode, the source highlights correctly, Login is excluded, and the brief copies. Repeat on a mobile viewport. After verification, paste the actual app and repository URLs into the submission.
6. Run the held-out evaluation with the release model and populate the report with denominators. Account for cold starts and provider rate limits in the live demo.

For a backend container, build with `docker build -t briefready-api ./backend` and run `docker run --rm -p 8000:8000 --env-file .env briefready-api`.

[Render Blueprint specification](https://render.com/docs/blueprint-spec) · [Vercel Vite deployment](https://vercel.com/docs/frameworks/frontend/vite)

## Production configuration

| Setting | Value |
|---|---|
| `AI_PROVIDER` / `AI_MODEL` | `groq` / `openai/gpt-oss-120b` |
| `AI_FALLBACK_MODEL` | `openai/gpt-oss-20b` (used when the primary model is rate-limited) |
| `AI_BACKUP_PROVIDER` / `AI_BACKUP_MODEL` | optional: `gemini` / `gemini-3.5-flash-lite` (needs `GEMINI_API_KEY`) |
| `CORS_ORIGINS` | `https://scopeforgebridge.vercel.app` (exact origin; never `*`) |
| `CORS_ORIGIN_REGEX` | `^https://scopeforgebridge(-[a-z0-9-]+)?\.vercel\.app$` (this project's Vercel deployment URLs only; open patterns are refused) |
| `VITE_API_URL` (Vercel) | `https://briefready-api-plxu.onrender.com` |

`GET /health` reports the provider and the deployed commit (`version`, from Render's `RENDER_GIT_COMMIT`).
Run `node frontend/tests/deployed-smoke.mjs https://scopeforgebridge.vercel.app` (set `BRIEFREADY_BROWSER` to a
local Chrome) to drive the deployed site in a fresh, signed-out browser context with one real AI request.

**Free-tier limits (measured 22 Dec 2026):** Groq returned `x-ratelimit-limit-requests: 100` per day for both
`gpt-oss-120b` and `gpt-oss-20b`, with 8,000 tokens per minute. One analysis uses two requests, so each model
supports roughly 50 analyses per rolling 24 hours. When every configured model is limited, the API returns a
manual review clearly labelled "Manual review" with the provider's rate-limit warning; it never reports AI mode.
Render's free instance sleeps after inactivity; the frontend calls `/health` on load and shows a "connecting" note.

## Incident: "Could not reach BriefReady" in the deployed UI (22 Dec 2026)

**Observed:** an analysis in the deployed UI showed "Could not reach BriefReady. Check your connection and retry."

**What that message means:** the frontend showed it only when the browser's `fetch` threw a `TypeError`, meaning no
readable response arrived. HTTP errors, provider failures and rate limits do not produce it. A response without an
`Access-Control-Allow-Origin` header is reported by browsers in exactly this way.

**Investigation (01:00–01:55 IST):**
- The deployed bundle calls `https://briefready-api-plxu.onrender.com/analyse`: correct origin and path.
- A real `POST /analyse` with `Origin: https://scopeforgebridge.vercel.app` and the documented schema
  (`{"text": ..., "consent": true}`) returned HTTP 200 in 3.5 s with the matching CORS header.
- A fresh, signed-out Chrome session on the deployed site returned `GET /health 200` and `POST /analyse 200`. The UI
  showed "AI-assisted analysis · Needs clarification". The failure could not be reproduced at that point.
- Render request logs were unavailable (`--no-access-log`; only tracebacks are logged), so the failed request could
  not be matched to a server log.

**Probable cause (not proven):** the failing request got a response without CORS headers. Two causes fit the
evidence: (a) a Render platform response during a redeploy or cold start, including the redeploy triggered by the
`CORS_ORIGINS` change, or (b) an unhandled exception. Starlette renders unhandled exceptions outside the CORS
middleware, so the browser cannot read them. Cause (b) has not been observed in any live or test run.

**Fixes (commits 402d5ac, 17139d9):**
1. Backend: any unexpected exception in `/analyse` now returns a JSON 500 inside the CORS middleware. Only the
   exception type is logged; request text is never logged.
2. Frontend: failures are classified (`network`, `timeout`, `rate-limit`, `busy`, `server`, `invalid`) and each
   has a plain-language message. After a network failure the app calls `/health` to wake the service and retries
   once ("Reconnecting and retrying…"). Retry and manual review remain available.
3. `/health` reports the deployed commit, so the running version can be checked.

**Tests:** `test_unexpected_server_error_is_readable_through_cors` (JSON 500 with the allowed-origin header, no
header for other origins, no request text in logs); Playwright "one dropped request recovers automatically; HTTP
failures explain themselves" (desktop and mobile).

**Deployed verification:**
- Backend `17139d9`: a real `POST /analyse` from the Vercel origin returned HTTP 200 in 4.5 s, `mode: ai`, with no
  warnings.
- Frontend: Vercel did not redeploy automatically after the push and still served the previous bundle. Redeploy it
  from the Vercel dashboard (Deployments → Redeploy, or connect the Git repository), then rerun the deployed smoke
  test.

**Follow-up (02:05 IST):** the failure was reported again after a Vercel "Redeploy". The build log shows bundle
`index-zkYzTEjl.js`, the previous commit's bundle, because Redeploy rebuilds the same commit. A fresh, signed-out
Chrome on `https://scopeforgebridge.vercel.app` again returned `POST /analyse 200` with "AI-assisted analysis".
The CORS preflight passes only for the exact production origin and returns 400 for any other Vercel deployment URL,
which the previous frontend reported as "Could not reach BriefReady". The optional `CORS_ORIGIN_REGEX` admits only
this project's own Vercel deployment URLs. Deploy the latest commit by connecting Git or creating a deployment
from `main`; "Redeploy" alone is not enough.


## Extended Round 2 release

Vercel was reconnected to Atchaya0/ScopeForge, and commit 0943396 deployed to production. The improved backend commit 60555dd was pushed and verified at /health. The public frontend uses the unchanged frontend code and the new backend. Signed-out Chrome verified HTTP 200 and AI-assisted analysis in 5.739 seconds.
