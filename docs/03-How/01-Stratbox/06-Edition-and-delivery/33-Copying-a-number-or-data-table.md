# Copying a number or data table

**Choose the receiving scale before copying a rate.** A cell that multiplies by 100 for display would show 1,739% on receiving the number 17.39. It needs a fraction to display 17.39%.

**Target Stratbox procedure.** For transferring a numeric value or a declared table selection with known precision and scope.

## Contents

1. Choose quantity and scale.
2. Select the actual rows.
3. Check how the destination reads the fields.
4. Verify the promised transfer.

## 1. Which number belongs in the cell?

**A1 · Under [TR-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#1-which-number-am-i-taking) distinguish a level, difference, rate, change in a rate, displayed text and [written summary](34-Preparing-a-detached-figure-or-summary.md).** For monthly disbursements of 23 then 27 million the increase is four million and growth is 4/23 of the earlier amount. Neither 27 nor four percentage points expresses that growth.

Under [TR-02](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#1-which-number-am-i-taking) choose the decimal convention and expected scale. The numeric field carries no suffix. Here the two rates are rounded for transfer.

| Intended field | Decimal point | Decimal comma |
| --- | ---: | ---: |
| Increase in millions | 4 | 4 |
| Growth in percent units | 17.3913043478261 | 17,3913043478261 |
| Growth fraction | 0.173913043478261 | 0,173913043478261 |

Keep the convention and precision available alongside the payload. Prefer the original operands where an exact future calculation requires them.

## 2. What is included?

**A2 · For [TR-03](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#2-which-rows-will-travel) start from the complete eligible table and distinguish an explicit selection.** Show the permitted scope, periods, roles, columns, limitations and row count. The visible page and a reduced drawing cannot define the full selection.

For [TR-04](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#2-which-rows-will-travel) from the [ten-month comparison](32-Separating-observations-fits-and-predictions.md) choose only the two evaluated months. All numeric amounts are in millions and the error is actual less conditional.

| Month | Actual | Conditional | Error | State |
| --- | ---: | ---: | ---: | --- |
| 2026-09 | 26 | 29 | −3 | Scored |
| 2026-10 | 25 | 31 | −6 | Scored |

A fitted month has another role. Verify that only the two intended rows and permitted context will travel.

## 3. How will the fields be interpreted?

**A3 · For [TR-05](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#3-what-can-change-at-the-destination) keep zero, missing, withheld, outside role, pending and invalid distinct within authorised scope.** Pair an empty numeric field with its reason where required. With no prediction the error remains unevaluated. Reject a nonfinite or undefined entry for a finite field.

For [TR-06](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#3-what-can-change-at-the-destination) specify separators, units, signs, period convention, precision and treatment of text and formulas. Read back 2026-09 as a month. Check 0, −2.5, 27.25 and an empty field separately. In a decimal-comma setting verify the field boundaries. If input might be activated as an unintended instruction or change meaning, withhold that mode until a supported safe reading exists.

## 4. Did the receiver get a reusable table?

**A4 · For [TR-07](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#4-which-transfer-succeeded) on a promised round trip reopen the actual transferred form.** Compare period keys, column roles, states, numeric amounts and precision with the original selection. A rounded label can look identical after a value change. Carry required context separately for a numeric-only copy.

Under [TR-08](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#4-which-transfer-succeeded) confirm current recipient, destination, hidden content and links before release. Verify [the stage actually reached](../../06-Plugins/02-Binding-and-use/12-Checking-the-destination-and-the-action.md). A two-row order cannot include a hidden workbook. Successful receipt does not establish that the intended calculation was performed.

**FIXED.** The quantity, scope, state and scale must survive the requested route.

**BOUNDED_OPEN.** Use a single value or explicit table under a supported number convention. Challenge automatic date conversion, a percent field, signed values and a blank.
