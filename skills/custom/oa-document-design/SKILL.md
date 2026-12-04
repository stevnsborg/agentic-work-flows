---
name: oa-document-design
description: Builds finished, printable documents in the association's house design - invoices (fakturaer), meeting agendas and notices of meeting (dagsordener, indkaldelser), minutes (referater), sales notices for a unit or andel (salgsopslag), and letters or stairwell notices (opslag) - from a template with variable contents (unit number, price, line items, agenda items), as Markdown with PDF export. Uses the pyABF `pyabf-doc` renderer and one shared style file. Use when the user wants a document as a PDF or "ready to print/send", wants an invoice, wants a sales notice for an apartment, or wants to change the look (logo, colours, letterhead) of the association's documents.
---

# Document design

Every formatted document goes through one pipeline so they all look the same:

```
design/style.toml  ──┐
                     ├─► pyabf-doc render ─► outbox/<doc>.md ─► review ─► pyabf-doc pdf ─► outbox/<doc>.pdf
data/<doc>.toml   ───┘     (template per kind)
```

- **Design** (letterhead, colours, font, language, bank details) lives in `design/style.toml` and nowhere else. Never style a single document by hand.
- **Content** (the variables: unit number, price, items, agenda items, decisions) lives in a data file `data/<date>-<kind>-<slug>.toml`, one per document.
- **Structure** (which sections, in which order) is the template for the document's kind, built into pyABF. See [fields.md](fields.md) for the fields of each kind and [design-guide.md](design-guide.md) for the design rules.

Kinds: `invoice`, `agenda`, `minutes`, `sales_notice`, `notice` (letters, stairwell notices, approval letters, anything else with a title and a body).

## 0. Check the tool

```bash
pyabf-doc kinds || pip install "pyABF[docs] @ git+https://github.com/stevnsborg/pyABF"
```

If `pip` can't reach GitHub, ask the user for a local pyABF checkout and run `pip install -e "<path>[docs]"`. PDF export uses WeasyPrint. If it fails on missing system libraries (common on Windows), install Playwright with Chromium (`pip install playwright && playwright install chromium`) or set `PYABF_CHROMIUM` to an installed Chrome. `--backend auto` then falls back to it.

## 1. House style (once per workspace)

If `design/style.toml` doesn't exist:

1. `pyabf-doc example style -o design/style.toml`
2. Fill it from `CLAUDE.md`: name, address, CVR, email, phone, website, bank reg./account, language, signature, administrator line in `footer_text`. Ask for anything missing. Don't guess bank details.
3. Ask once about brand: logo file (put it in `design/`), primary and accent colour. If they have no preference, keep the defaults.
4. Render one sample (`pyabf-doc example notice`) to PDF and show it to the user before using the style for real documents.

Design changes later (new logo, colours, a different footer) are edits to `design/style.toml`, `design/extra.css` (set `extra_css`) or templates in `design/templates/` (set `template_dir`). Change the design in one place, never in one document. See [design-guide.md](design-guide.md).

## 2. Content

