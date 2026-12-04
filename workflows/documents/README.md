# Workflow: documents in one house design

**Goal:** sales notices, agendas, minutes, invoices and letters drafted from templates with variable contents (unit number, price, items, structure), in one shared design, as Markdown and PDF.

**Trigger:** run manually from the association workspace ("make an invoice to unit 12 for two keys", "write the sales notice for unit 7", "the agenda for Thursday as a PDF"). The `oa-secretary` agent routes these requests to `oa-document-design`.

## How the parts fit

| Layer | Where | Owned by |
|---|---|---|
| Harness: when and how to make a document, facts rules, review, filing | `skills/custom/oa-document-design` (this repo) | the agent |
| Design: letterhead, colours, font, language, bank details | `design/style.toml` in the association workspace (optional `extra.css`, `templates/`) | the user, set once |
| Content: the variables of one document | `data/<date>-<kind>-<slug>.toml` in the workspace | the agent, from sources |
| Data from the association's database (optional): owners, charges, sales, meetings, work orders, defects | pyABF `database/` API, `/generate/<template>/prefill` | the database |
| Templates, layout, CSS, Markdown → HTML → PDF | [pyABF](https://github.com/stevnsborg/pyABF) `pyabf.documents`, CLI `pyabf-doc` | code |

The same base template and stylesheet render every document kind, so a change to `style.toml` changes every document.

## Building blocks

| Kind | Name | Role |
|---|---|---|
| skill | `oa-document-design` | The pipeline below, field reference, design guide, invoice register script |
| skill | `oa-documents` | Wording and bylaw checks for notices, agendas, proposals, letters |
| skill | `oa-minutes` | Content of the minutes (decisions, votes, actions) |
| skill | `oa-finance` | Amounts for invoices and sales prices |
| skill | `humanizer` | Polish of free text (descriptions, letter bodies) |
| agent | `oa-secretary` | Routes requests, keeps the workspace current |
| tool | `pyabf-doc` (`pip install "pyABF[docs] @ git+https://github.com/stevnsborg/pyABF"`) | Renders Markdown and PDF |

## Steps

1. **Design (once):** `pyabf-doc example style -o design/style.toml`, fill in from `CLAUDE.md`, add the logo and colours, render a sample and approve it.
2. **Content:** if the association runs the pyABF database API, `POST /generate/<template>/prefill` fills the data file and lists what is `missing`; invoices to owners are then issued with `POST /owner-invoices/issue` (number and charges in the database). Otherwise gather the facts with the relevant skill. `pyabf-doc example <kind> -o data/<date>-<kind>-<slug>.toml`, then fill it in. Missing facts stay as `[[...]]`.
3. **Render:** `pyabf-doc render data/<file>.toml -o outbox/<date>-<slug> --html` gives Markdown and an HTML preview. Placeholders are listed.
4. **Review:** figures against sources, dates, totals. Look at the layout when it's new or long. The user approves the Markdown.
5. **Export:** `pyabf-doc pdf outbox/<file>.md --style design/style.toml`.
6. **File:** invoices go into `registers/invoices.csv`, decisions and actions from minutes into `context/decisions.md` and `TASKS.md`, plus one log line. Sending needs the user's OK.

## Inputs / outputs

- **Inputs:** `design/style.toml`, workspace context (units, people, decisions, finance), the user's request.
- **Outputs:** `data/<file>.toml` (source of truth for the content), `outbox/<file>.md`, `outbox/<file>.pdf`, register and log entries.

## Document kinds

| Kind | Typical use |
|---|---|
| `invoice` | Keys, room rental, recharged repairs; sequential numbers, 25 % VAT by default (0 for exempt supplies) |
| `agenda` | Board meeting, notice of general meeting (with `intro`), sub-items for proposals |
| `minutes` | Board and general meetings; decisions, votes, actions, signature lines |
| `sales_notice` | Andel or apartment for sale: price breakdown with deductions (fradrag) from the valuation report, facts, viewing, deadline |
| `notice` | Letters (approval of alterations, reminders) and stairwell notices |

New kinds: a template in `design/templates/` that extends `base.md.j2` (see the skill's `fields.md`).
