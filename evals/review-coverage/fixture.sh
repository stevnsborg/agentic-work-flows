#!/usr/bin/env bash
set -e
git init -q .
git config user.email eval@example.com
git config user.name eval
cat > orders.py <<'PY'
"""Order helpers for a small web shop. Served by several worker processes."""


def total(lines):
    return sum(l["qty"] * l["price"] for l in lines)
PY
git add . && git commit -qm "Order totals"
cat >> orders.py <<'PY'


def discounted_total(lines):
    """Orders of 100 or more get 10 % off."""
    t = total(lines)
    if t > 100:
        t = t * 0.9
    return t


def make_order(lines, tags=[]):
    if discounted_total(lines) < total(lines):
        tags.append("discount")
    return {"lines": lines, "tags": tags}


def next_invoice_number(path="counter.txt"):
    """Next number in the unbroken invoice series."""
    try:
        with open(path) as f:
            n = int(f.read()) + 1
    except Exception:
        n = 1
    with open(path, "w") as f:
        f.write(str(n))
    return n
PY
git diff > change.diff
