# Housing project finance surveys

The July 2026 survey can report both 110 open accounts and 80 accounts with a balance for the same territory. An August count of 88 can represent an increase in the funded population. Comparing it with 110 would suggest a decline in a different population.

**Target definition HP-1.** This proposed Stratbox offer covers dated Bank of Russia surveys of housing project finance in HTML or XLSX. The reference calendar runs from January 2020 through December 2026 inclusive. It identifies eligible meanings on a supplied issue. It gives no assurance of publication or availability by a deadline.

## Contents

1. Recognize the issue and the territory.
2. Identify the ten survey measures and the earlier observations.
3. Read releases and rates.
4. Distinguish withheld debt from missing evidence.

## 1. Issue and territory

**HP-01 · Population.** Identify the survey of housing development lending and related escrow accounts. A [household settlement balance under LF-08 and LF-09](06-Bank-of-Russia-lending-and-funding.md) or [form 101 account 408 under BM-03](../01-Statistical-objects/06-Bank-statement-formulas.md) answers a separate question. Even identical amounts in the same currency give no permission to combine the three.

For [PC-04](01-Publishers-and-source-capabilities.md), support the dated index, a lawfully supplied issue and eligible retained material as distinct sources of evidence. Identify the survey date, actual occurrence, issuer, publication form and version. Keep discovery time and any issue-selection limit separate under [OG-01 through OG-04](02-Publication-calendars-and-observation-gaps.md). Two different files dated 1 August are competing evidence until their relationship and intended use are resolved.

**HP-02 · Qualified reading.** Require one unambiguous survey table for each selected occurrence, agreement of material date evidence and the dated table structure, definitions and units. Preserve the actual heading, notes, merged cells, row and column relationships and the position in the document or workbook under [SQ-01 through SQ-06](04-Qualifying-a-source-table.md). A name like 01102020.html can support identification. A conflicting date in the document blocks that selection. Check row width and merged cells. Even the right width can hide a figure shifted under a valid adjacent heading. If placement remains ambiguous, withhold that reading.

Identify each national total, federal district and ordinary region by its actual role and perimeter at that issue. Preserve the reported order. Keep uncertain identities and candidates under [TP-01 through TP-04](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md). A repeated name in a different role requires disambiguation. A conflicting duplicate within a single position blocks the reading. Retain an extra unknown heading for review. Limit use to demonstrably unaffected fields when an identified, separate ambiguity remains.

## 2. Survey calendar

**HP-03 · Dated positions.** Use survey dates in this table. Both ends are inclusive. End means 1 December 2026, the last issue date in this reference range. A later issue needs a confirmed extension. All means the three row kinds in section 1 before the eligibility check for each cell. Counts are individual units, amounts are millions of roubles and rates are percentages.

| Position | Native meaning | First issue | Last issue | Rows |
| --- | --- | --- | --- | --- |
| 1 | Active loan contracts, count | 2020-11-01 | End | All |
| 2 | Amount of active loan contracts | 2020-11-01 | End | All |
| 3 | Outstanding debt | 2024-11-01 | End | All |
| 4 | All open escrow accounts, count | 2020-12-01 | 2026-07-01 | All |
| 5 | Open accounts with a balance, count | 2026-02-01 | End | All |
| 6 | Funds on open escrow accounts | 2020-12-01 | End | All |
| 7 | Weighted loan rate | 2023-02-01 | End | District and national |
| 8 | Simple average loan rate | 2020-04-01 | 2023-01-01 | District |
| 9 | Released escrow accounts, count | 2020-01-01 | End | All |
| 10 | Amount transferred from released accounts | 2020-01-01 | End | All |

Use first-of-month labels except for **3 February and 2 March 2020**. Keep the two actual dates. They occupy their respective survey months. Neither supplies a month-end observation. Positions 9 and 10 change period basis under section 3. A displayed number outside the indicated dates or roles cannot fill an eligible position elsewhere.

**HP-04 · Earlier meanings.** Before November 2020 keep the historical count and amount of contracts separately from positions 1 and 2. In November distinguish contracts concluded from contracts still active, even where both appear together. Before December 2020 keep the earlier account count and amount separately from positions 4 and 6. They can include released accounts or money already transferred. An October heading resembling a later one cannot remove these distinctions.

## 3. Release intervals and rates

**HP-05 · Two separate headings.** For positions 9 and 10 through July 2026 retain the documented accumulations as of each issue with starting date unspecified. From 1 August 2026 require an explicit current monthly definition on **each** column, denoting the entire preceding calendar month. A monthly release on 1 August covers 1–31 July. Keep parentheses that carry the monthly or funded-account qualification. A prospective note announcing monthly reporting conveys no current monthly interval.

If the count is monthly and the amount carries only its earlier label, retain the count when independently qualified. Record a basis conflict for the amount. An unrecognized qualification, an explicit quarterly figure or a year-to-date amount cannot substitute. Keep the evidence for the original period, including an unknown start. Use [ER-04 and ER-05](../01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md) to judge the requested total.

**HP-06 · Rate evidence.** Preserve the published rate method and territorial role as well as the value. A numeric cell storing 0.04675 as a proportion under a percentage format yields 4.675 percent. A value of 4.675 already stated in percent gives the same rate. Apply the conversion once. A percentage format on a contract amount is a unit conflict. Method changes and identical displayed rates give no evidence of equal weighting.

## 4. Debt and missing evidence

**HP-07 · Limited withholding.** Exclude a debt cell from the numerical requirement for this survey only when all these conditions hold.

- Position 3 applies on that date and the observation is an ordinary region.
- The physical column and row exist. The cell is blank or identified as withheld.
- Position 1 on that same row and occurrence reports a whole count from zero through nine.

Keep the reason for the exclusion. No absence of the entire column, missing row, dash, unreadable marker, missing count, negative count, 9.5 or count of 10 qualifies. A valid reported debt of zero remains a number. A district or national blank gets no such exclusion. This classification conveys no debt estimate or permission to expose protected details.

**HP-08 · Surviving evidence.** Keep zero, missing row or field, blank, dash, withheld, unreadable, wrong period and inapplicable position distinguishable after selection. A reader entitled to inspect a value must be able to trace its native token, unit, status, role, cell and source edition. A decoded token alone cannot settle a dispute about original formatting. Preserve the limits on a restricted extract under [CR-05 through CR-08](../04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md).

A count corrected from 9 to 10 can make an unchanged blank required. Reassess the debt and the [history coverage under HW-04](../05-Product-and-release-obligations/02-Project-finance-history-workbooks.md) on the revised issue. Preserve the earlier assessment for the earlier quotation.
