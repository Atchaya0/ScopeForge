import { expect, test } from '@playwright/test';

test('examples, dialogs, validation, keyboard access and network recovery', async ({page}) => {
  await page.goto('/');
  const analyse = page.getByRole('button',{name:'Analyse request'});
  await expect(analyse).toBeDisabled();
  await page.getByRole('button',{name:'How it works'}).click();
  await expect(page.getByRole('dialog')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).not.toBeVisible();
  await page.getByRole('button',{name:'Privacy',exact:true}).click();
  await expect(page.getByRole('dialog')).toContainText('configured provider');
  await page.getByRole('button',{name:'Close',exact:true}).click();
  await page.getByLabel('Load an example request').selectOption('Commerce');
  await expect(page.getByLabel('Original request')).toHaveValue(/e-commerce/);
  await page.getByRole('checkbox').check();
  await expect(analyse).toBeEnabled();
  await page.getByLabel('Original request').fill('x'.repeat(6001));
  await expect(analyse).toBeDisabled();
  await page.getByLabel('Original request').fill('Build a dashboard. No login required.');
  await page.route('**/analyse',route=>route.abort('failed'));
  await analyse.click();
  await expect(page.getByRole('alert')).toContainText('Could not reach');
  await page.unroute('**/analyse');
  await page.getByRole('button',{name:'Retry',exact:true}).click();
  await expect(page.getByText('AI-assisted analysis · Needs clarification')).toBeVisible();
  await page.getByRole('button',{name:'Project brief',exact:true}).click();
  await page.getByLabel('Project title').fill('<script>alert("unsafe")</script>');
  await expect(page.getByText('User-edited draft')).toBeVisible();
  page.once('dialog',dialog=>dialog.accept());
  await page.getByRole('button',{name:'Restore generated draft'}).click();
  await expect(page.getByText('Generated draft',{exact:true})).toBeVisible();
});

test('real API manual review, highlight, edit, copy, and analyse again', async ({page, context}, info) => {
  await context.grantPermissions(['clipboard-read','clipboard-write']);
  await page.goto('/');
  if (info.project.name==='desktop') await page.screenshot({path:'../docs/screenshots/workspace.png',fullPage:true});
  await page.getByLabel('Original request').fill('Build a modern e-commerce website quickly with a simple payment system.');
  await page.getByRole('checkbox').check();
  await page.getByRole('button',{name:'Analyse request'}).click();
  await expect(page.getByRole('heading',{name:'E-commerce website'})).toBeVisible();
  await expect(page.getByText('Manual review · Needs clarification')).toBeVisible();
  await page.getByRole('button',{name:/Review “modern”/}).click();
  await expect(page.locator('mark')).toHaveText('modern');
  await expect(page.getByText('Readiness breakdown')).toBeVisible();
  if (info.project.name==='desktop') await page.screenshot({path:'../docs/screenshots/manual-review.png',fullPage:false});
  await page.getByRole('button',{name:'Checklist',exact:true}).click();
  await expect(page.getByText('No deliverables have verified evidence.')).toBeVisible();
  await page.getByRole('button',{name:'Client questions',exact:true}).click();
  await page.getByRole('button',{name:'Move question 1 down',exact:true}).click();
  await page.getByRole('button',{name:'Project brief',exact:true}).click();
  await page.getByLabel('Project title').fill('My reviewed brief');
  await expect(page.getByText('User-edited draft')).toBeVisible();
  await page.getByRole('button',{name:'Copy brief',exact:true}).click();
  await expect(page.getByRole('status')).toHaveText('Brief copied');
  expect(await page.evaluate(() => navigator.clipboard.readText())).toContain('My reviewed brief');
  page.once('dialog', dialog => dialog.dismiss());
  await page.getByRole('button',{name:'New analysis'}).click();
  await expect(page.getByLabel('Project title')).toHaveValue('My reviewed brief');
  page.once('dialog', dialog => dialog.accept());
  await page.getByRole('button',{name:'New analysis'}).click();
  await page.getByLabel('Original request').fill('Build an Android app if the pilot is approved.');
  await page.getByRole('checkbox').check();
  await page.getByRole('button',{name:'Analyse request'}).click();
  await expect(page.getByRole('heading',{name:'Mobile application'})).toBeVisible();
  expect(await page.evaluate(() => document.documentElement.scrollWidth)).toBeLessThanOrEqual(await page.evaluate(() => innerWidth));
});

test('mocked provider through real API confirms only the dashboard', async ({page, context}, info) => {
  await context.grantPermissions(['clipboard-read','clipboard-write']);
  await page.goto('/');
  await page.getByLabel('Original request').fill('Build a dashboard. No login required.');
  await page.getByRole('checkbox').check();
  await page.getByRole('button',{name:'Analyse request'}).click();
  await expect(page.getByText('AI-assisted analysis · Needs clarification')).toBeVisible();
  await page.getByRole('button',{name:/Login No login required/}).click();
  await expect(page.locator('mark')).toHaveText('No login required');
  await page.getByRole('button',{name:'Checklist',exact:true}).click();
  await page.getByRole('checkbox',{name:'Dashboard'}).check();
  await expect(page.getByText('1 of 1 complete')).toBeVisible();
  await expect(page.getByRole('checkbox',{name:'Login'})).toHaveCount(0);
  await page.getByRole('button',{name:'Copy checklist',exact:true}).click();
  expect(await page.evaluate(() => navigator.clipboard.readText())).toBe('[x] Dashboard');
  if (info.project.name==='desktop') await page.screenshot({path:'../docs/screenshots/checklist-fixture.png',fullPage:false});
});

test('one dropped request recovers automatically; HTTP failures explain themselves', async ({page}) => {
  await page.goto('/');
  await page.getByLabel('Original request').fill('Build a dashboard. No login required.');
  await page.getByRole('checkbox').check();
  const analyse = page.getByRole('button',{name:'Analyse request'});
  let dropped = 0;
  await page.route('**/analyse', route => dropped++ === 0 ? route.abort('connectionreset') : route.fallback());
  await analyse.click();
  await expect(page.getByText('AI-assisted analysis · Needs clarification')).toBeVisible();
  expect(dropped).toBe(2);
  await page.unroute('**/analyse');

  page.once('dialog', dialog => dialog.accept());
  await page.getByRole('button',{name:'New analysis'}).click();
  await page.getByLabel('Original request').fill('Build a dashboard.');
  await page.getByRole('checkbox').check();
  for (const [status, text] of [[500,'unexpected error'],[429,'too many requests'],[503,'queue is full']] as const) {
    await page.route('**/analyse', route => route.fulfill({status, contentType:'application/json', body:'{"detail":"x"}'}));
    await analyse.click();
    await expect(page.getByRole('alert')).toContainText(new RegExp(text,'i'));
    await expect(page.getByRole('button',{name:'Retry',exact:true})).toBeVisible();
    await page.unroute('**/analyse');
  }
  await page.getByRole('button',{name:'Retry',exact:true}).click();
  await expect(page.getByText("Manual review · Needs clarification")).toBeVisible();
  await expect(page.getByText("AI-assisted analysis")).toHaveCount(0);
});
