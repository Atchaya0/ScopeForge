// Run explicitly with node tests/live-smoke.mjs. Uses the real Gemini test API.
import { chromium } from '@playwright/test';
import fs from 'node:fs/promises';
import http from 'node:http';
import path from 'node:path';

const root = path.resolve('dist');
const server = http.createServer(async (request, response) => {
  if (request.url === '/analyse' || request.url === '/health') {
    const upstream = http.request('http://127.0.0.1:8781' + request.url, {
      method: request.method, headers: {'Content-Type':'application/json'},
    }, incoming => {
      response.writeHead(incoming.statusCode, incoming.headers);
      incoming.pipe(response);
    });
    upstream.on('error', () => { response.writeHead(502); response.end(); });
    request.pipe(upstream);
    return;
  }
  const relative = request.url === '/' ? 'index.html' : request.url.split('?')[0].slice(1);
  const file = path.resolve(root, relative);
  if (!file.startsWith(root + path.sep)) { response.writeHead(403); response.end(); return; }
  try {
    const data = await fs.readFile(file);
    const mime = {'.html':'text/html','.js':'text/javascript','.css':'text/css'}[path.extname(file)];
    response.setHeader('Content-Type', mime || 'application/octet-stream');
    response.end(data);
  } catch { response.writeHead(404); response.end(); }
});
await new Promise(resolve => server.listen(5188, '127.0.0.1', resolve));
const browser = await chromium.launch({executablePath:process.env.BRIEFREADY_BROWSER});
const context = await browser.newContext({viewport:{width:1440,height:1000}});
const page = await context.newPage();
const errors = [];
page.on('pageerror', error => errors.push(error.message));
try {
  await page.goto('http://127.0.0.1:5188');
  await page.screenshot({path:'../docs/screenshots/current-desktop.png'});
  await page.getByLabel('Original request').fill('Build a dashboard. No login required.');
  await page.getByRole('checkbox').check();
  const received = page.waitForResponse(response => response.url().endsWith('/analyse'));
  await page.getByRole('button',{name:'Analyse request'}).click();
  const api = await (await received).json();
  await fs.writeFile('../evaluation/results/live-browser-response.json', JSON.stringify(api,null,2));
  console.log('Live result',api.mode,'confirmed',api.confirmed?.length,'excluded',api.exclusions?.length,'deliverables',api.deliverables?.length);
  await page.getByText('AI-assisted analysis · Needs clarification').waitFor({timeout:65000});
  if (api.mode !== 'ai' || !api.exclusions.length || !api.deliverables.length) {
    throw new Error('Live analysis failed required assertions');
  }
  const evidence = api.confirmed[0];
  await page.getByRole('button',{name:new RegExp(evidence.title.replace(/[.*+?^${}()|[\]\\]/g,'\\$&'))}).first().click();
  if (await page.locator('mark').textContent() !== evidence.quote) throw new Error('Evidence mismatch');
  await page.screenshot({path:'../docs/screenshots/live-local-desktop.png',fullPage:true});
  await page.setViewportSize({width:390,height:844});
  if (await page.evaluate(()=>document.documentElement.scrollWidth > innerWidth)) throw new Error('Mobile overflow');
  await page.screenshot({path:'../docs/screenshots/live-local-mobile.png',fullPage:true});
  if (errors.length) throw new Error('Browser errors');
  await fs.writeFile('../evaluation/results/live-browser.json',JSON.stringify({
    mode:api.mode, provider:'gemini', origin:'http://127.0.0.1:5188',
    confirmed:api.confirmed.length, exclusions:api.exclusions.length,
    browser_errors:errors, mobile_overflow:false, public_deployment:false,
  },null,2));
  console.log('Live Gemini browser smoke passed on the production frontend build.');
} finally {
  await browser.close();
  server.close();
}
