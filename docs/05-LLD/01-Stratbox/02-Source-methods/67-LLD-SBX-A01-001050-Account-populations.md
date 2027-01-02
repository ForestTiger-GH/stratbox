# LLD-SBX-A01-001050 · Project balances and account populations

**A change in funded accounts requires funded accounts at both dates.** This proposed [project finance comparison](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#1-survey-and-regional-dates) resolves a [stock, territorial total or change](../../../03-How/01-Stratbox/04-Integration-and-calculation/17-Comparing-escrow-accounts-and-monthly-releases.md) on the actual survey population. It defines two common quantities for the integrated reading.

[Direct dependencies](68-Account-populations-dependencies.md#lld-sbx-a01-001050) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m03) · [R04](#lld-sbx-a01-001050r04). Resolves comparable account populations and the overlap constraint.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001050r01). Establishes native publication eligibility before alignment.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-001050r03). Qualifies the dated common perimeter for each combination.

## Contents

1. Place an eligible observation at a close.
2. Harmonise only the supported quantity.
3. Prove territorial membership.
4. Calculate the change on comparable counts.

## 1. Bind native and assigned dates

### LLD-SBX-A01-001050#I01

**FIXED.** The survey owner returns native observation, applicable unit, chosen interpretation and dated reporting perimeter. An assigned comparison date cannot change the measured day. A conversion of scale alone cannot establish common meaning.

### LLD-SBX-A01-001050#R01

Resolve a [qualified issue](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r01) and its [dated position](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r02). Retain the native survey day D. Under the agreed previous-close convention require an eligible first-day snapshot. Assign it to the calendar predecessor of D once, preserving both dates. Neither 3 February nor 2 March 2020 qualifies. For a quarter or year require the stock at the requested closing day on this basis. An earlier month cannot fill a missing close. Adding stocks cannot supply a flow.

For regional rates accept the applicable district observation only. Retain a supported national weighted rate within the native survey. Require the [actual weighting and scale](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r03). Separate the simple and weighted series across the method change. A mean of district rates cannot establish a national weighted rate.

## 2. Establish two common quantities

### LLD-SBX-A01-001050#R02

Check the exact native definition, subject, territory, reporting day, release, method, unit and conversion already applied. Retain the initial coefficient, precision and multiplier with the result.

| Position | Conditions | Common quantity |
| --- | --- | --- |
| 1 | From 1 November 2020, verified active count | Individual active housing development credit contracts at D |
| 6 | From 1 December 2020, verified funds on open accounts | Housing project escrow balance at D in billions of rubles |

Require a nonnegative integer for the count. Retain 12.25 as evidence of a reported token with a failed count test. For a balance x in millions divide exactly by 1,000. For 12,345.6 million return 12.3456 billion. A confirmed common amount is already converted. Require a separate supported definition for any other field.

### LLD-SBX-A01-001050#R03

For each place establish dated correspondence, actual assignment, constituent set and exclusions. In Arkhangelsk and Tyumen distinguish inclusive and remainder rows. Two supported alternative representations of one planned position can satisfy it only once. If they conflict on the same definition require resolution. To sum observations require [complete disjoint membership](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r03) on one date with compatible definitions and units. Keep the separately reported total and any discrepancy. A qualified local reading may survive an unresolved common mapping. For Universe require [fully harmonised input](../06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r02) with an actual supported assignment.

## 3. Compare the same account population

### LLD-SBX-A01-001050#R04

**BOUNDED_OPEN.** Use a native comparison or an agreed pair of assigned closes. Require both qualified counts on the same definition, unit, territory and perimeter over the requested dates. In February through July 2026 both positions 4 and 5 apply. Where both are established check that the funded count is between zero and the all-open count inclusive. A violation disputes the joint reading. Recheck any affected use. From August only the funded series continues. Preserve the two population labels in any export or chart.

For earlier x and later y use y − x in accounts. With x positive keep 100(y − x)/x percent exactly. For display divide 10,000 times the absolute difference by x for quotient q and remainder r. Increase q if 2r exceeds x or if equal with q odd. Restore the sign, place the decimal point two places from the right and show a zero magnitude without a minus sign. At x zero preserve only the absolute change. A separate estimate requires its own relationship and assumptions. A constant observed funding proportion cannot prove earlier allocations.

Bound the requested pairs, dated territorial members, conversion widths, presentation and inspection time. Retain every position used as a control even where the comparison uses a different value. Hold a comparison on interrupted evidence. A subsequent correction requires reassessment on the selected edition.

### LLD-SBX-A01-001050#V01

The 1 December 2020 stock can represent 30 November. On reopening a table labelled 30 November verify the original survey day and prior assignment before aligning. A second shift would misplace the observation in October.

### LLD-SBX-A01-001050#V02

The July issue has 110 open accounts and 80 funded. August reports 88 funded. The change is +8 or +10.00 percent. Dividing 88 by 110 would suggest −20 percent on different populations. The all-open change remains unknown. Separately, moving from 32 to 33 gives exactly 3.125 percent and displays as 3.12 percent.
