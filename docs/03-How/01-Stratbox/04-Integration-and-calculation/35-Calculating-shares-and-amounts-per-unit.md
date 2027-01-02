# Calculating shares and amounts per unit

**Test the relationship of numerator and denominator.** A fraction of a portfolio requires containment. An amount per resident requires the right reference population even when many residents have no debt.

**Target Stratbox procedure.** For analysts constructing a share, a density or a comparison between two such readings.

## Contents

1. Establish containment and partition.
2. Build the period share.
3. Identify the reference population and dates.
4. Explain the movement.

## 1. Is this part of the whole?

**A1 · Under [YE-01](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#1-is-this-a-share) match coverage, definition, valuation and basis.** For a nonnegative part P within a positive whole T report 100 × P / T percent. Keep a verified zero part. Investigate a negative part, excess over the whole or a conflicting control. At zero whole leave the percentage undefined. Apply the [overdue controls](13-Checking-overdue-shares-and-currency-components.md) for disputed balances.

For [YE-02](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#1-is-this-a-share) check inclusion, disjointness and completeness before using shares as a decomposition. A part of 30 in 120 gives 25%. Another part of 45 can overlap the first by anything from zero to 30 without further constraints. Coverage by either part can be as low as 45 or as high as 75. A [signed quotient](23-Calculating-budget-increments-and-ratios.md) carries its own interpretation.

## 2. Is every month equally important?

**A2 · For [YE-03](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#2-which-observations-belong-in-a-period-share) sum the eligible parts and wholes separately over the same complete window of additive flows.** With wholes 2, 8, 90 and parts 1, 4, 9 the quarter share is 14/100 or 14%. The equally weighted monthly percentages are 50, 50 and 10. Their mean is 110/3 percent.

Under [YE-04](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#2-which-observations-belong-in-a-period-share) remove the first two parts but keep the reported quarter totals and final month. Earlier parts 2 and 3 would fit. The monthly percentages would then be 100, 37.5 and 10, averaging 295/6 percent. Retain the separately supported quarter share. Withhold an asserted monthly profile until the missing split is established.

## 3. Which people and which date?

**A3 · For [YE-05](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#3-what-is-the-reference-population) multiply the amount by the stated k and divide by the positive reference population in compatible units.** A density can exceed 100. Verify [same-date office density](11-Calculating-office-network-change-and-density.md) separately from a declared [cross-date comparison](../03-Interpretation-and-alignment/04-Matching-statistical-operands.md). With June resident debt of 120 billion and two million residents on 1 January, k = 1 gives 60,000 per opening resident. Borrowers alone would require a different denominator.

For [YE-06](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#3-what-is-the-reference-population) revise the January figure to 1.92 million. Check the resident definition and availability of both versions. Population falls 4%. Unchanged debt now gives 62,500 per opening resident, a rise of 4⅙%. The change alone gives no evidence of extra borrowing.

## 4. Which operand changed?

**A4 · Under [YE-07](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#4-which-part-of-the-change-can-be-attributed) also change debt to 126 billion.** The final reading is 65,625. Changing debt first adds 3,000 then the population revision adds 2,625. The reverse order adds 2,500 then 3,125. Where [both paths](42-Attributing-a-change-between-issues.md) are meaningful and equal weighting is requested, assign 3,062.50 to debt and 2,562.50 to population. Identify the selected order or averaging rule.

For [YE-08](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#4-which-part-of-the-change-can-be-attributed) compare eligible shares directly in [percentage points](34-Comparing-rates-spreads-and-index-readings.md) before rounding. At an unchanged whole of 120 the rise of the part from 30 to 36 gives 30% less 25%, or +5 points. Dividing the two changes would attempt 6/0.

**FIXED.** The denominator's role, coverage and native date remain recoverable in the result.

**BOUNDED_OPEN.** Use the supported period, exposure or benchmark. Test an unknown monthly split and an unchanged numerator.
