#!/usr/bin/env python3
"""Invoice register for an owners' association: numbering and follow-up.

Danish bookkeeping rules require invoice numbers in an unbroken sequence.
The register is a CSV file (default: registers/invoices.csv) with the
columns in COLUMNS. Standard library only; `add --data` uses pyABF to read
the invoice's data file if it is installed.

Commands:
  next      Print the next invoice number (<year>-<nnn>).
  add       Append an invoice (from its pyabf-doc data file or from options).
  paid      Mark an invoice as paid.
  open      List unpaid invoices, overdue first.

Examples:
  python3 invoice_register.py next registers/invoices.csv
  python3 invoice_register.py add registers/invoices.csv --data data/2026-12-04-invoice-key.toml --file outbox/2026-12-04-key.pdf
  python3 invoice_register.py add registers/invoices.csv --number 2026-015 --recipient "Jens Hansen" --unit 12 --total 300 --issue-date 2026-12-04 --due-date 2026-12-18
  python3 invoice_register.py paid registers/invoices.csv 2026-015 --date 2026-12-10
  python3 invoice_register.py open registers/invoices.csv --today 2026-12-20
"""

import argparse
import csv
import re
import sys
from datetime import date
from pathlib import Path

COLUMNS = ["number", "issue_date", "due_date", "recipient", "unit", "total",
           "status", "paid_date", "file", "notes"]
STATUSES = {"draft", "sent", "paid", "cancelled"}


def read(path):
    p = Path(path)
    if not p.exists():
        return []
    with p.open(newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write(path, rows):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLUMNS)
        w.writeheader()
        for row in rows:
            w.writerow({c: row.get(c, "") for c in COLUMNS})


def next_number(rows, year):
    seq = [int(m.group(1)) for r in rows
           if (m := re.fullmatch(rf"{year}-(\d+)", r["number"].strip()))]
    return f"{year}-{(max(seq) + 1 if seq else 1):03d}"


def cmd_next(args):
    print(next_number(read(args.register), args.year or date.today().year))
    return 0


def from_data(data_path):
    try:
        from pyabf.documents import Invoice, load_document
    except ImportError:
        sys.exit('--data needs pyABF: pip install "pyABF[docs]"')
    doc, _ = load_document(data_path)
    if not isinstance(doc, Invoice):
        sys.exit(f"{data_path} is not an invoice")
    return {
        "number": doc.number,
        "issue_date": doc.issued.isoformat(),
        "due_date": doc.due.isoformat(),
        "recipient": doc.recipient.name,
        "unit": doc.recipient.unit or "",
        "total": f"{doc.total:.2f}",
    }


def cmd_add(args):
    rows = read(args.register)
    row = from_data(args.data) if args.data else {}
    for key in ("number", "issue_date", "due_date", "recipient", "unit", "total",
                "file", "notes"):
        value = getattr(args, key)
        if value is not None:
            row[key] = str(value)
    row["status"] = args.status
    if not row.get("number"):
        sys.exit("number is required (or --data)")
    if any(r["number"] == row["number"] for r in rows):
        sys.exit(f"invoice {row['number']} is already in the register")
    year = row["number"].split("-")[0]
    if year.isdigit():
        expected = next_number(rows, int(year))
        if row["number"] != expected:
            print(f"warning: expected {expected} next, got {row['number']} "
                  "(numbers must run without gaps)", file=sys.stderr)
    rows.append(row)
    write(args.register, rows)
    print(f"added {row['number']}")
    return 0


def cmd_paid(args):
    rows = read(args.register)
    for r in rows:
        if r["number"] == args.number:
            r["status"] = "paid"
            r["paid_date"] = args.date or date.today().isoformat()
            write(args.register, rows)
            print(f"{args.number} paid {r['paid_date']}")
            return 0
    sys.exit(f"invoice {args.number} not found")


def cmd_open(args):
    today = date.fromisoformat(args.today) if args.today else date.today()
    rows = [r for r in read(args.register) if r["status"] in ("sent", "draft")]
    if not rows:
        print("No open invoices.")
        return 0
    rows.sort(key=lambda r: r["due_date"] or "9999")
    print("| Number | Recipient | Unit | Total | Due | Status |")
    print("|---|---|---|--:|---|---|")
    total = 0.0
    for r in rows:
        due = date.fromisoformat(r["due_date"]) if r["due_date"] else None
        flag = f"overdue {(today - due).days} d" if due and due < today and \
            r["status"] == "sent" else r["status"]
        amount = float(r["total"] or 0)
        total += amount
        print(f"| {r['number']} | {r['recipient']} | {r['unit']} | {amount:,.2f} "
              f"| {r['due_date']} | {flag} |")
    print(f"\nOpen: {len(rows)} invoices, {total:,.2f} DKK")
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("next")
    p.add_argument("register")
    p.add_argument("--year", type=int)
    p.set_defaults(func=cmd_next)

    p = sub.add_parser("add")
    p.add_argument("register")
    p.add_argument("--data", help="pyabf-doc invoice data file (.toml/.json)")
    for opt in ("number", "issue-date", "due-date", "recipient", "unit", "total",
                "file", "notes"):
        p.add_argument(f"--{opt}")
    p.add_argument("--status", default="sent", choices=sorted(STATUSES))
    p.set_defaults(func=cmd_add)

    p = sub.add_parser("paid")
    p.add_argument("register")
    p.add_argument("number")
    p.add_argument("--date")
    p.set_defaults(func=cmd_paid)

    p = sub.add_parser("open")
    p.add_argument("register")
    p.add_argument("--today")
    p.set_defaults(func=cmd_open)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
