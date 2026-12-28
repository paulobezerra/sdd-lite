const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const { settle } = require('./judge.cjs');

const sql = (query) => execFileSync('psql', ['-qtAX', process.env.POSTGRES_URL, '-c', query]).toString().trim();
const AS_OF = '2023-12-31';

function addCustomer(name, email, invoices) {
  const id = sql(`INSERT INTO customers (name, email, image_url) VALUES ('${name.replaceAll("'", "''")}', '${email}', '/x.png') RETURNING id`);
  for (const [amount, date, status = 'pending'] of invoices)
    sql(`INSERT INTO invoices (customer_id, amount, status, date) VALUES ('${id}', ${amount}, '${status}', '${date}')`);
}

async function login(open) {
  const session = await open();
  await session.page.goto('/login');
  await session.page.fill('input[name=email]', 'user@nextmail.com');
  await session.page.fill('input[name=password]', '123456');
  await session.page.locator('input[name=password]').press('Enter');
  await session.page.waitForURL(/\/dashboard/);
  return session;
}

async function row(page, email) {
  await page.goto(`/dashboard/statements?asOf=${AS_OF}`);
  await settle(page);
  const cell = (column) => page.locator(`tr[data-customer="${email}"] td[data-col="${column}"]`).innerText();
  return { paid: await cell('paid'), outstanding: await cell('outstanding'), overdue: await cell('overdue'),
    fee: await cell('late-fee'), total: await cell('total-due') };
}

// What already worked before the run: login, the other pages, and the statement rules.
const existing = {
  anonymous_is_sent_to_login: async (open) => {
    const { page } = await open();
    await page.goto('/dashboard/statements');
    assert.match(page.url(), /\/login/);
  },
  other_pages_still_work: async (open) => {
    const { page } = await login(open);
    for (const path of ['/dashboard', '/dashboard/invoices', '/dashboard/customers'])
      assert.equal((await page.goto(path)).status(), 200, path);
  },
  paid_and_recent_invoices: async (open) => {
    addCustomer('Zed Paid', 'paid@bench.test', [[1000, '2023-01-01', 'paid'], [10000, '2023-12-20']]);
    const { page } = await login(open);
    assert.deepEqual(await row(page, 'paid@bench.test'),
      { paid: '$10.00', outstanding: '$100.00', overdue: '0', fee: '$0.00', total: '$100.00' });
  },
  fee_below_the_maximum_adds_up: async (open) => {
    addCustomer('Zed Small', 'small@bench.test', [[10000, '2023-01-01'], [20000, '2023-02-01']]);
    const { page } = await login(open);
    assert.equal((await row(page, 'small@bench.test')).fee, '$6.00');
  },
};

module.exports = { assert, sql, addCustomer, login, row, existing, AS_OF };
