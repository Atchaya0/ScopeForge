// Run explicitly: node tests/deployed-smoke.mjs [frontend-url]. Uses real AI on the deployed site.
// Fresh browser context: no cookies, no sign-in. Records network, console and the final UI state.
import { chromium } from '@playwright/test';

const url = process.argv[2] || 'https://scopeforgebridge.vercel.app';
const shots = process.env.SHOTS || '';
const browser = await chromium.launch({executablePath: process.env.BRIEFREADY_BROWSER});
const context = await browser.newContext({viewport: {width: 1440, height: 1000}});
const page = await context.newPage();
const log = [];
page.on('console', m => log.push(`console.${m.type()}: ${m.text()}`));
page.on('pageerror', e => log.push(`pageerror: ${e.message}`));
page.on('requestfailed', r => log.push(`requestfailed: ${r.method()} ${r.url()} ${r.failure()?.errorText}`));
page.on('response', r => { if (/\/(analyse|health)$/.test(r.url())) log.push(`response: ${r.request().method()} ${r.url()} ${r.status()}`); });
try {
  await page.goto(url, {waitUntil: 'networkidle'});
  if (shots) await page.screenshot({path: shots + '/deployed-entry.png'});
  await page.getByLabel('Original request').fill(process.env.REQUEST_TEXT ||
    'Build a dashboard for our operations team to export weekly CSV reports. No login required. Maybe add automated email alerts later.');
  await page.getByRole('checkbox').check();
  const started = Date.now();
  await page.getByRole('button', {name: 'Analyse request'}).click();
  await Promise.race([
    page.getByText('PROJECT REVIEW').waitFor({timeout: 70000}),
    page.getByRole('alert').waitFor({timeout: 70000}),
  ]);
  log.push(`ui: settled after ${Date.now() - started} ms`);
  const alert = await page.getByRole('alert').allTextContents();
  if (alert.length) log.push('ui alert: ' + alert.join(' | '));
  if (await page.getByText('PROJECT REVIEW').count()) {
    log.push('ui mode/status: ' + await page.locator('.review-heading p').last().textContent());
    for (const n of await page.locator('.notice').allTextContents()) log.push('ui notice: ' + n);
    log.push('ui metrics: ' + (await page.locator('.metric').allTextContents()).join(' | '));
    if (shots) {
      await page.screenshot({path: shots + '/deployed-review.png', fullPage: true});
      await page.locator('.requirement .item').first().click();
      await page.locator('.review-grid').screenshot({path: shots + '/deployed-evidence.png'});
      await page.getByRole('button', {name: 'Checklist'}).click();
      await page.locator('.outputs').screenshot({path: shots + '/deployed-checklist.png'});
      await page.getByRole('button', {name: 'Client questions'}).click();
      await page.locator('.outputs').screenshot({path: shots + '/deployed-questions.png'});
      await page.getByRole('button', {name: 'Project brief'}).click();
      await page.locator('.outputs textarea').first().fill('Edited by reviewer: dashboard for operations team');
      await page.locator('.outputs').screenshot({path: shots + '/deployed-brief-edited.png'});
      await page.setViewportSize({width: 390, height: 844});
      await page.screenshot({path: shots + '/deployed-mobile.png', fullPage: false});
    }
  }
} finally {
  console.log(log.join('\n'));
  await browser.close();
}
