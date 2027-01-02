# Reading housing project finance surveys

**Identify the column on the actual survey date before using the figure.** A qualification in parentheses can change both the population of accounts and the interval being reported.

**Target Stratbox procedure.** For supplied, discovered or retained Bank of Russia housing project finance surveys in HTML or XLSX from January 2020 through December 2026. The calendar defines eligible meanings, subject to the issue evidence.

## Contents

1. Verify the survey and the row.
2. Select the field by date.
3. Identify the interval and the rate convention.
4. Test the narrow debt exclusion.
5. Preserve evidence after a correction.

## 1. Which survey is this?

**A1 · Qualify the issue.** For [HP-01](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#1-issue-and-territory) distinguish housing development lending and related escrow from [household settlement balances](../02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md) and [account 408](../04-Integration-and-calculation/15-Evaluating-bank-statement-formulas.md). Match issuer, survey day, physical occurrence, publication form and version. Identify the dated index, lawful supply or retained source and the actual discovery limit and time. Resolve competing copies for a day explicitly.

For [HP-02](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#1-issue-and-territory) require a single supported table. Reconcile dates in the name, document and layout. A conflicting date inside a file named 01102020.html defeats that identification. Reconstruct headings, merged spans, notes, units and body coordinates. Check row width and actual cell placement. Shifting a value into the next equally valid column can preserve width.

Resolve [national total, federal district and ordinary region](03-Resolving-territories-and-reporting-rows.md) at each date. Preserve the reported order and perimeter. Distinguish identical names with different roles. Stop for a conflicting duplicate within a position. Retain an unexplained heading or uncertain identity for review. Limit independent use to demonstrably unaffected fields.

## 2. Which position applies?

**A2 · Match the native date and role.** For [HP-03](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#2-survey-calendar) use first days except **3 February and 2 March 2020**. Keep those actual dates in their respective survey months. Use the inclusive ranges below through the final reference issue of 1 December 2026. Later issues require renewed qualification. Counts are individual units, amounts millions of rubles and rates percentages.

| Position | Measure | First survey | Last survey | Rows |
| --- | --- | --- | --- | --- |
| 1 | Active loan contracts | November 2020 | December 2026 | All three kinds |
| 2 | Amount of active loan contracts | November 2020 | December 2026 | All three kinds |
| 3 | Outstanding debt | November 2024 | December 2026 | All three kinds |
| 4 | All open escrow accounts | December 2020 | July 2026 | All three kinds |
| 5 | Open accounts with a balance | February 2026 | December 2026 | All three kinds |
| 6 | Funds on open accounts | December 2020 | December 2026 | All three kinds |
| 7 | Weighted loan rate | February 2023 | December 2026 | District and national |
| 8 | Simple average loan rate | April 2020 | January 2023 | District |
| 9 | Released accounts | January 2020 | December 2026 | All three kinds |
| 10 | Amount transferred from released accounts | January 2020 | December 2026 | All three kinds |

Under [HP-04](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#2-survey-calendar) keep the earlier contract count and amount distinct from active contracts. In November 2020 both concluded and active contracts can appear. Before December 2020 keep the earlier account count and amount apart too. They can include released accounts or already transferred funds.

## 3. What do the headings establish?

**A3 · Read positions 9 and 10 independently.** Under [HP-05](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#3-release-intervals-and-rates) retain accumulations with unspecified starts through July 2026. From 1 August 2026 require an explicit current monthly definition on each field to identify the entire preceding calendar month. August's monthly report covers 1–31 July. Keep parentheses that specify the interval or funded population. A future announcement, quarterly figure or year-to-date heading cannot discharge that obligation. A valid monthly count can survive an amount with a conflicting period.

For [HP-06](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#3-release-intervals-and-rates) preserve the actual method and geographic role. A numeric proportion 0.04675 under percentage formatting and a literal 4.675 in percent units both give 4.675 percent. Apply the conversion once. A percentage format on a contract amount conflicts with its unit. Equal displays cannot erase the change in weighting.

## 4. Can a blank debt position be excluded?

**A4 · Require all conditions.** For [HP-07](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#4-debt-and-missing-evidence) check the following on the same occurrence.

1. Position 3 applies and the row is an ordinary region.
2. Both physical row and column exist. The cell is blank or identified as withheld.
3. Position 1 on that row reports a nonnegative whole count below ten.

Record the exclusion and its reason within disclosure rights. A dash, unknown marker, missing count, negative count, 9.5, 10 or a district or national blank cannot pass this test. A verified debt of zero is a number. The exclusion supplies no estimate.

## 5. What follows a correction?

**A5 · Preserve native evidence.** Under [HP-08](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#4-debt-and-missing-evidence) retain the original edition, row role, token, unit, cell and value status. Distinguish missing row or field, blank, dash, withheld, unreadable, wrong period, inapplicable and zero. A decoded token may lose the original formatting needed for review. Limit detached use accordingly.

Correcting a contract count from nine to ten can turn the same blank into a required gap. Reassess the [history coverage](../06-Edition-and-delivery/13-Checking-a-project-finance-history.md) and affected [comparisons](../04-Integration-and-calculation/17-Comparing-escrow-accounts-and-monthly-releases.md). Preserve the prior reading on its own issue.

**FIXED.** Date, role, applicable heading and physical evidence jointly determine a position.

**BOUNDED_OPEN.** Use qualified HTML or workbook evidence. Change just the placement under a merged heading, the method qualifier or the contract count.
