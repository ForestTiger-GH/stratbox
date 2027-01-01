# Industry loan aggregates

An agribusiness total of 160 can be supported by four amounts. Explaining how much of it belongs to forestry requires another observation. The fifth amount cancels in the total and still determines whether the regional breakdown is defensible.

**Target definition IG-1.** APK and LPK below are proposed Stratbox analytical groupings of Bank of Russia corporate loan data. The publisher supplies the constituent industries. Keep the two calculations distinct from the source total, a full issue view and any reconstruction of unpublished classifications.

## Contents

1. Identify the source observations and the five components.
2. Choose the supported calculation.
3. Test overdue amounts inside the forestry remainder.
4. Decide what can be reused or presented after a change.

## 1. One observation at a time

**IG-01 · Scope.** The analyst can request a grouping for an eligible [C07 or C08 role under LF-04](../02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md). C07 supplies outstanding and overdue debt at the actual first day of the month. C08 supplies issuance over the full preceding month. Each measure has a published total, a ruble group and a foreign currency and precious metals group. These are six debt and three issuance roles. Keep each role distinct. The numerical basis here is millions of rubles. For a quarterly or annual flow apply the [complete monthly rule under LD-01 through LD-05](03-Loan-disbursements-across-periods.md).

**IG-02 · Comparable constituents.** For one result require the same publication, occurrence, revision, classification, geographic row, perimeter, date or interval, measure, valuation and denomination. Keep exact finite nonnegative reported amounts at their supported scale. Retain the identity and status of each required source position. A negative reported lending amount is a dispute. A missing row, blank, withheld value or unreadable cell cannot supply zero.

| Symbol | Required published scope |
| --- | --- |
| A | Agriculture, hunting and related services |
| B | The corresponding broader group including forestry |
| F | Manufacture of food products, beverages and tobacco |
| M | Manufacture of machinery for agriculture and forestry |
| W | Manufacture of wood products |

For LPK establish from the applicable definitions that A is within B and that W is disjoint from B. For either APK sum establish that B, F, M and W are mutually disjoint. The implied forestry component is the part of B outside A. A name match or numerical inequality alone cannot establish that membership. The four-term sum requires the definition of B but can be used without establishing the split inside B.

## 2. Three supported claims

**IG-03 · Arithmetic APK.** The analyst can request the limited agribusiness sum F + M + W + B using exactly those four qualified terms. Identify that use in the answer. It can remain available when A is absent or disputed if the four terms and their mutual coverage still stand independently. It gives no forestry split or eligibility as the regional breakdown.

**IG-04 · LPK and regional APK.** For the forestry grouping LPK require W, B and A. Its value is W + (B − A). For regional APK require all five components and a defensible LPK. The regional result is A + F + M + LPK. A contributes zero net weight to this sum. Require it to be observed and qualified, with 0 ≤ A ≤ B. Adding A once more to the four-term formula overstates the total when A is positive.

| With B = 100, F = 30, M = 10 and W = 20 | Arithmetic APK | LPK | Regional APK |
| --- | --- | --- | --- |
| A = 70 | 160 | 50 | 160 |
| A absent | 160 if independently supported | Missing operand | Missing control |
| A = 101 | 160 if independently supported | Disputed despite the positive expression 19 | Disputed |

## 3. A check inside a difference

**IG-05 · Paired balances.** For an overdue grouping require the matching outstanding amount for each required component, including any control. Use [the pairing conditions of OC-02](04-Overdue-shares-and-currency-checks.md). Each overdue part must lie between zero and its own outstanding amount. Check the same bounds on the resulting grouping. The ordinary four-term overdue sum can be judged against the corresponding four-term principal without A. Regional and forestry claims require the additional test below.

**IG-06 · Implied remainder.** Write a and b for the overdue amounts within A and B. To support an overdue split require both the outstanding and overdue nesting and

**0 ≤ b − a ≤ B − A.**

The current amount outside A is B − A − b + a. Negative current debt defeats the breakdown even if adding wood makes LPK look plausible. For B = 10, A = 9, b = 8 and a = 0, the remainder has 8 overdue against 1 outstanding. Adding wood with 10 outstanding and zero overdue gives LPK of 11 with 8 overdue. Both overall numbers are positive and their ratio is in range. The implied current balance of −7 still blocks the claim.

Use exact arithmetic on the reported amounts and keep their precision. A failure on rounded observations disputes the reported split. It does not by itself prove a defect in the unrounded portfolio. If 4, 3, 2 and 0 for B, A, b and a are rounded to the nearest unit, the reported remainder fails. Values of 4.4, 2.6, 1.6 and 0.4 would round that way and allow the split. These hypothetical values cannot replace the reports. Retain any [currency discrepancy and warning under OC-05 through OC-08](04-Overdue-shares-and-currency-checks.md) as a separate finding.

## 4. Result, coverage and reuse

**IG-07 · Scope of failure.** Give the formula and use, operands and their roles, applicable controls, unit, source references, selection and exact result or reason it cannot be given. Preserve the supported gap reason and any independent contradiction. Identify all expected territories and activity positions for the request before claiming coverage. A whole missing territory must be visible even when every surviving group is complete. A missing ruble operand does not erase a qualified total or foreign result. Subtracting those two cannot repair the missing published observation. Respect any restriction on disclosure by combination.

**IG-08 · What survives.** A retained calculation can support the very same answer when its evidence still supports every required input, relationship and control. To claim complete regional APK history for a selected issue require each applicable role in the requested family, three for issuance or six for debt including overdue, with the full required geography. A history with absent or unqualified positions must say where and cannot claim complete coverage. A view claiming all published industry columns additionally requires the corresponding native matrix for that edition. A five-field reading cannot supply its other 21 columns. Mark calculated columns as such.

A change to A can leave the arithmetic APK unchanged and invalidate both regional and forestry claims. Follow [IS-07 and IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) for reassessment and separate replacement authority. A request to calculate grants no publication rights. A retained aggregate alone cannot restore the complete source, prove an allocation to an unobserved class or settle a claim about a different geography.