0. **If the association runs the pyABF database API** (`CLAUDE.md` gives its URL), let it fill the data file. `POST <api>/generate/<template>/prefill` with the ids (`unit_id`, `meeting_id`, `sale_id`, `work_order_id`, `deficit_id`) returns `data` in the data-file format, `missing` (what the database doesn't hold) and `sources` (row ids). Templates: `owner-invoice`, `payment-reminder`, `sales-notice`, `agenda`, `minutes`, `work-order-letter`, `deficit-notice` (`GET <api>/generate/templates`). Save `data` as `data/<date>-<kind>-<slug>.toml` (or JSON), ask for or look up only the fields in `missing`, then continue at step 3. Rules:
   - Owners' names come only from the API's identity store. Request `personal_data=false` when the document is a draft for review outside the board; names then stay `[[...]]`.
   - **Invoices to owners are issued in the database, not in `registers/invoices.csv`:** `POST <api>/owner-invoices/issue` with `unit_id` and `charge_ids` assigns the number and links the charges, only after the user approves the draft. Re-render an issued invoice with `GET <api>/owner-invoices/{id}/document?format=pdf`. Never issue the same charges twice (the API answers 409).
   - For an agenda, `POST <api>/meetings/{id}/items/suggest` stores the suggested items (budget deviations, arrears, sales, work orders, defects). Show them to the user before rendering; remove what the board doesn't want.
   - Database figures are the source; don't override amounts in `overrides` without the user's say-so and a reason in the log.
1. **Otherwise, get the facts with the right skill first.** Agenda wording and bylaw checks: `oa-documents`. Minutes content: `oa-minutes`. Amounts: `oa-finance`. Unit and owner data: `context/units.md`. This skill only does the layout.
2. **Start the data file from the example:** `pyabf-doc example <kind> -o data/YYYY-MM-DD-<kind>-<slug>.toml`, then replace every value. Set `style = "../design/style.toml"` (the path is relative to the data file).
3. **No invented facts.** A value you don't have stays as `"[[what is missing]]"`. Never fill in a price, date, name, account number or vote count to make the document look complete.
4. **Kind-specific rules:**
   - `invoice`: get the number from `python3 <skill-dir>/scripts/invoice_register.py next registers/invoices.csv`. Numbers must run without gaps. VAT is 25 % by default (`vat_rate = 0.25`). Set `vat_rate = 0` on the invoice, or on a line, for exempt supplies or if `CLAUDE.md` says the association is not VAT-registered, and tell the user which you chose. The `recipient.unit` is the unit number from `context/units.md`.
   - `agenda`: for a general meeting, the mandatory items and the notice period come from the bylaws (`oa-documents` step 2). Put the formal notice text in `intro`.
   - `minutes`: start from the agenda's data file. Copy `meeting_type`, `date`, `place` and the item titles, or in Python use `Minutes.from_agenda`. Decisions must be exact resolutions (see `oa-minutes`). Every action has an owner and a due date, otherwise it renders as `[[?]]`.
   - `sales_notice`: price = share value (andelsværdi) last approved by the general meeting + improvements approved by the board + chattels (løsøre) − deductions (fradrag). Deductions come from the valuer's report (vurderingsrapport): one `[[deductions]]` entry per item with `description`, `amount` and `reference` (the report's item number), and `valuation` names the report ("vurderingsrapport af 10. april 2026 ved ..."). Leave out an item only when the user confirms the seller has remedied it. Take each figure from the valuation report or board decision and cite it to the user. With the database API, register the report there (`POST <api>/valuation-reports` with its items) and let the prefill take the deductions; `POST <api>/valuation-reports/{id}/apply?sale_id=` stores them on the sale. If pyABF holds the cooperative's model, `SalesNotice.from_unit(unit, "<no>", <year>)` fills area, rooms, share value, improvements and monthly charge. Allocation rules (`how_to_apply`) come from the bylaws.
   - `notice`: key facts go in `[facts]` (Hvad / Hvornår / Hvor). The body stays short.
5. **Polish free text only** (`description`, `body`, `notes`, `intro`) with `humanizer`. Don't touch figures, names or decisions.

## 3. Render and review

```bash
pyabf-doc render data/<file>.toml -o outbox/<YYYY-MM-DD>-<slug> --html
```

This writes `outbox/<...>.md` (and an HTML preview). Placeholders are listed on stderr. Then review:

- Every number, date, name and unit matches its source. Totals add up (invoice: lines × price, VAT, total; sales notice: price breakdown, deductions subtracted).
- Dates make sense: the due date is after the invoice date, the notice period is met, the deadline is before the takeover date.
- No `[[...]]` left, or each one is listed for the user.
- Look at the result once (`pdftoppm -r 60 -png <file>.pdf /tmp/preview` or the HTML file) when the design is new or the document is long. Check page breaks, an empty last page, and tables split badly. See the checklist in [design-guide.md](design-guide.md).

Give the user the Markdown for approval. Small wording changes can go straight into the `.md`. Changes to figures go into the data file, then re-render so the data file stays the source.

## 4. PDF and filing

After the user approves:

```bash
pyabf-doc pdf outbox/<file>.md --style design/style.toml
```

(or add `--pdf` to `render` when there was nothing to edit). Then:

- `invoice`: `python3 <skill-dir>/scripts/invoice_register.py add registers/invoices.csv --data data/<file>.toml --file outbox/<file>.pdf`.
- `minutes`: decisions → `context/decisions.md`, actions → `TASKS.md` (as `oa-minutes` says).
- Log one line in `log/<YYYY-MM>.md`.
- Sending, posting or uploading the PDF needs the user's OK for that item (Gmail draft or Drive upload, see `oa-correspondence`).

## Output

End with: the files written (`.md`, `.pdf`), the placeholders still open, and what was filed.
