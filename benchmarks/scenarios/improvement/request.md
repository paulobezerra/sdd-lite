Add a CSV export to the statements page.
- A link with the text "Download CSV" on `/dashboard/statements` downloads the statement of the same date from `/dashboard/statements/export?asOf=YYYY-MM-DD`, as `text/csv`, saved as `statements-YYYY-MM-DD.csv`.
- The first line is `customer,email,paid,outstanding,overdue_invoices,late_fee,total_due`, then one line per customer in the order of the page.
- Amounts are in dollars with two decimals, with no currency symbol and no thousands separator.
- Fields with commas or quotes are quoted as usual in CSV. A customer name starting with `=`, `+`, `-`, or `@` is prefixed with `'`.
- Without a session the export redirects to `/login`.
