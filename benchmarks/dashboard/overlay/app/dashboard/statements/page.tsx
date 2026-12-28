import { fetchStatements, parseAsOf } from '@/app/lib/statements-data';
import { formatCurrency } from '@/app/lib/utils';

export default async function Page(props: { searchParams?: Promise<{ asOf?: string }> }) {
  const asOf = parseAsOf((await props.searchParams)?.asOf);
  const statements = await fetchStatements(asOf);

  return (
    <main>
      <h1 className="mb-4 text-xl md:text-2xl">Statements as of {asOf}</h1>
      <p className="mb-4 text-sm text-gray-600">
        Pending invoices older than 30 days pay a 2% late fee, at most $50.00 per customer.
      </p>
      <table className="w-full text-left text-sm">
        <thead>
          <tr>
            <th>Customer</th>
            <th>Paid</th>
            <th>Outstanding</th>
            <th>Overdue invoices</th>
            <th>Late fee</th>
            <th>Total due</th>
          </tr>
        </thead>
        <tbody>
          {statements.map((s) => (
            <tr key={s.email} data-customer={s.email}>
              <td data-col="name">{s.name}</td>
              <td data-col="paid">{formatCurrency(s.paid)}</td>
              <td data-col="outstanding">{formatCurrency(s.outstanding)}</td>
              <td data-col="overdue">{s.overdueCount}</td>
              <td data-col="late-fee">{formatCurrency(s.lateFee)}</td>
              <td data-col="total-due">{formatCurrency(s.totalDue)}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  );
}
