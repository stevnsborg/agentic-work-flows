---
name: oa-service
description: Work against the association's live system (the pyABF service API) instead of local files - look up arrears, payments, resident requests, decisions, the maintenance plan and bookings; draft notices and replies to requests in the system; prepare general meeting proposals; export SAF-T or the journal; ask the board assistant. Use when the association's workspace CLAUDE.md names a service URL, or the user mentions "the system", "portalen", "systemet", restancer, henvendelser or opslag in the service.
---

# The association's system (service API)

The association runs on a hosted system (pyABF database API). This skill reads from it and, with
the user's go-ahead, writes to it. It complements the file-based skills (`oa-finance`,
`oa-work-orders`, `oa-correspondence`): the system is the source of truth for owners, charges,
payments, requests, notices and decisions; local files are for drafts and notes.

## Setup (once per workspace)

The workspace `CLAUDE.md` should hold:

```
Service: https://<host>          # the system's address
Association id: <n>              # from the address bar: /associations/<n>/...
```

Log in as the user (their own account and role; two-factor code when asked). The session cookie is
kept in `.oa-service/session` in the workspace, which must be in `.gitignore`. Never ask for or
store the password in a file, and never log in as anyone else.

```bash
python3 <skill-dir>/scripts/oa_api.py login --url https://<host> --email <user's e-mail>
# prompts for the password and, if two-factor login is on, the 6-digit code
python3 <skill-dir>/scripts/oa_api.py whoami
```

`<skill-dir>` is this skill's folder (the base directory shown when the skill loads).

## Reading (no confirmation needed)

```bash
A=<association id>; API="python3 <skill-dir>/scripts/oa_api.py"
$API get /associations/$A/payments/arrears          # who owes what, days overdue, last reminder
$API get /associations/$A/payments/unmatched        # bank lines not matched to an owner
$API get /associations/$A/requests                  # resident requests (?status=new)
$API get /associations/$A/decisions?q=altan         # decision log
$API get /associations/$A/maintenance-plan/projection   # reserve fund year by year
$API get /associations/$A/notices                   # notices sent and drafts
$API get /associations/$A/audit-log                 # who changed what
$API get /associations/$A/exports/saft?fiscal_year_id=<id> --out saft.xml
$API ask $A "Hvilke lejligheder har restance over 30 dage?"   # the board assistant, if the plan has it
```

Output is JSON. Summarise for the user; don't paste raw JSON unless asked. Units are named by
number; the system keeps owners' names out of most answers on purpose. Don't try to look them up
unless the task needs it and the user's role allows it.

## Writing: show first, then ask

Every write goes through two steps:

1. Show exactly what will be sent (method, path, body) and what it will do ("sends an e-mail to
   all 24 owners", "puts the proposal on the agenda").
2. Run it only after the user says yes, with `--yes`. The script refuses writes without it.

Common writes:

```bash
# a draft notice (stays a draft until sent)
$API post /associations/$A/notices --json '{"title": "...", "body": "...", "audience": "owners"}' --yes
# dry run: who gets it by e-mail and who needs a letter
$API post "/associations/$A/notices/<id>/send?dry_run=true" --yes
# answer a resident request (the resident gets an e-mail)
$API patch /associations/$A/requests/<id> --json '{"status": "acknowledged", "board_reply": "..."}' --yes
# reminders due today (dry run first)
$API post "/associations/$A/payments/reminders/run?dry_run=true" --yes
```

Dry runs (`?dry_run=true`) change nothing; use them before every send. Sending a notice, running
reminders and delivering estate-agent information send e-mails to real people: name the number of
recipients when you ask.

## Rules

- The user's role decides what works. A 403 means their role can't; say so, don't retry another
  way. A 402 means the association's plan lacks the module.
- Draft texts with `oa-correspondence` / `oa-documents` first, then put them in the system.
- Log what was done in the workspace's `log/` (what, when, ids), not the content of personal data.
- Money and votes: copy figures from the system's answer; never compute a vote result yourself
  (the system counts by number and allocation under the majority rule set for the item).
