# LLD-SBX-A01-001280 · Fund movement positions and boundary checks

**A closing balance, a movement and a revaluation can occupy the same column.** This proposed [National Wealth Fund reading](../../../02-What/01-Stratbox/02-Publisher-coverage/17-National-Wealth-Fund-movements.md#1-from-opening-to-close) assigns time, inclusion and denomination to [each of twenty roles](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/15-Reading-National-Wealth-Fund-movements.md). It can qualify the two ruble stocks needed for a residual without certifying an entire history.

[Direct dependencies](114-Fund-positions-dependencies.md#lld-sbx-a01-001280) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R01](#lld-sbx-a01-001280r01). Identifies each actual stock, movement, inclusion and valuation in the fund reading.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001280r01). Selects the governing movement publication.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001280r03). Verifies common valuation and time support before boundary subtraction.

## Contents

1. Resolve twenty positions.
2. Determine amount and representation.
3. Establish the month and boundary.
4. Qualify the requested use.

## 1. Resolve the economic roles

### LLD-SBX-A01-001280#I01

**FIXED.** The fiscal interpreter owns the movement reading and its coverage. An independently supplied volume, preferred-share or deposit report retains its own population and measurement clocks. A cross-report match requires its own comparison.

### LLD-SBX-A01-001280#R01

Resolve the [movement attachment](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r02), the actual fund matrix, ordered period band and complete source headings. For each position retain occurrence, sheet, row, column, source code and label in context, note and reference, raw token, precision, scale, unit, status, date and coverage. Apply the [movement roles](../../../02-What/01-Stratbox/02-Publisher-coverage/17-National-Wealth-Fund-movements.md#1-from-opening-to-close) in the first ten positions and the [account and asset roles](../../../02-What/01-Stratbox/02-Publisher-coverage/17-National-Wealth-Fund-movements.md#2-accounts-and-other-assets) in the remaining ten. Review any measured value in headings 3 or 4.

| Roles | Timing and operation |
| --- | --- |
| 1 | Opening fund volume |
| 1.1, 1.1.1, 1.2, 1.3, 3.2 | Month receipts, included investment income, withdrawals, revaluation and income credited to the federal budget |
| 2, 3.1, 3.3 | Closing fund volume in rubles, the whole fund expressed in dollars and estimated closing account income |
| 2.1 | Dated percentage of GDP |
| 4.1 through 4.7 | Closing accounts in USD, EUR, GBP, JPY, CNY, unallocated gold and RUB in order |
| 5, 5.1, 5.2 | Other permitted assets and their ruble and foreign currency parts, all valued in rubles |

Keep signs as reported. Line 1.1.1 belongs inside 1.1. Income credited to the budget and estimated account income each have distinct roles. Revaluation can change the fund without any receipt. The USD account alone cannot supply the whole-fund dollar valuation.

## 2. Establish precise units

### LLD-SBX-A01-001280#R02

Require verified billions of the named currency for monetary terms. Use rubles for the opening, all five month movements and estimated account income. Keep the currency of an asset distinct from the unit used to value it. Require the actual note and multiplier before accepting the ruble valuation at 5.2. A conflicting or unknown scale prevents normalization of the affected value. Retain the source amount and uncertainty independently.

For 2.1 distinguish a stored fraction with percent formatting, a literal percentage and a number already in percentage points. Multiply only the fraction by 100. Preserve exact decimal digits. Unknown representation prevents conversion. Recover no GDP vintage or period by inversion. At 4.6 preserve tonnes separately from currency. A note marker is outside the number. No price or exchange rate is implied by adjacent figures.

## 3. Assign the actual dates

### LLD-SBX-A01-001280#R03

For a confirmed calendar month with closing convention assign opening to its first day, movements to that whole month and closing stocks and ratio to the last day. Verify the stored date, display format, title and governing notes. An explicit stock day remains on its own date. An amount dated on the following first needs independent support for the associated movement interval. Leave the unresolved use open.

Construct adjacent pairs from the expected ordered months before reading values. For each require later opening and preceding closing on a common economic boundary, population, unit, valuation and revision basis. Check the actual [time correspondence](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02). At aligned scales compute later opening less earlier closing as an exact signed decimal. Preserve both operands, signed difference, precision, compatibility and any explanation. Flag an unresolved difference. Do not copy one observation over the other or bridge a missing month by adjacency of surviving columns.

## 4. Establish the eligible extent

### LLD-SBX-A01-001280#R04

**BOUNDED_OPEN.** Check specified roles, an adjacent history or the whole population. Compare the independent roster with every [actual coordinate](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03). Identify omitted controls, duplicate matches, measured new lines, missing and restricted observations. Bound requested months, inspected cells and notes, decimal widths, evidence and elapsed work. An interrupted scan retains its exact reach.

For a ruble stock pair require line 2 and line 5 at the same effective close, basis and perimeter. Check 0 ≤ line 5 ≤ line 2 on the reported amounts. Preserve a reversal as a conflict even when rounding might explain it. Distinguish an observed zero, dash, missing and withheld amount. A verified pair authorizes assessment of a residual only. Revisit the related pair, comparisons and both affected boundary uses after a changed column.

### LLD-SBX-A01-001280#V01

February 2024 gives movements through the 29th. A stored first rendering that month can describe the column. An explicit 1 March stock remains 1 March. A fraction 0.019 with percent formatting and literal 1.9% agree. A gold reading 142.04 remains tonnes. Receipts of 12 including two contribute 12.

### LLD-SBX-A01-001280#V02

For 226 consecutive months the expected matrix has 4,520 positions and 225 boundary comparisons. Keeping just lines 2 and 5 gives 452 positions and zero verified opening comparisons. Starting instead from a complete qualified history, lose only one interior closing volume. Its comparison with the next opening is unavailable. The comparison using that month's own opening can remain supported.
