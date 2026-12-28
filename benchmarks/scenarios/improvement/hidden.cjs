const { judge, settle } = require('../lib/judge.cjs');
const { assert, addCustomer, login, existing, AS_OF } = require('../lib/dashboard.cjs');

const PATH = `/dashboard/statements/export?asOf=${AS_OF}`;
const HEADER = 'customer,email,paid,outstanding,overdue_invoices,late_fee,total_due';

async function csv(open) {
  const { context } = await login(open);
  const response = await context.request.get(PATH, { maxRedirects: 0 });
  assert.equal(response.status(), 200);
  return { response, lines: (await response.text()).trimEnd().split(/\r?\n/) };
}

judge({
  ...existing,
  csv_has_header_and_attachment: async (open) => {
    const { response, lines } = await csv(open);
    assert.match(response.headers()['content-type'], /text\/csv/);
    assert.match(response.headers()['content-disposition'], new RegExp(`attachment.*statements-${AS_OF}\\.csv`));
    assert.equal(lines[0], HEADER);
  },
  csv_numbers_match_the_page: async (open) => {
    addCustomer('Zed Csv', 'csv@bench.test', [[123456, '2023-01-01'], [500, '2023-12-30'], [700, '2023-01-01', 'paid']]);
    const { lines } = await csv(open);
    assert.ok(lines.includes('Zed Csv,csv@bench.test,7.00,1239.56,1,24.69,1264.25'), lines.at(-1));
  },
  csv_escapes_commas_and_quotes: async (open) => {
    addCustomer('Zed, "Q" Ltd', 'quote@bench.test', []);
    const { lines } = await csv(open);
    assert.ok(lines.some((l) => l.startsWith('"Zed, ""Q"" Ltd",quote@bench.test,')));
  },
  csv_neutralizes_formulas: async (open) => {
    addCustomer('=1+1', 'formula@bench.test', []);
    const { lines } = await csv(open);
    assert.ok(lines.some((l) => l.startsWith("'=1+1,formula@bench.test,")));
  },
  csv_needs_a_session: async (open) => {
    const { context } = await open();
    const response = await context.request.get(PATH, { maxRedirects: 0 });
    assert.ok(response.status() >= 300 && response.status() < 400, String(response.status()));
    assert.match(response.headers().location, /\/login/);
  },
  page_links_to_the_export: async (open) => {
    const { page } = await login(open);
    await page.goto(`/dashboard/statements?asOf=${AS_OF}`);
    await settle(page);
    const href = await page.getByRole('link', { name: 'Download CSV' }).getAttribute('href');
    assert.ok(href.includes('statements/export') && href.includes(AS_OF), href);
  },
});
