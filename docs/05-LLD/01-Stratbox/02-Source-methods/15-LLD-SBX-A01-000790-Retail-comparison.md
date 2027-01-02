# LLD-SBX-A01-000790 · Retail amounts, periods and populations

**A positive panel change can accompany a decline at every continuing bank.** This proposed [Frank RG comparison](../../../02-What/01-Stratbox/01-Statistical-objects/18-Retail-banking-amounts-and-comparisons.md#1-what-the-amount-measures) qualifies [the supplied amounts](../../../03-How/01-Stratbox/04-Integration-and-calculation/10-Comparing-retail-banking-amounts.md), their actual intervals and the population to which a calculation applies.

[Direct dependencies](16-Retail-comparison-dependencies.md#lld-sbx-a01-000790) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000050#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000050m02) · [R04](#lld-sbx-a01-000790r04). Decides retail perimeter, product inclusion and continuity on the qualified occurrences.
- Contributes [ARC-SBX-A01-000050#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000050m01) · [R02](#lld-sbx-a01-000790r02). Identifies the supplied issue and native interval for the flow.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-000790r01). Establishes comparable units and amounts for both operands.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-000790r03). Evaluates the requested interval operation on its warranted support.
- Contributes [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R04](#lld-sbx-a01-000790r04). Reconciles supported components and shares with their denominator.

## Contents

1. Match balances and preserve rounding limits.
2. Select the flow calculation by evidence.
3. Establish interval coverage and feasible bounds.
4. Reconcile panels, products and revisions.

## 1. Establish comparable amounts

### LLD-SBX-A01-000790#I01

**FIXED.** The supplied report reader qualifies the source-specific population and measurement window. The common numerical owner evaluates the requested formula on the qualified terms. An amount inferred under an additional distribution assumption cannot replace a required observation.

### LLD-SBX-A01-000790#R01

For each [eligible pair](13-LLD-SBX-A01-000780-Retail-positions.md#lld-sbx-a01-000780r03) preserve the actual balance dates, measure, valuation, currency, population, product, geographic role and coverage convention. Reject mixing a count, rate, credit limit and monetary flow. Convert exact decimal coefficients in rubles using 1, 1,000, 1,000,000 or 1,000,000,000 according to the stated unit. Record the multiplier already applied. Retain the native resolution and the common amount independently.

For a matched stock use later less earlier. For nearest reporting at known steps s and t in common units use a conservative allowance of (s + t)/2 for separate readings. For exact positions use zero. Unknown reporting precision leaves the applicable uncertainty unresolved. Distinguish the sign of the published difference from the sign warranted for the underlying change. A positive lower bound establishes a rise and a negative upper bound establishes a fall. Preserve a joint constraint if the evidence supports a tighter range. The change in a portfolio does not identify disbursement.

## 2. Establish what an interval means

### LLD-SBX-A01-000790#R02

Resolve inclusive start and end, measure, population, reset and any cumulative inclusion from the [actual selected evidence](11-LLD-SBX-A01-000770-Retail-interpretation.md#lld-sbx-a01-000770r04). Preserve the source basis even if a different publication uses the same product name. Choose exactly the requested calculation.

| Task | Required support |
| --- | --- |
| Quote a reported period | Matching observation on that interval |
| Obtain a quarter from cumulative closes | Qualified cumulative selection and [complete increment decision](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) |
| Construct a calendar quarter or year from monthly disbursements | The [entire expected month set](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r01), applicable source-specific readings and [full result](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r06) |
| Combine other additive intervals | Eligible independent contributions covering the whole target exactly once |

If the source does not establish a required condition, withhold that method. Do not select among conflicting answers by proximity. A reported 260 million for April through June is 260. A first-half 260 containing 100 for January through March on a common basis gives 160 for Q2. Both can end on 30 June.

### LLD-SBX-A01-000790#R03

For additive full-interval reconstruction order the accepted occurrences by start, then end and identity. Require the first start to equal the target start. After each interval require the next start to be the following calendar day and the last end to equal the target end. Distinguish overlap, gap and a boundary crossing. Preserve duplicates pending an evidenced resolution. Sort once and check neighbors in one pass. Bound source examination and ordering separately. A stopped traversal cannot certify complete support.

**BOUNDED_OPEN.** Where nonnegative daily amounts are established, a disjoint interval crossing a boundary contributes between zero and its full sum to the requested overlap if no allocation is known. Add full internal intervals exactly. Keep uncovered target days separate. Joint restrictions can tighten these bounds. Signed adjustments can remove them. Give an allocation model its own method and assumption.

## 3. Identify who and what can be added

### LLD-SBX-A01-000790#R04

Compare dated bank and group identities, combinations, divisions, continuing positions, entrants, exits and unresolved membership. For a common reconstruction require evidence that the combined earlier and later populations correspond. For territory verify the [perimeter at each date](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02). Keep reported panels, matched panels and any wider market claim separate.

Before adding components require [disjoint complete support](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r03) for the promised total and consistent treatment of cards, mortgages, refinancing and nested institutions. Reconcile with any independently reported total. Limit incomplete coverage to a labelled subtotal. For a share require comparable values on the same interval, demonstrated inclusion and a positive denominator. For 20 million within 80 million the exact share is 25%. Unknown overlap can still permit an expressly requested ratio of separate magnitudes of 0.25. With a zero or negative denominator withhold the share, including zero over zero.

### LLD-SBX-A01-000790#R05

A change of issue for the same period is a revision question. Requalify each new operand and its controls before comparison. If the first quarter changes to 130, the earlier half-year 260 supports a new Q2 value of 130 only with confirmed compatibility on the new basis. Otherwise retain the earlier established 160 at its original revision and hold the new result. Apply [separate quarter assessment](../05-Selective-recomputation/01-LLD-SBX-A01-000030-Quarter-revision-attribution.md#lld-sbx-a01-000030r01) and [trace affected uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02). Preserve the difference between learning a correction and a new economic movement.

### LLD-SBX-A01-000790#V01

From 1.20 million to 950 thousand the nominal change is −250 thousand. With nearest reporting at 0.01 million and one thousand, the interval in thousands is [−255.5, −244.5]. At 1,199 thousand instead the change is −1 with interval [−6.5, 4.5]. The latter cannot establish the underlying direction.

### LLD-SBX-A01-000790#V02

The weeks 27 April through 3 May and 4 through 10 May each supply 70 million. The second lies entirely in May. The first can contribute any amount from zero through 70 under nonnegativity. The first ten days therefore give 70 through 140 million. Ten per day gives 100 by a separate assumption. The rest of May is open.

### LLD-SBX-A01-000790#V03

Two banks report 60 and 40, then 54 and 36. A new bank supplies 25. On identical units the published total goes from 100 to 115. The continuing banks move from 100 to 90. Both comparisons are defensible under their own stated membership. Neither proves growth of the wider market.
