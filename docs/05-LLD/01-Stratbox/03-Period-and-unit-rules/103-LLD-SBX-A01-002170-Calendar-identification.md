# LLD-SBX-A01-002170 · Identifying a calendar effect

**A holiday or weekday effect can reproduce a seasonal pattern exactly.** This proposed [identification decision](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#3-can-the-effects-be-separated) checks [the variation that separates the effects](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/26-Testing-calendar-exposure.md) before approving a calendar correction. It distinguishes an estimable combined movement from individual coefficients.

[Direct dependencies](104-Calendar-identification-dependencies.md#lld-sbx-a01-002170) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R02](#lld-sbx-a01-002170r02). Determines which of the proposed calendar effects are distinguishable.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002170r01). Verifies the period and exposure definition of each comparison.

## Contents

1. Establish the exposure reference.
2. Check which combinations can be identified.
3. Compare calendar treatments.
4. Decide what can be removed.

## 1. Define ordinary exposure

### LLD-SBX-A01-002170#I01

**FIXED.** The seasonal analysis owner identifies the ordinary seasonal pattern and the calendar contrast the adjustment is supposed to remove. A numerical fit cannot choose the economic reference by itself.

### LLD-SBX-A01-002170#R01

For each [dated exposure](101-LLD-SBX-A01-002160-Operating-calendar.md#lld-sbx-a01-002160r02) specify the unit, centring period, ordinary level by season or common reference, applicable scope, weights, revision and historical availability. Compute each deviation as actual exposure less its approved reference. Freeze how a normal seasonal difference is represented in the seasonal term and which departures enter calendar correction. Use no later calendar decision or observed period to centre an earlier as-known estimate.

For a response level represented by c + b(x − m), replacing m with n can preserve every fitted value if the intercept becomes c + b(n − m). The part attributed to the exposure then changes by b(m − n). Check both the combined reading and the component definition. Twenty-two days differ from 21 by one and from 20 by two.

## 2. Establish independent variation

### LLD-SBX-A01-002170#R02

On the actual supported estimation rows form the proposed columns for baseline, seasonal pattern, working-day composition, period length, holiday windows, interventions and other retained terms. Apply the actual documented transformations and constraints. Preserve exclusions. For a simple exact linear design with rational columns, test dependence by eliminating each pivot from the other rows in stated column order with exact arithmetic. A column with no remaining pivot is dependent on earlier columns. Retain the relation and verify it on the original rows. Include any imposed identifying equations when assessing the restricted parameter set.

For a linear contrast with coefficient row h, consider each parameter change v satisfying Xv = 0 and the homogeneous identifying constraints. Two parameter assignments separated by v produce the same fitted history. The contrast is identified by those linear conditions exactly when hv = 0 on every such direction. Obtain directions by setting one free variable to one and the others to zero and solving the pivot equations. Distinguish restrictions supplied by assumption from evidence in the observations. Extra inequality restrictions require their own feasibility check.

### LLD-SBX-A01-002170#R03

For measured or transformed numerical columns require an appropriate numerical rank and stability assessment with the effective scaling, tolerance, dependence, estimation losses and alternative treatment. Exact independence in a simplified design cannot establish a stable time-series estimate. Preserve weak distinguishing observations and any sensitivity to losing them. The weekday counts summing to period length already supply a dependence when all are included unaltered.

Compare no calendar term, a generic weekday treatment and a supported operating calendar where available. Hold economic history, information end, measurement, candidate opportunities and evaluation periods fixed. Preserve signs, rationale, coefficient stability, residual evidence, revisions, warnings and performance at eligible later or held-out dates. Disclose unavailable contrasts. A test of residual seasonality alone cannot select a calendar.

### LLD-SBX-A01-002170#R04

**BOUNDED_OPEN.** Use the supported separate effect, an explicitly assumption-dependent treatment or a limited joint interpretation. For a proportional daily model only, scale the actual flow by reference exposure divided by positive actual exposure. Retain the constant-productivity premise. Carry unresolved material differences into review. Bound design size, arithmetic, competing models and evidence. On incomplete identification withhold the unjustified split.

## 3. Distinguish equal histories

### LLD-SBX-A01-002170#V01

Each fourth quarter alone has an extra day and an excess of six over a known baseline. The only observed equation for quarter effect a and day effect b is a + b = 6. The direction (1,−1) preserves it. A comparable fourth quarter with no extra day and observed excess two supplies a = 2 and hence b = 4 in this exact model.

### LLD-SBX-A01-002170#V02

For 210 units over 21 weekdays including one closure, a twenty-day reference yields 200 using weekdays and 210 using actual operating days under constant productivity. A calendar that counts the closure as a workday changes the answer without changing the recorded flow.
