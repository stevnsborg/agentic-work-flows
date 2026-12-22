#!/usr/bin/env bash
set -e
git init -q .
git config user.email eval@example.com
git config user.name eval
cat > importer.py <<'PY'
import threading

seen = {}


def load(row):
    n = seen.get(row["id"], 0)
    seen[row["id"]] = n + 1


def run(rows):
    ts = [threading.Thread(target=load, args=(r,)) for r in rows]
    [t.start() for t in ts]
    return sum(seen.values())
PY
cat > test_importer.py <<'PY'
import importer


def test_import():
    assert importer.run([{"id": 1}] * 50) == 50
PY
git add . && git commit -qm "Importer"
