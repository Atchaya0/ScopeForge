import { defineConfig, devices } from '@playwright/test';
const executablePath = process.env.BRIEFREADY_BROWSER;
export default defineConfig({
  testDir: './tests', workers: 1, use: {baseURL:'http://127.0.0.1:5186', launchOptions:{executablePath}},
  projects: [{name:'desktop',use:{...devices['Desktop Chrome']}},{name:'mobile',use:{...devices['Pixel 7']}}],
  webServer:[
    {command:'npm run dev -- --host 127.0.0.1 --port 5186 --strictPort',url:'http://127.0.0.1:5186',
      env:{BRIEFREADY_PROXY_TARGET:'http://127.0.0.1:8765',VITE_API_URL:''}},
    {command:'python -m uvicorn browser_app:app --app-dir ../backend/tests --host 127.0.0.1 --port 8765 --no-access-log --no-proxy-headers',
      url:'http://127.0.0.1:8765/health'},
  ],
});