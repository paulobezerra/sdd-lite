// Shared by the hidden tests: a browser, named checks, and one JSON line at the end.
const { chromium } = require('playwright');

const BASE = 'http://127.0.0.1:3000';

async function judge(checks) {
  const browser = await chromium.launch();
  const results = {};
  const open = async () => {
    const context = await browser.newContext({ baseURL: BASE });
    context.setDefaultTimeout(8000);
    return { context, page: await context.newPage() };
  };
  for (const [name, check] of Object.entries(checks)) {
    try { await check(open); results[name] = true; }
    catch (error) { results[name] = false; console.error(name, String(error.message).split('\n')[0]); }
  }
  await browser.close();
  console.log('RESULTS ' + JSON.stringify(results));
}

const settle = (page) => page.waitForLoadState('networkidle');

async function submit(page, field, value) {
  await page.fill(`input[name=${field}]`, value);
  await page.locator(`input[name=${field}]`).press('Enter');
  await page.waitForTimeout(700);
  await settle(page);
}

module.exports = { judge, settle, submit, BASE };
