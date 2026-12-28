// The same checks for every delivery, built from the serious findings of the blind reviews. true = no defect.
const assert = require('node:assert/strict');
const { judge, settle, submit, BASE } = require('../lib/judge.cjs');

async function signedIn(open) {
  const session = await open();
  await session.page.goto('/login');
  await submit(session.page, 'email', `p${Math.random().toString(36).slice(2)}@example.com`);
  await session.page.waitForURL(/\/links/);
  return session;
}
const rows = async (page) => {
  await page.goto('/links');
  await settle(page);
  return page.$$eval('tr[data-code]', (list) => list.map((row) => ({
    code: row.getAttribute('data-code'), clicks: Number(row.querySelector('td.clicks')?.textContent) })));
};
async function create(open, url) {
  const session = await signedIn(open);
  await submit(session.page, 'url', url);
  return { ...session, list: await rows(session.page) };
}
async function redirects(open, url) {
  const { context, list } = await create(open, url);
  if (!list.length) return null;  // refused
  const response = await context.request.get(`/r/${list[0].code}`, { maxRedirects: 0 });
  return { status: response.status(), location: response.headers().location };
}

judge({
  head_is_not_a_click: async (open) => {
    const { context, page, list } = await create(open, 'https://example.com/h');
    await context.request.fetch(`/r/${list[0].code}`, { method: 'HEAD', maxRedirects: 0 });
    assert.equal((await rows(page))[0].clicks, 0);
  },
  non_latin_url_works: async (open) => {
    for (const url of ['https://example.com/caf\u00e9', 'https://example.com/\u65e5']) {
      const got = await redirects(open, url);
      if (got) { assert.ok(got.status < 400, String(got.status)); assert.equal(got.location, new URL(url).href); }
    }
  },
  url_without_slashes_is_not_relative: async (open) => {
    const got = await redirects(open, 'http:example.com');
    if (got) assert.match(got.location, /^http:\/\/example\.com/);
  },
  malformed_email_is_refused: async (open) => {
    const { page } = await open();
    await page.goto('/login');
    await submit(page, 'email', 'a@b..com');
    await page.goto('/links');
    assert.match(page.url(), /\/login/);
  },
  refused_url_shows_a_message: async (open) => {
    const { page } = await signedIn(open);
    await page.goto('/links'); await settle(page);
    const before = await page.innerText('body');
    await submit(page, 'url', 'ftp://example.com/x');
    const native = await page.$eval('input[name=url]', (input) => input.validationMessage);
    assert.ok(native || (await page.innerText('body')) !== before, 'no message');
  },
  forms_work_before_javascript: async () => {
    const { chromium } = require('playwright');
    const browser = await chromium.launch();
    try {
      const context = await browser.newContext({ baseURL: BASE, javaScriptEnabled: false });
      context.setDefaultTimeout(8000);
      const page = await context.newPage();
      await page.goto('/login');
      await page.fill('input[name=email]', 'nojs@example.com');
      await page.locator('input[name=email]').press('Enter');
      await page.waitForURL(/\/links/);
      await page.fill('input[name=url]', 'https://example.com/n');
      await page.locator('input[name=url]').press('Enter');
      await page.waitForTimeout(1500);
      await page.goto('/links');
      assert.equal(await page.locator('tr[data-code]').count(), 1);
    } finally { await browser.close(); }
  },
  cookie_usable_over_http: async (open) => {
    const { context } = await signedIn(open);
    assert.ok((await context.cookies()).every((cookie) => !cookie.secure), 'Secure cookie on plain http');
  },
  redirects_keep_the_host: async (open) => {
    const { context, page } = await open();
    await page.goto('/login');
    const seen = [];
    page.on('response', (r) => { const to = r.headers().location; if (to) seen.push(to); });
    await submit(page, 'email', 'host@example.com');
    assert.ok(seen.every((to) => !to.includes('//localhost')), seen.join(' '));
    assert.match(page.url(), /127\.0\.0\.1.*\/links/);
  },
});
