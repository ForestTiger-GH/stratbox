# LLD-SBX-A01-001320 · Budget increments on a common basis

**June 260 can support three different period amounts.** This proposed [fiscal calculation](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#1-which-answer-is-due) qualifies the [separate monthly and quarterly increments](../../../03-How/01-Stratbox/04-Integration-and-calculation/23-Calculating-budget-increments-and-ratios.md) without confusing them with the reported half-year position.

[Direct dependencies](122-Fiscal-increments-dependencies.md#lld-sbx-a01-001320) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02) · [R02](#lld-sbx-a01-001320r02). Establishes each fiscal interval and the monthly specialization.
- Contributes [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R01](#lld-sbx-a01-001320r01). Supplies the actual dated cumulative observations.
- Contributes [ARC-SBX-A01-000030#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m01) · [R02](#lld-sbx-a01-001320r02). Decides the complete QI-1 disposition for a requested quarter.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001320r02). Checks the common earlier part across eligible cadences.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001320r04). Locates all affected differences when a close is revised.

## Contents

1. Bind the eligible selection.
2. Calculate one interval.
3. Prove a requested chain.
4. Reassess the included earlier part.

## 1. Bind a fiscal flow

### LLD-SBX-A01-001320#I01

**FIXED.** The fiscal calculation owner determines the eligible source selection and required period population. The quarter evaluator owns the full QI-1 disposition for a quarter. The fiscal calculation owner applies the corresponding tests with the monthly calendar for a month. The caller retains independent authority over any subsequent write.

### LLD-SBX-A01-001320#R01

For every requested line freeze [perimeter, definition and actual cumulative basis](111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r01), frequency, source edition and revision rule, cutoff, currency, scale, sign convention, expected periods, mandatory scope and permissions. Keep a multi-line order partitioned by these terms. Reject a stock such as C line 4, a percentage, an already isolated flow or a different budget supplied in place of a cumulative operand. Require one ordered source occurrence per required role. Resolve [actual revision evidence](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r03) before relying on a selected period.

## 2. Establish one interval

### LLD-SBX-A01-001320#R02

For a quarter construct the [immutable QI-1 selection](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01). Use the complete [ordered disposition](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02), [exact scaled arithmetic](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r03), [untruncated error envelope](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r04) and [return and interruption contract](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r05). Mixed cadences need a proved common basis, full required dates and actual inclusion of the selected earlier part. Keep rejection reasons within that contract. A failed control elsewhere cannot set the sign of a fiscal flow.

For a monthly request replace the quarter field by an integer month 1 through 12, the requested interval by day one through its Gregorian last day, and the first-period case by January. A month outside this range is an invalid question shape. Apply the same role order, scale and representation bounds, refusal priority and evidence requirements on this calendar. Require the current cumulative from 1 January through month end. For January use a confirmed reset and no opening position. Otherwise require the cumulative through the final day of the immediately previous month in that year. An annual table cannot replace a missing close.

For both calendars, contrary evidence outranks mere absence after structure and supported scope are established. A known 29 June end fails a June close even if the opening is missing. Require support for the reset and earlier subtotal. On success take current less opening, with exact zero only at the confirmed first reset. Preserve signed adjustments by default. From 20 to 12 the fiscal result is −8. A requested nonnegative definition rejects that result on an otherwise eligible pair.

## 3. Establish every requested increment

### LLD-SBX-A01-001320#R03

**BOUNDED_OPEN.** Ask for one interval, the three month contributions of a particular quarter, or a full chain from January or Q1 through the stated endpoint in each year. Generate the required closes and reset evidence first. Check each adjacent pair individually. In Q1 use the reset and the three closes. For a later quarter's months require the preceding quarter close and all three monthly closes with their own inclusion evidence. An earlier gap outside that particular selection cannot defeat an independently established pair.

Record each required interval, disposition, permitted evidence and coverage. The complete consecutive claim requires every requested increment. If the terms telescope on one verified basis, their exact sum must equal last cumulative less the common opening. An identical sum alone cannot verify the chain or resolve offsetting errors. A difference spanning a gap supports only a separately qualified longer window.

## 4. Revise the included part

### LLD-SBX-A01-001320#R04

Associate each selected close with its own increment, the following increment and every wider comparison that actually depends on it. Recheck inclusion on each new edition. A changed March can change both first and second quarters and the March and April monthly amounts. An equal revision to revenue and expenditure can preserve their signed balance. Recheck each requested series independently. Preserve older eligible citations on their own cutoff.

For n requested consecutive periods in one year at most n + 1 distinct cumulative boundaries are needed before alternatives, including any initial reset. Bound competing readings, precision checks, evidence size and time. A stopped direct evaluation produces no completed result for that call. Preserve independently returned periods under the order's partial terms. Apply [the disclosure decision](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r04) before releasing differences.

### LLD-SBX-A01-001320#V01

From cumulative closes 25, 60, 100, 140, 200 and 260 the first six flows are 25, 35, 40, 40, 60 and 60. Without May the last two monthly differences are unsupported. The reported June amount remains 260 and March to June can still establish Q2 of 160. The difference 120 from April to June cannot identify June alone.

### LLD-SBX-A01-001320#V02

A later June release with 260 including a restated March of 130 gives Q2 of 130 on that basis. Remove the proof that this March is included and neither the old 160 nor the revised 130 qualifies for that request. A later correction cannot displace an earlier cutoff by numerical coincidence.
