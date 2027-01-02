# LLD-SBX-A01-001500 · Evidence for a monthly reconstruction

**Even a known annual average may leave eleven possible July counts in a small example.** This proposed [reconstruction decision](../../../02-What/01-Stratbox/01-Statistical-objects/17-Population-counts-means-and-estimates.md#5-between-january-dates) specifies when an analyst can obtain a separate estimate for an [intervening month](../../../03-How/01-Stratbox/04-Integration-and-calculation/26-Reconciling-population-and-per-resident-measures.md). It supplies no default monthly population model.

[Direct dependencies](158-Monthly-population-dependencies.md#lld-sbx-a01-001500) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R03](#lld-sbx-a01-001500r03). Resolves the qualified reconstruction separately from observed population.
- Contributes [ARC-SBX-A01-000100#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000100m02) · [R01](#lld-sbx-a01-001500r01). Supplies applicable methodology and the actual treatment.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-001500r02). Supplies eligible issues for each source contribution.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-001500r02). Checks proxy and resident scope across time and boundary changes.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001500r03). Applies the specified accumulation in the additive profile.

## Contents

1. Establish the missing interval and method.
2. Interpret the contributions.
3. Compute a qualified reconstruction.
4. Reconcile a later benchmark.

## 1. Decide whether an estimate is requested

### LLD-SBX-A01-001500#I01

**FIXED.** The population interpreter admits the inputs and marks the result as reported, estimated or unresolved per date. Only the publisher's eligible January observation can fulfil the reference January position. A successful statistical reconstruction leaves its original gaps visible.

### LLD-SBX-A01-001500#R01

For each requested date bind territory, perimeter, population, actual instant, information boundary, measurement unit, basis of uncertainty, decision purpose and permitted estimate status. Resolve the [eligible opening issue](143-LLD-SBX-A01-001430-Population-selection.md#lld-sbx-a01-001430r03) and require a supported opening value. If only reported observations qualify, return their actual scope and gaps. If a separate estimate is requested require the effective method, responsible authority, applicable population, input selection and missingness rule, calendar, propagation law, rounding, validation, treatment of residuals, later benchmark policy and revision terms. Record the [actual decision basis](../07-Delivery-and-reader-evidence/01-LLD-SBX-A01-000390-Treatment-evidence.md#lld-sbx-a01-000390r01). A method selected later can support a new reconstruction.

## 2. Establish what each term measures

### LLD-SBX-A01-001500#R02

Partition time at reporting instants and boundary changes. Check each observation against its own [availability event](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02). For each interval record start inclusion and end exclusion or the method's explicit alternative. Require each event once, with its sign, classification, geographic assignment and control population. Births less deaths support natural change. Require separate net migration evidence or a qualified model for it. Represent perimeter transfers separately and establish no double counting on effective dates.

Administrative and electoral counts have their own age, eligibility, registration and coverage rules. Require a supported bridge, its uncertainty and unmatched remainder before any inference to permanent residents. A changing proxy alone cannot supply total change. Do not silently use zero for an uncovered term.

## 3. Evaluate the selected method

### LLD-SBX-A01-001500#R03

**BOUNDED_OPEN.** Evaluate only the specifically admitted model. For an additive balance in persons with exact signed terms, start at the qualified opening. Advance each interval by adding births, subtracting deaths, adding net migration, net perimeter transfers and any separately defined remaining contribution. Preserve each contribution and its origin. Use exact integer counts for events, rational quantities for specified estimates and round once under the agreed presentation rule. A negative population invalidates that path. An unresolved interval prevents dependent point estimates until a separately supported restart.

For bounded uncertainty carry the admissible joint assignments and evaluate each entire path with shared inputs fixed across its uses. For finite alternatives enumerate the permitted assignments, reject inconsistent paths and take the minimum and maximum of supported outcomes at each requested date. Preserve any gaps in attainable values where relevant. Empty support is a contradiction. A claimed point needs an invariant result or a specific admitted estimator with its uncertainty. A model requiring another inference rule must supply that rule and its evidence. Bound intervals, alternatives, intermediate digits, storage and effort. A truncated enumeration establishes neither full bounds nor uniqueness.

## 4. Retain the history

### LLD-SBX-A01-001500#R04

Compare a later eligible benchmark B with estimate E at the same instant, on the same perimeter and definitions. Retain B − E as the signed residual before adjustment. A residual cannot identify its cause. Reopen only under the applicable revision policy, with the original result, information boundary and exact [dependent uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) retained. A revised path and a historical estimate are different answers. Interruption preserves any completed qualified prefix within authority. Recheck the method and inputs before continuation.

### LLD-SBX-A01-001500#V01

Take opening 1,000 and closing 1,012 on consecutive January firsts. A gain of one each month gives 1,006 on 1 July. A gain of twelve in December gives 1,000. Withhold an unrequested interpolation even with both endpoints.

### LLD-SBX-A01-001500#V02

Suppose an additional exercise fixes the arithmetic mean of the twelve month openings at 1,006. This exercise has its own mean definition. Gains of six each in January and November give July 1,006. A gain of twelve in June gives July 1,012. In each path the sum above the baseline is 72 person-months. With nonnegative integer gains only, July can be any count from 1,002 through 1,012. For a July gain j over opening, the first six gains contribute between 6j and 11j to that sum. The last six contribute between zero and 5(12 − j). Every intermediate integer is attainable by moving individual unit gains one month at a time. Thus 6j ≤ 72 ≤ 60 + 6j. Neither this constraint nor a later close establishes an observed July.
