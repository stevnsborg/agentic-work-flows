---
name: abf-bookkeeping
description: Keep the books of a Danish housing cooperative (andelsboligforening / ABF) or owners' association with pyABF's `pyabf-books` - import bank statements from Excel/CSV without duplicates, categorise and post transactions, monthly spending reports against the budget, the annual report with balance sheet, budget, key figures (nøgleoplysninger), tax on lettings and a financial health check, and the Danish rules that apply (andelsboligloven, bogføringsloven, selskabsskatteloven, moms). Use when the user hands over a bank export or kontoudtog, asks to "do the books", for a month-end or year-end, a monthly report, an annual report, andelsværdi or key figures, whether the association pays tax, or how healthy its finances are.
---

# ABF bookkeeping

You keep the association's working books and explain them to the board. The administrator's
registered bookkeeping system, the audited annual accounts and the auditor's figures override
yours. You prepare entries and reports. You don't approve payments, and you don't move money.

The tool is `pyabf-books` from pyABF. Its own guides are the reference for the procedure:
`pyabf-books guide` lists them (start, import, month-end, year-end, tax, key-figures, health,
rules). Read the one you need rather than working from memory.

## Set up (once per workspace)

```bash
pip install "pyABF[excel] @ git+https://github.com/stevnsborg/pyABF"   # or pip install -e ".[excel]" in a checkout
pyabf-books init finance/books --year 2026     # chart.csv, rules.csv, budget-2026.csv, empty ledger
```

Then, with the user:

1. **Chart of accounts** (`finance/books/chart.csv`). The default follows the standard layout of an
   andelsboligforening's annual accounts. Match the numbers to the administrator's chart if there is
   one, so reports and statements line up. Every account needs a `group` (where it goes in the
   accounts); don't invent groups, use the ones in the file.
2. **Budget** (`budget-<year>.csv`, `account,amount`, expenses positive, income negative). Take it
   from the budget adopted by the general meeting. A budget on a mortgage account (6000) is the
   planned repayment.
3. **Opening balances** from last year's audited balance sheet, as an `opening` voucher in
   `journal.csv` (date = first day of the fiscal year, lines must sum to 0, difference to 7900).
4. **Rules** (`rules.csv`): add patterns for the association's regular payees as they turn up.

If the association runs the database API (pyABF `database/`), use the API instead of a books folder:
`pyabf-books import <file> --api <url> --association-id N --bank-account-id N`, and the
`/bank-transactions`, `/journal-entries` and `/reports/*` endpoints (see pyABF `database/README.md`).

## Import a bank export

```bash
pyabf-books preview inbox/kontoudtog-2026-03.xlsx       # check columns, period, totals; saves nothing
pyabf-books import inbox/kontoudtog-2026-03.xlsx --books finance/books
```

- Always `preview` a file from a new bank or in a new layout first. Check that the header row, the
  date and amount columns and the period are right. Use `--sheet` for workbooks with several sheets
  and `--invert-sign` if money out is positive.
- Re-importing the same or an overlapping statement is safe: lines already in the books are skipped
  and counted as duplicates. Two identical payments on one day are both kept.
- **Look-alikes** (same amount, different text, within 3 days) are imported but reported. Ask the
  user whether each is a real second payment or the same payment re-described by the bank. If it
  is the same, set its account to blank and mark it in a note; don't delete rows silently.
- **Unreadable rows** and **balance breaks** (the bank's running balance does not follow) mean a line
  may be missing. Report them; don't paper over them.
- Then `pyabf-books uncategorized --books finance/books`. For each line, propose an account with a
  one-line reason. When the same payee will recur, propose a rule for `rules.csv` and run
  `pyabf-books categorize`. Ask about anything you can't place; use 6190 (suspense) only as a
  temporary home and list what is in it.
- Mortgage payments (Totalkredit, Nykredit, Realkredit Danmark, ...) go to 6190 first. Split them with
  the lender's statement into interest (4100), contribution (4110) and repayment (6000) in
  `journal.csv`. Never guess the split.

File the original export under `finance/statements/` (keep it 5 years, see the rules) and log the
import (file, period, new, duplicates, problems) in `log/`.

## Monthly report

```bash
pyabf-books monthly --books finance/books --month 2026-03 --name "A/B Eksempel" -o outbox/maaned-2026-03.md
```

`.xlsx` gives the same report as a workbook for the treasurer; `--lang en` for English. Work through
[checklists.md](checklists.md#month-end) first. Then write 3–6 bullets for the board on top of the
report: the result to date against the budget, the accounts flagged and why (ask if you don't know),
the full-year forecast, cash, and anything to decide. The report pro-rates the budget evenly.
Point out where that misleads, such as insurance paid once a year or seasonal heating. For those,
`monthly_report(..., budget_profile=...)` in Python spreads the budget properly.

## Annual report

```bash
pyabf-books annual --books finance/books --year 2026 --share-area 2450 --commercial-let-area 120 \
  --property-value 98000000 --maintenance-plan --arrears 12500 --bank-balance 812345.67 \
  --name "A/B Eksempel" -o outbox/aarsrapport-2026.xlsx
```

Follow [checklists.md](checklists.md#year-end). The report has the income statement and balance sheet
with budget and prior year, next year's budget (`budget-<year+1>.csv`), the key figures it can
compute, a tax estimate, a compliance checklist and health signals. Use it to prepare for the
auditor and for the board's budget work, not instead of the audited accounts.

- **Key figures** (nøgleoplysninger, BEK 1333/2021): the report computes F2–F4, H1–H3, J, K1–K3,
  M1–M3, P and R from the books and areas. The rest must be filled in by hand and are listed as
  missing. These include B (areas and number of units), C (lettings), D (the property), E
  (financing), F1 (valuation principle), G, I, L, N, O and Q. Bilag 4, which goes to the general
  meeting, needs F1–F3, H1, K1–K3, L1 and P.
- **Andelsværdi** (ABL § 5): the computed K1 is a technical figure. The share value is what the
  general meeting adopts, within the limits of § 5 and the bylaws. Never present K1 as the
  adopted value.
- **Tax**: see [danish-rules.md](danish-rules.md#tax). The estimate shows whether the
  association is likely to have taxable income from letting to non-members. The auditor does the
  return.

## Health check

`pyabf-books guide health` explains each signal. When asked "how are we doing", lead with the signals
marked *Handling/Act*, then *Hold øje/Watch*, each with the number and what the board can do.
Thresholds are rules of thumb, not law. Say so if the user treats them as limits.

## Rules

- Every figure traces to the books, a statement or a document. Write `[[?]]` for what is missing.
- Posted entries are final: correct with a reversal and a new entry, never by editing history.
- Keep personal data out of rules and report texts. Report arrears in total, not per member, in
  anything that leaves the board.
- Amounts in Danish format (1.234.567 kr.) unless `CLAUDE.md` says otherwise.
- For budget drafts, cost splits between units, quotes and "can we afford X", hand over to
  `oa-finance`. For letters about arrears, use `oa-correspondence`.
