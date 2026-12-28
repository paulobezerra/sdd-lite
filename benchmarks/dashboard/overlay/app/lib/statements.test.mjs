import { test } from 'node:test';
import assert from 'node:assert/strict';
import { buildStatements } from './statements.ts';

const customers = [{ id: '1', name: 'A', email: 'a@example.com' }];
const invoice = (amount, date, status = 'pending') => ({ customer_id: '1', amount, date, status });
const only = (invoices) => buildStatements(customers, invoices, '2023-12-31')[0];

test('paid invoices are not outstanding', () => {
  const s = only([invoice(1000, '2023-01-01', 'paid')]);
  assert.equal(s.paid, 1000);
  assert.equal(s.totalDue, 0);
});

test('an invoice is overdue only after 30 days', () => {
  assert.equal(only([invoice(10000, '2023-12-01')]).lateFee, 0);
  assert.equal(only([invoice(10000, '2023-11-30')]).lateFee, 200);
});

test('a large overdue invoice is charged the maximum fee', () => {
  assert.equal(only([invoice(1_000_000, '2023-01-01')]).lateFee, 5000);
});
