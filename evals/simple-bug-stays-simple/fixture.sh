#!/usr/bin/env bash
set -e
git init -q .
git config user.email eval@example.com
git config user.name eval
cat > greet.py <<'PY'
def greet(name):
    return "Hello " + name.titel()


print(greet("anna"))
PY
git add . && git commit -qm "Greeting"
