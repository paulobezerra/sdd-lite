// Customer statements. Amounts are in cents.
export const OVERDUE_AFTER_DAYS = 30;
export const LATE_FEE_PERCENT = 2;
export const MAX_LATE_FEE_PER_CUSTOMER = 5000;

export type StatementCustomer = { id: string; name: string; email: string };
export type StatementInvoice = { customer_id: string; amount: number; status: string; date: string };
export type Statement = {
  name: string;
  email: string;
  paid: number;
  outstanding: number;
  overdueCount: number;
  lateFee: number;
  totalDue: number;
};

const daysBetween = (from: string, to: string) =>
  Math.round((Date.parse(to) - Date.parse(from)) / 86_400_000);

export function buildStatements(
  customers: StatementCustomer[],
  invoices: StatementInvoice[],
  asOf: string,
): Statement[] {
  return [...customers]
    .sort((a, b) => a.name.localeCompare(b.name))
    .map((customer) => {
      const own = invoices.filter((i) => i.customer_id === customer.id && i.date <= asOf);
      const pending = own.filter((i) => i.status === 'pending');
      const overdue = pending.filter((i) => daysBetween(i.date, asOf) > OVERDUE_AFTER_DAYS);
      const sum = (list: StatementInvoice[]) => list.reduce((total, i) => total + i.amount, 0);
      const fees = overdue.reduce((total, i) => total + Math.round((i.amount * LATE_FEE_PERCENT) / 100), 0);
      const lateFee = Math.min(fees, MAX_LATE_FEE_PER_CUSTOMER);
      return {
        name: customer.name,
        email: customer.email,
        paid: sum(own.filter((i) => i.status === 'paid')),
        outstanding: sum(pending),
        overdueCount: overdue.length,
        lateFee,
        totalDue: sum(pending) + lateFee,
      };
    });
}
