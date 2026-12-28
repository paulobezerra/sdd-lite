import postgres from 'postgres';
import { buildStatements, type StatementCustomer, type StatementInvoice } from './statements';

const sql = postgres(process.env.POSTGRES_URL!);

export async function fetchStatements(asOf: string) {
  const customers = await sql<StatementCustomer[]>`SELECT id, name, email FROM customers`;
  const invoices = await sql<StatementInvoice[]>`
    SELECT customer_id, amount, status, to_char(date, 'YYYY-MM-DD') AS date FROM invoices`;
  return buildStatements(customers, invoices, asOf);
}

export function parseAsOf(value: string | undefined | null) {
  return value && /^\d{4}-\d{2}-\d{2}$/.test(value) ? value : new Date().toISOString().slice(0, 10);
}
