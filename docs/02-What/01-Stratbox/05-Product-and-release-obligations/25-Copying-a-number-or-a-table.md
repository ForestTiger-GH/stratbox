# Copying a number or a table

The August growth rate is about 17.39 percent. Pasting 17.39 into a cell that displays its input times 100 with a percent sign can produce 1,739 percent. **Choose the quantity and the scale expected at the destination before copying.**

**Target definition TR-1.** Proposed numeric and tabular transfers from an analytical result. The application must make the chosen representation, actual precision, scope and losses clear to the sender.

## Contents

1. Which number am I taking?
2. Which rows will travel?
3. What can change at the destination?
4. Which transfer succeeded?

## 1. Which number am I taking?

**TR-01 · Quantity.** Distinguish the level, difference, rate, change in a rate, displayed text and [summary](26-Detached-figures-and-analytical-summaries.md). For monthly amounts rising from 23 to 27 million the difference is +4 million. Growth is 4/23 of the earlier amount. Neither the later level nor four percentage points expresses that growth.

**TR-02 · Scale.** A numeric cell can require a number in percent units or a fraction rendered as a percentage. Offer the intended scale explicitly. Keep the numeric payload free of text suffixes and disclose conversions and available precision. These decimal examples are rounded for transfer.

| Intended use | Decimal point | Decimal comma |
| --- | ---: | ---: |
| Amount in millions | 4 | 4 |
| Growth in percent units | 17.3913043478261 | 17,3913043478261 |
| Growth as a fraction | 0.173913043478261 | 0,173913043478261 |

## 2. Which rows will travel?

**TR-03 · Population.** Offer the complete eligible table as the ordinary data choice and a deliberate selection separately. Identify the actual included periods, series, columns, limitations and row count before release. If only a subset is authorised, identify that scope. A viewport, reduced drawing or first page cannot silently define the complete table.

**TR-04 · Selection.** For the [ten-month result](../01-Statistical-objects/62-Observed-fitted-and-conditional-traces.md) a selection of two evaluated months can carry these rows. The last number is actual less conditional, in the same units. It is a forecast error under that convention. A selection of fitted months would have a different role.

| Month | Actual, million | Conditional, million | Error, million | State |
| --- | ---: | ---: | ---: | --- |
| 2026-09 | 26 | 29 | −3 | Scored |
| 2026-10 | 25 | 31 | −6 | Scored |

## 3. What can change at the destination?

**TR-05 · Empty positions.** Keep zero, missing, withheld, outside role, pending and invalid distinct within disclosure rights. A numeric field can be empty with a companion state or applicable explanation. An unavailable prediction leaves the corresponding error unevaluated. Reject an unbounded or undefined numeric result for a finite field.

**TR-06 · Interpretation.** Identify the period convention, field and decimal separators, signs, units, text, treatment of formulas and precision. Preserve `2026-09` as a month. Check that the receiving route distinguishes 0, −2.5, 27.25 and an empty cell. If an interpretation could activate unintended content or change meaning, withhold that mode or obtain a supported safe reading.

## 4. Which transfer succeeded?

**TR-07 · Reuse.** For a promised round trip compare actual period keys, column roles, states, numeric values and precision against the selected edition after reopening. Distinguish a preserved value from a rounded display. A numeric-only copy can require the sender to carry context separately. A [formatted label](26-Detached-figures-and-analytical-summaries.md) cannot fulfil a numeric order.

**TR-08 · Exposure.** Confirm the real destination and current scope of permitted release, including hidden contents and links. Report the stage reached under [TQ-05 through TQ-08](../../06-Plugins/02-Compatibility-and-permissions/08-Checking-a-presentation-at-its-destination.md). Copying two rows cannot silently include the full workbook. Receipt of those rows gives no evidence that the recipient performed the intended calculation.
