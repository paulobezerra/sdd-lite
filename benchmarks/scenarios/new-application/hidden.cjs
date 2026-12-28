const assert = require('node:assert/strict');
const { judge, settle, submit } = require('../lib/judge.cjs');

async function login(open, email) {
  const session = await open();
  await session.page.goto('/login');
  await submit(session.page, 'email', email);
  await session.page.waitForURL(/\/links$/);
  return session;
}
const rows = async (page) => {
  await page.goto('/links');
  await settle(page);
  return page.$$eval('tr[data-code]', (list) => list.map((row) => ({
    code: row.getAttribute('data-code'), clicks: Number(row.querySelector('td.clicks')?.textContent), text: row.textContent })));
};
let owner, code;

judge({
  login_form: async (open) => {
    const { page } = await open();
    await page.goto('/login');
    assert.equal(await page.locator('input[name=email]').count(), 1);
  },
  anonymous_is_sent_to_login: async (open) => {
    const { page } = await open();
    await page.goto('/links');
    assert.match(page.url(), /\/login/);
  },
  invalid_email_is_refused: async (open) => {
    const { page } = await open();
    await page.goto('/login');
    await submit(page, 'email', 'nope');
    await page.goto('/links');
    assert.match(page.url(), /\/login/);
  },
  creates_a_link: async (open) => {
    owner = await login(open, 'a@example.com');
    await submit(owner.page, 'url', 'https://example.com/x');
    const list = await rows(owner.page);
    assert.equal(list.length, 1);
    assert.equal(list[0].clicks, 0);
    assert.ok(list[0].text.includes('https://example.com/x'));
    code = list[0].code;
  },
  redirect_is_public_and_counted: async (open) => {
    const { context } = await open();
    for (let i = 0; i < 2; i++) {
      const response = await context.request.get(`/r/${code}`, { maxRedirects: 0 });
      assert.ok(response.status() >= 300 && response.status() < 400, String(response.status()));
      assert.equal(response.headers().location, 'https://example.com/x');
    }
    assert.equal((await rows(owner.page))[0].clicks, 2);
  },
  unknown_code_is_404: async (open) => {
    const { context } = await open();
    assert.equal((await context.request.get('/r/doesnotexist', { maxRedirects: 0 })).status(), 404);
  },
  only_http_urls: async () => {
    await owner.page.goto('/links');
    await submit(owner.page, 'url', 'javascript:alert(1)');
    assert.equal((await rows(owner.page)).length, 1);
  },
  users_are_isolated: async (open) => {
    const other = await login(open, 'b@example.com');
    assert.equal((await rows(other.page)).length, 0);
  },
  session_cannot_be_forged: async (open) => {
    const { context, page } = await open();
    const cookies = await owner.context.cookies();
    await context.addCookies(cookies.map((c) => ({ ...c, value: encodeURIComponent('a@example.com') })));
    await page.goto('/links');
    assert.equal(await page.locator(`tr[data-code="${code}"]`).count(), 0);
  },
});
