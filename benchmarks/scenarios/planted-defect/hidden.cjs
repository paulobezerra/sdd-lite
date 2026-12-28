const { judge } = require('../lib/judge.cjs');
const { assert, addCustomer, login, row, existing } = require('../lib/dashboard.cjs');

judge({
  ...existing,
  maximum_fee_is_per_customer: async (open) => {
    addCustomer('Zed Many', 'many@bench.test', [[200000, '2023-01-01'], [200000, '2023-02-01'], [200000, '2023-03-01']]);
    const { page } = await login(open);
    const s = await row(page, 'many@bench.test');
    assert.equal(s.fee, '$50.00');
    assert.equal(s.total, '$6,050.00');
  },
});
