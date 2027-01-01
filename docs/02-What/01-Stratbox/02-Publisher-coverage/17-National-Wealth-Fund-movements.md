# National Wealth Fund movements

One column in the National Wealth Fund (NWF) matrix can give a starting balance, receipts over a month, gold in tonnes at the close and the fund's size relative to GDP. Summing that column would mix dates, units and overlapping amounts.

**Target definition NF-1.** This proposed Stratbox definition covers the [Minfin movement workbook](15-Ministry-of-Finance-publications.md). It establishes the reference meaning to check against each edition. The three [fund documents](18-Fund-volume-shares-and-deposits.md) have separate populations.

## Contents

1. Read the opening, the flows and the closing figures.
2. Identify accounts, other assets and actual units.
3. Establish what the column date means.
4. Distinguish complete coverage from a usable pair.

## 1. From opening to close

**NF-01 · Role and basis.** The following lines belong to the same fund. Each monetary unit here and in section 2 denotes billions of the named currency when that scale is confirmed. Movements cover the individual reporting month. Keep the actual signs. An amount of income in a closing position can have a different basis from income credited during the month.

| Line | Quantity | Time basis | Unit |
| --- | --- | --- | --- |
| 1 | Fund volume at opening | Opening stock | RUB |
| 1.1 | Receipts | Month flow | RUB |
| 1.1.1 | Investment income included in receipts | Month flow | RUB |
| 1.2 | Withdrawals | Month flow | RUB |
| 1.3 | Revaluation difference on foreign currency assets and gold | Month change | RUB |
| 2 | Fund volume at close | Stock | RUB |
| 2.1 | Fund volume relative to GDP | Dated ratio | Percent |
| 3.1 | Fund volume at close expressed in dollars | Stock | USD |
| 3.2 | Investment income credited to the federal budget | Month flow | RUB |
| 3.3 | Estimated income on accounts with the Bank of Russia at close | Stock | RUB |

**NF-02 · Inclusion.** Line 1.1.1 is part of 1.1. A receipt of 12 including income of 2 contributes 12. Neither 3.2 nor 3.3 automatically supplies 1.1.1. Keep the source's estimate on 3.3 identifiable. Revaluation can change the fund without any cash receipt.

## 2. Accounts and other assets

**NF-03 · Denomination.** Keep the account unit and the reported valuation of a placement distinct. Lines 3 and 4 are group headings. A measured amount there would require a new interpretation. The following ten lines are closing positions.

| Line | Quantity | Unit |
| --- | --- | --- |
| 4.1 | Dollar accounts | USD |
| 4.2 | Euro accounts | EUR |
| 4.3 | Sterling accounts | GBP |
| 4.4 | Yen accounts | JPY |
| 4.5 | Yuan accounts | CNY |
| 4.6 | Unallocated gold | Tonnes |
| 4.7 | Rouble accounts | RUB |
| 5 | Amount placed in other permitted assets | RUB |
| 5.1 | Rouble part of other assets | RUB |
| 5.2 | Foreign currency part of other assets at the reported rouble valuation | RUB |

Line 3.1 values the whole fund. Line 4.1 covers one account category. A line mentioning foreign currency can be valued in RUB as on 5.2. Require the edition's unit and valuation evidence before using that interpretation. If the note changes the scale or leaves the currency open, withhold the affected normalized amount. No currency conversion, gold price or aggregate of these positions is implied.

**NF-04 · Percent and mass.** Preserve both reported form and interpreted quantity. A numeric fraction 0.019 with percentage formatting and a literal 1.9% each mean 1.9 percent. A number already in percentage points needs no further multiplication. With unknown encoding keep the ambiguity. Never infer the GDP vintage, period or valuation from the displayed ratio alone. A gold entry of 142.04 means 142.04 tonnes under this profile. A superscript note is separate evidence that can constrain the reading.

## 3. Which day is it?

**NF-05 · Actual date.** A verified calendar-month column gives an opening on its first day, movements over the stated month and stocks and ratio at its last day under the month-end convention. For February 2024 these are 1 February, 1 through 29 February and 29 February respectively. A spreadsheet may store 1 February merely to display the month name. Require the display and source convention before choosing the day.

An explicit 1 March for a position remains 1 March. A date mistaken for a month label can move the observation to 31 March. Preserve any day and note through interpretation and [transfer](../04-Data-identity-and-reuse/09-Fiscal-tables-and-evidence.md). A stock date alone does not date a movement interval. Require the applicable month and opening relationship separately. An unresolved date or incompatible time convention prevents that use, even if the remaining rows are clear.

**NF-06 · Boundary check.** For a requested sequence identify every expected adjacent pair and compare each later opening with the previous close only when both represent the same boundary, population, unit, valuation and revision basis. Report the signed opening less closing difference, its precision and any gap. A calendar with 226 consecutive months offers 225 internal boundaries. One missing interior close can prevent one of those checks without affecting the count of months. An unresolved difference limits claims of continuity. Never repair either amount by copying the other.

## 4. A usable subset

**NF-07 · Scope and status.** A full matrix accounts for all twenty roles at each requested month, with each applicable value state and any changed or unknown line under [SQ-03 through SQ-08](04-Qualifying-a-source-table.md). A smaller selection identifies the roles and checks it drops. A verified 2 and 5 may support the [fund residual](../01-Statistical-objects/15-Fund-residual-and-position-changes.md). Line 1 and the preceding closing evidence are also needed for the opening check. A complete stock pair establishes neither continuity nor monthly activity.

**NF-08 · Admissible balances.** For comparable reported 2 and 5 require nonnegative values and 5 no greater than 2. A negative amount or reversal conflicts with this profile. Expose the source discrepancy where permitted and withhold the qualified pair. A withheld or absent figure leaves a missing operand. A zero is an observed amount. Neither a dash nor the position of a heading can stand for zero.
