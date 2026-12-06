# Danish rules for an andelsboligforening's books

A working summary with sources, for explaining things to the board. It is not legal advice. For
the current text, check retsinformation.dk and skat.dk, and leave tax and audit questions to the
auditor. `pyabf-books rules` prints the same rules as the tool knows them.

## Accounts and key figures

- **Andelsboligloven (ABL) § 5**: the share value (andelsværdi) is set from the association's
  equity at the latest annual accounts. The property can be valued at acquisition cost, by a
  valuer (valuarvurdering, at most 18 months old at the general meeting) or at the public
  valuation. Which public valuation may be used has changed with the new property valuations;
  check with the administrator or auditor. The general meeting adopts the value. It may set it
  lower, by keeping reserves, but never higher than § 5 allows.
- **Key figures (nøgleoplysninger)**: BEK 300/2019, amended by BEK 1333/2021. The notes to the annual
  accounts must include a schema of key figures: areas, lettings, the property, financing,
  valuation principle and value, reserves, boligafgift per m², results, share value, maintenance,
  equity (friværdi) and repayments. The rules say how to compute each one, mostly per andels-m².
  The general meeting gets bilag 4 (F1–F3, H1, K1–K3, L1, P) with the accounts, and a buyer gets
  the figures before buying.
- The annual accounts are audited by a state-authorised or registered auditor, or by an
  elected auditor if the bylaws allow it. The board signs.

## Bookkeeping act

- **Bogføringsloven** (LOV 700/2022) applies to the association. Every transaction must be
  registered promptly with a voucher. Registrations and vouchers are kept for **5 years** from
  the end of the fiscal year they concern. The association needs a written **description of its
  bookkeeping procedure** (who registers, which systems, how vouchers are kept, how the bank is
  reconciled).
- **Digital bookkeeping**: from the first fiscal year starting on or after **1 January 2026**,
  the books must be kept in a registered digital bookkeeping system, or in the association's own
  system meeting the requirements (BEK 297/2025). This does not apply if net turnover was under
  **300,000 DKK in each of the last two years**. Most associations meet this through the
  administrator's system. A spreadsheet or a pyABF books folder is a working tool and must be
  reconciled with the registered system.

## Tax

- An andelsboligforening is normally **not taxable** on boligafgift from members.
- **Letting to non-members** (flats let out, shops, antenna or roof rent) is business income under
  **selskabsskatteloven § 1, stk. 1, nr. 6**. The association must file a corporate tax return and
  pays **22 %** (SEL § 17) on the taxable income from the lettings. Costs are split between the
  lettings and the members' part, in practice **by area** (see SKM2008.790.ØLR). Costs that only
  concern the lettings are deducted in full. A loss can be carried forward (SEL § 12).
- **Exit**: when the lettings end, for example when the last let flat becomes an andel, the
  association is taxed as if it sold the let part (**SEL § 5, stk. 6**). Bring in the auditor
  before the decision.
- **VAT**: letting of property is VAT-exempt (**momsloven § 13, stk. 1, nr. 8**). The association can
  register **voluntarily** for commercial lettings (**§ 51**) and then deduct VAT on costs for those
  premises. Once registered, it stays registered for years and owes VAT on the rent, so the
  auditor should look at it first.
- **Property taxes**: grundskyld (land tax) to the municipality under the 2024 rules, and
  dækningsafgift on commercial premises where the municipality levies it. These are operating costs.
  `pyabf.tax` projects grundskyld.

## What is not covered here

Owners' associations (ejerforeninger) under ejerlejlighedsloven have no share value and no key
figures, but the bookkeeping act and the VAT rules above apply in the same way. Use the same tool
without `--share-area` and ignore the key-figure part of the annual report.
