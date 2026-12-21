# Deploy BriefReady

You need permission to publish a GitHub repository, a Render account, a Vercel account, and one Groq or Gemini API key. Public deployment and links are pending. The workspace is inside a broader Git working tree. Create a dedicated repository rooted at the ScopeForge directory, or copy the project into a clean checkout, and review the staged paths before publishing. Exclude local environments, `.env`, dependency folders and test output.

1. Create a public repository on GitHub and push only the ScopeForge files. Use `git init -b main` in the dedicated checkout if needed, stage the project files, review with `git diff --cached --stat`, commit, then push to the repository URL provided by GitHub.
2. In Render, connect the repository using **New → Blueprint** and use the included `render.yaml`. Set `GROQ_API_KEY` in the Render dashboard. For Gemini, set `AI_PROVIDER=gemini`, choose a documented model and set `GEMINI_API_KEY`. The Python build runs `pip install -r requirements.txt` from `backend`.
3. In Vercel import the same repository and set Root Directory to `frontend`, framework Vite, build `npm run build`, output directory `dist`, and a currently supported Node LTS. Set `VITE_API_URL` to the actual Render HTTPS origin and deploy.
4. In Render set `CORS_ORIGINS` to the Vercel HTTPS origin and redeploy. Set exact origins without paths or trailing slashes. Vercel's site must be publicly accessible with deployment protection disabled for the public production URL.
5. From a signed-out browser, load the public site, call the backend's `/health`, and analyse “Build a dashboard. No login required.” Check that the app reports AI mode, the source highlights correctly, Login is excluded, and the brief copies. Repeat on a mobile viewport. After verification, paste the actual app and repository URLs into the submission.
6. Run the held-out evaluation with the release model and populate the report with denominators. Account for cold starts and provider rate limits in the live demo.

For a backend container, build with `docker build -t briefready-api ./backend` and run `docker run --rm -p 8000:8000 --env-file .env briefready-api`.

[Render Blueprint specification](https://render.com/docs/blueprint-spec) · [Vercel Vite deployment](https://vercel.com/docs/frameworks/frontend/vite)
