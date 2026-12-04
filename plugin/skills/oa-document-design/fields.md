# Data-file fields per document kind

Data files are TOML (or JSON). Every file has `kind` and usually `style = "../design/style.toml"`. Run `pyabf-doc example <kind>` for a filled-in example. Dates are TOML dates (`2026-12-04`) or ISO strings; free text such as `"Snarest"` is printed as is. Text fields accept Markdown. Unknown keys are an error, which catches typos.

## invoice (Faktura)

| Field | Meaning |
|---|---|
| `number` | Invoice number, sequential without gaps (`invoice_register.py next`) |
| `issue_date` | Invoice date (default today) |
| `due_date` / `payment_days` | Due date, or days after issue (default 14) |
| `vat_rate` | Default VAT rate for all lines: `0.25` (default) or `0` (exempt / not VAT-registered) |
| `reference` | Payment reference (default: the number) |
| `notes` | Text under the totals |
| `title` | Heading (default "Faktura <number>") |
| `[recipient]` | `name`, `address_lines`, `unit`, `email`, `customer_number` |
| `[[items]]` | `description`, `quantity`, `unit_price` (excl. VAT), `uom` ("stk.", "md."), `vat_rate` (overrides the default) |

Bank details and CVR come from the style.

## agenda (Dagsorden / indkaldelse)

| Field | Meaning |
|---|---|
| `meeting_type` | `board`, `general`, `extraordinary` or any text |
| `date`, `start_time`, `end_time`, `place` | When and where |
| `sent_date` | Date shown at the top |
| `intro` | Text above the agenda, e.g. the formal notice |
| `invited` | List of names |
| `[[items]]` | `title`, `description`, `kind` (`decision`/`orientation`/`discussion`), `presenter`, `duration` (minutes, gives start times), `attachments`, `[[items.sub_items]]` (numbered 5.1, 5.2) |
| `attachments` | Attachments for the whole agenda |
| `contact` | Apologies and questions to |
| `signature` | Default from the style |

An item can be a plain string: `items = ["Valg af dirigent", "Eventuelt"]`.

## minutes (Referat)

| Field | Meaning |
|---|---|
| `meeting_type`, `date`, `start_time`, `end_time`, `place` | As on the agenda |
| `present`, `absent`, `also_present` | Lists of names |
| `chair`, `minute_taker`, `quorum` | Dirigent, referent, quorum statement |
| `[[items]]` | `title`, `notes`, `decision`, `votes_for`, `votes_against`, `votes_abstain`, `majority`, `[[items.sub_items]]` |
| `[[actions]]` | `action`, `owner`, `due` (missing owner/due shows `[[?]]`) |
| `next_meeting` | Date or text |
| `signatures` | Names/roles that sign; signature lines are printed |

## sales_notice (Salgsopslag)

| Field | Meaning |
|---|---|
| `unit_number`, `address`, `floor` | Which unit |
| `area`, `rooms` | m², number of rooms |
| `share_value`, `improvements`, `chattels` | Andelsværdi, forbedringer, løsøre |
| `[[deductions]]` | Fradrag from the valuation report: `description`, `amount` (positive), `reference` ("pkt. 3.1"). Total = share value + improvements + chattels − deductions |
| `valuation` | The report the improvements and deductions come from; shown under the price |
| `monthly_charge` | Boligafgift per month |
| `available_from`, `deadline` | Takeover date, last day to register interest |
| `viewings` | List of viewing times (text) |
| `highlights` | Short selling points |
| `description` | The unit in a few sentences |
| `how_to_apply` | Allocation rules (waiting list, bylaws §) |
| `contact` | Who to contact |
| `price_note` | Note under the price; `""` hides the standard note |
| `title`, `date` | Heading (default "Andel til salg"), notice date |

## notice (Meddelelse, opslag, brev)

| Field | Meaning |
|---|---|
| `title` | Heading |
| `date` | Default today |
| `[recipient]` | Set for a letter (`name`, `address_lines`, `unit`); omit for a stairwell notice |
| `[facts]` | Key facts as `"Label" = "value"` pairs, shown in a box under the title |
| `body` | The text (Markdown) |
| `attachments`, `signature` | As above |

## A document type that doesn't exist yet

Write a template `design/templates/<name>.md.j2` that starts with `{% extends "base.md.j2" %}` and fills `{% block body %}`. Render it in Python with `pyabf.documents.render_template(path, data, style)`, then `markdown_to_pdf`. It gets the same letterhead, footer and stylesheet. If the type will be used often, add it to pyABF as a proper kind.
