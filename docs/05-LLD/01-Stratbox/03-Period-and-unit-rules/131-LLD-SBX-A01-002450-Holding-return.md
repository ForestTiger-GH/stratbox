# LLD-SBX-A01-002450 · Returns on the same holding

**A lower price per unit can accompany a gain on the same holding.** This proposed [return decision](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#3-which-transformations-preserve-the-question) establishes [two comparable changes](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/29-Pairing-dates-and-return-intervals.md) under a stated investment convention.

[Direct dependencies](132-Holding-return-dependencies.md#lld-sbx-a01-002450) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R04](#lld-sbx-a01-002450r04). Establishes whether each actual return can participate in the pair.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-002450r01). Supplies adjustment information eligible at the requested decision time.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002450r01). Resolves economic correspondence across the two return bases.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-002450r02). Determines the simple change on economically equivalent values.

## Contents

1. Resolve the economic holding.
2. Value one interval.
3. Compose the requested transformation.
4. Test a split and an offsetting loss.

## 1. Resolve the economic holding

### LLD-SBX-A01-002450#I01

**FIXED.** The pair owner requires one identified return basis per side and checks their correspondence. The comparison owner supplies the supported change on the economic values. Displayed percentages never serve as unqualified gross factors.

### LLD-SBX-A01-002450#R01

For each [eligible interval](129-LLD-SBX-A01-002440-Paired-closes.md#lld-sbx-a01-002440r03) take initial quantity, price convention, split or conversion terms, cash and asset distributions, rights, denomination, charges, tax basis, final valuation, treatment of external flows and evidence available at the origin. Distinguish raw price, price on a constant holding and total return with the specified reinvestment or cash rule. Bind every adjustment to its edition and effective event. A series already adjusted for an event cannot receive the same adjustment twice.

Order events by their governing instants and terms. At an unresolved event order with different economic consequences hold the affected result. Establish whether the price includes or excludes each entitlement at the bounds. Retain the source valuation or supported [currency basis](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r03) at the time applicable to each leg.

## 2. Value one interval

### LLD-SBX-A01-002450#R02

For a positive initial value V with no intervening external flows, initialize holdings and cash at that value. At a split multiply the affected units by the conversion ratio. Credit eligible distributions once, using eligible units at entitlement. For a required reinvestment buy the permitted units at the specified time and eligible price, retaining residual cash and costs. Apply asset conversions on the actual terms. At the end sum eligible holdings at the selected valuations and retained cash on a common basis.

Let the resulting value be W. In this nonnegative wealth profile the gross factor is W/V, simple fractional return is W/V − 1 and percent return is 100 times the fraction. Zero W permits a full loss but no log return or subsequent use as a positive base. A deposit or withdrawal needs a separately justified flow convention. An unexplained change of quantity is insufficient.

## 3. Compose the requested transformation

### LLD-SBX-A01-002450#R03

For consecutive comparable subintervals require exact adjacency and continuity of the chosen investment rule. Multiply their gross factors in economic order. For a log return require each factor strictly positive and use the natural logarithm of the product. Adding the corresponding exact logarithms is equivalent. A cash-retention strategy may differ from compounding separate reinvested returns.

For a reproducible bound on log of positive rational g, write g = 2^k m with integer k and 1 ≤ m < 2. Use z = (m − 1)/(m + 1). Sum twice the terms z^(2j + 1)/(2j + 1) from j = 0 through N − 1. The nonnegative omitted tail is at most 2z^(2N + 1)/((2N + 1)(1 − z²)) by geometric comparison. Use the same rule with z = 1/3 for log 2, multiply its enclosure by k with endpoints ordered and add. Stop on certified decision precision or the arithmetic bound. Retain an unresolved enclosure at exhaustion.

### LLD-SBX-A01-002450#R04

**BOUNDED_OPEN.** Use gross factors or an independently certified enclosure of the requested transformation. Record every base, original value, event, precision limit and effective convention. Bound events, digits and series terms. A partial interval or uncertified log cannot enter an exact pair. Reassess both neighbouring returns and downstream adjustments on corrected evidence.

## 4. Test a split and an offsetting loss

### LLD-SBX-A01-002450#V01

One unit at 100 becomes two at 52 after a two-for-one split. With no other event the constant-holding gain is 4%. The raw unit loss is 48%. A further cash distribution of three per original unit under cash retention gives 7% total if the ending price excludes that entitlement.

### LLD-SBX-A01-002450#V02

Gross factors 1.10 and 0.90 compose to 0.99. Their log sum is log(0.99), below zero. A third gross factor zero leaves a defined cumulative loss of 100% and an undefined log. A split learned later cannot establish the earlier historical adjustment.
