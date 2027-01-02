# Calculating agribusiness and forestry aggregates

**Decide whether the request is for a four-term sum or a defensible regional split.** The same agribusiness amount can pass the first test and fail the second.

**Target Stratbox procedure.** APK denotes the analytical agribusiness grouping and LPK the forestry grouping here. Identify both as calculations. The Bank of Russia supplies the constituent industries.

## Contents

1. Select the measure and industries.
2. Choose the supported sum.
3. Check overdue debt inside the difference.
4. Account for missing geography and controls.
5. Verify the scope of a retained history.

## 1. Which observations belong together?

**A1 · Fix the native role.** For [IG-01](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#1-one-observation-at-a-time) use [C07 or C08](../02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md) in millions of rubles. C07 reports outstanding and overdue debt on the actual first of the month. C08 gives issuance in the full preceding month. For each measure keep total, ruble group and foreign currency and precious metals group distinct. For longer issuance periods apply the [complete monthly calculation](12-Building-quarterly-and-annual-loan-disbursements.md).

For [IG-02](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#1-one-observation-at-a-time) fix publication, occurrence, revision, classification, geographic row, perimeter, date or interval, measure, valuation and denomination. Retain the exact finite nonnegative reported amounts, precision, positions and states. A negative lending amount is disputed. A missing row, blank, withheld value or failed reading supplies no zero.

| Symbol | Required published scope |
| --- | --- |
| A | Agriculture, hunting and related services |
| B | Corresponding broader group including forestry |
| F | Manufacture of food products, beverages and tobacco |
| M | Manufacture of machinery for agriculture and forestry |
| W | Manufacture of wood products |

Establish from the definitions that B, F, M and W are mutually disjoint for either APK. For LPK require A within B and W disjoint from B. A numerical inequality cannot prove membership.

## 2. What can be calculated?

**A2 · Choose the promise before looking at gaps.** For [IG-03](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#2-three-supported-claims) the limited arithmetic APK is F + M + W + B. It needs these four terms and their definitions. If A is absent or disputed, preserve the limited answer only where those four remain independently qualified.

Under [IG-04](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#2-three-supported-claims) require W, B and A for LPK = W + (B − A), with 0 ≤ A ≤ B. For regional APK require all five terms, the qualified LPK and the sum A + F + M + LPK. The A terms cancel in the value. Their evidence remains necessary for the split. Adding A again to arithmetic APK would double count it.

With B = 100, F = 30, M = 10 and W = 20, suppose those four terms are independently qualified.

| A | Arithmetic APK | LPK | Regional APK |
| --- | --- | --- | --- |
| 70 | 160 | 50 | 160 |
| Absent | 160 | Missing operand | Missing control |
| 101 | 160 | Disputed despite the positive expression 19 | Disputed |

## 3. Is the implied current debt possible?

**A3 · Check nesting before adding wood.** For [IG-05](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#3-a-check-inside-a-difference) match each required overdue amount to [its outstanding principal](13-Checking-overdue-shares-and-currency-components.md), including controls. Require zero through the corresponding principal for each part and resulting grouping. The ordinary four-term overdue calculation can use its four matching principals without A.

For [IG-06](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#3-a-check-inside-a-difference) let a and b be overdue amounts within A and B. For either split require 0 ≤ b − a ≤ B − A. The current debt in the remainder is B − A − b + a. Take B = 10, A = 9, b = 8 and a = 0. Eight overdue against one outstanding implies −7 current. Adding wood with ten outstanding and zero overdue gives eight overdue against eleven. That plausible combined ratio cannot repair the invalid remainder.

Apply the test to the exact reported values. With B, A, b, a reported as 4, 3, 2, 0 to the nearest unit, the reported split fails. Underlying values 4.4, 2.6, 1.6, 0.4 would round that way and permit the split. Keep this as a limit on the inference. Never replace the reports with the hypothetical values. Keep currency discrepancies separate.

## 4. Which answers survive?

**A4 · Reconcile the expected set.** Under [IG-07](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#4-result-coverage-and-reuse) establish the required territories and activities independently of the returned rows. Identify an entirely missing territory, each missing operand, failed control and any independent contradiction. Keep a qualified total and foreign result if only a separate ruble input fails. Their difference cannot supply the missing published observation. Check combined disclosure.

Report the use, formula, unit, source references, selection, operands, roles, controls and exact result or reason it remains open. Distinguish an arithmetic result from a complete regional breakdown.

## 5. What can be reused?

**A5 · Check the actual claim.** Under [IG-08](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#4-result-coverage-and-reuse) verify every required relationship and control for the retained use. A complete regional APK history for an issue needs all requested geographic coverage for three issuance roles or six debt roles including overdue. Show unsupported positions if partial. A claim covering all 26 native industry columns needs the original matrix evidence. Five selected fields leave 21 other columns to establish.

A revised A can leave the arithmetic sum unchanged and defeat both splits. [Reassess dependent uses](../07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md) and retain the prior selection. An aggregate cannot recover the source matrix, allocate an unobserved class or authorize a replacement.

**FIXED.** The permitted use determines which controls survive cancellation and which debt pairs must be checked.

**BOUNDED_OPEN.** Return an independently supported arithmetic sum where allowed or require the full breakdown. Change A alone and then increase wood until the combined ratio hides an invalid remainder.
