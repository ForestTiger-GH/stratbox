# LLD-SBX-A01-001480 · Regional partitions and country controls

**A country comparison can fail even when each regional row and every column passes alone.** This proposed [population control](../../../02-What/01-Stratbox/01-Statistical-objects/17-Population-counts-means-and-estimates.md#3-territorial-and-country-evidence) checks the [actual reporting partition](../../../03-How/01-Stratbox/04-Integration-and-calculation/26-Reconciling-population-and-per-resident-measures.md) and requires all shared quantities to have one possible value each.

[Direct dependencies](154-Population-controls-dependencies.md#lld-sbx-a01-001480) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R03](#lld-sbx-a01-001480r03). Establishes the country control and joint feasibility of the reported means.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001480r01). Checks the dated population partition and exclusions.

## Contents

1. Build the expected disjoint population.
2. Count the controls separately.
3. Test for one joint assignment.
4. State what was established.

## 1. Identify contributors

### LLD-SBX-A01-001480#I01

**FIXED.** The population interpreter owns comparison with the published country quantity. A control stays outside its contributors. One native quantity has the same value wherever it occurs in the selected system of balances.

### LLD-SBX-A01-001480#R01

Freeze year, applicable edition, stock date or mean interval, component, exclusions, source identity and publication perimeter. Check the [independent regional roster](145-LLD-SBX-A01-001440-Population-sources.md#lld-sbx-a01-001440r02). For Arkhangelsk with Nenets separately present use Arkhangelsk excluding Nenets. For Tyumen with Khanty-Mansi and Yamal-Nenets separately present use Tyumen excluding both. Preserve both inclusive forms for other uses. Require the [actual dated partition](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r03) across the whole requested perimeter. One substitute or overlap stops the national inference even with the expected number of rows.

## 2. Establish independent controls

### LLD-SBX-A01-001480#R02

For separate bulletin regional tables from 2013 through 2024 require nine control positions, except eleven in 2015 and ten in 2016. Classify them by actual scope, distinguishing the one full country from partial country and district controls. A different published exclusion requires a new comparison decision. For 2013–2014 expect 85 − 2 = 83 regional terms. For 2015–2024 require 87 − 2 = 85. Test each reported component with its own coverage. Use only the available mean years. The 2012 and operational subject lines cannot supply an independent country comparison alone.

For each required comparison read the [actual fields](151-LLD-SBX-A01-001470-Resident-components.md#lld-sbx-a01-001470r01). Where complete calculate printed disjoint sum less corresponding country in signed persons. Keep row conflicts separate. For exact stocks require zero and qualified components. With missing support give the specific gap. Never use a remainder from the country as an input to its own test.

## 3. Decide joint feasibility

### LLD-SBX-A01-001480#R03

For rounded means take the nonnegative admissible intervals under the documented precision. Use one variable per actual underlying quantity. Identify repeated uses before taking any sums. Add required regional and country T = U + R equations, each country component equal to its specified disjoint sum and all other applicable restrictions. Include only established relations. Missing data can leave an incomplete control even when a relaxed system is feasible.

For continuous rational linear bounds the reference decision uses elimination. Express each equality by two weak inequalities. Keep strict endpoints strict. At each variable carry forward independent clauses. Normalize the rest as lower and upper bounds using exact division and reversing order for a negative divisor. Compare every lower expression with every upper expression. Require strict order if either bound is strict, weak order otherwise. An isolated one-sided family places no further constraint on the remaining variables. A false constant disproves feasibility. Keep the parent constraints for explanation.

After successful elimination recover a witness in reverse order. Take the largest lower and smallest upper, using the common value only if both allow it. For different finite ends take their midpoint. For a single finite end move one unit inside, for no ends take zero. Verify every original inequality and forward rounding. Each projection preserves exactly the assignments admitting an extension because a real interval between the tight bounds exists precisely under these comparisons.

### LLD-SBX-A01-001480#R04

**BOUNDED_OPEN.** Use that decision or an equivalent proved method. For an explicit finite grid intersect with its actual domain and enumerate admissible tuples subject to the same constraints within limits. A relaxation witness cannot settle an integer restriction. Unsupported dependencies, unknown precision or exhausted proof leave compatibility open unless known constraints already prove impossibility. For l lower and u upper bounds allow l × u comparisons per step. Limit generated clauses, bit lengths, witness storage, alternatives and elapsed work. Return the last checked scope after interruption. Distinguish printed agreement, possible underlying agreement, proved contradiction and incomplete evidence. No successful test reconstructs the publisher's unrounded numbers.

### LLD-SBX-A01-001480#V01

Under nearest-unit rounding with halves up, two disjoint regions each print T = 21, U = 10, R = 10. The country prints 43, 21, 21. Each row and column separately admits its own witness. Yet each region has true T below 21 by its components. Their sum is below 42. The country requires at least 42.5. Reject the joint claim.

### LLD-SBX-A01-001480#V02

Two admissible sums meet a required total only at 8.5. A total printed as 8 at nearest whole with ties to even can include that endpoint. At halves up it cannot. Recheck the component endpoints too. Replacing an exclusive parent by its inclusive counterpart fails R01 even under a numerically feasible system.
