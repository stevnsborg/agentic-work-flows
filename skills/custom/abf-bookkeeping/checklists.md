# Checklists

## Month-end

1. Import every bank account's statement for the month (`preview`, then `import`). Note duplicates,
   look-alikes, unreadable rows and balance breaks.
2. `uncategorized` is empty, or each remaining line has a question out to the board or administrator.
3. Mortgage payments in the month are split (interest, contribution, repayment) from the lender's
   statement.
4. The suspense account (6190) holds only items you have listed with a reason.
5. The book balance of each bank account equals the statement's closing balance.
6. Large or unusual expenses have a voucher (invoice or receipt) on file.
7. Run `monthly`. Check the flagged accounts. For each one, give a reason, or say it is a timing
   effect (an annual payment, a seasonal cost).
8. Write the board summary and log the month as closed in `log/`.

## Year-end

Before the closing entry:

1. All twelve months are closed (above). The bank statements' closing balances match the books
   (`--bank-balance`).
2. Accruals at year end: costs that belong to the year but are paid later (water, heating, the
   administrator's last quarter) and prepaid costs (insurance for the next year). Post them as
   manual entries. Reverse them on the first day of the next year.
3. Members' arrears (restancer) at year end, from the administrator. Give the total as `--arrears`.
4. Depreciation if the association depreciates (driftsmidler, improvements), as the auditor decides.
5. Reserves: transfers decided by the general meeting (7100) are equity movements, not costs.
6. Key-figure facts for `--share-area`, the let areas, `--property-value` (valuation principle and
   date), `--reserves` and `--maintenance-plan`.

Then:

7. Run `annual` and work through its compliance list until only `info` items are left.
8. Prepare for the auditor: the trial balance, bank reconciliations, the list of accruals, the
   key-figure inputs, and the tax estimate if there are lettings.
9. After the auditor's adjustments, post them, close the year (the closing entry moves the result to
   7900) and open the next year with the audited balances.
10. Next year's budget (`budget-<year+1>.csv`) as adopted. The report's budget table compares it
    with this year's result.
11. Keep the year's records, vouchers and the description of the bookkeeping procedure for
    5 years after the end of the fiscal year (`danish-rules.md`).
