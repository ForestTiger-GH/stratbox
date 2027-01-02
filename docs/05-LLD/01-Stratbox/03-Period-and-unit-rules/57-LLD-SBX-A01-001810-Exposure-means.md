# LLD-SBX-A01-001810 · Exposure weights and a combined rate

**A rate with no exposure can be absent while the current mean remains well defined.** This proposed [weighting decision](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#1-what-does-the-average-represent) reconstructs [each rate, its exposure and the larger population](../../../03-How/01-Stratbox/04-Integration-and-calculation/36-Weighting-rates-and-active-time.md). A different weighting can require that missing rate.

[Direct dependencies](58-Exposure-means-dependencies.md#lld-sbx-a01-001810) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001810r03). Calculates and checks the mean and preserves the exact weight evidence.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001810r01). Matches each rate to the actual economic exposure.

## Contents

1. Establish eligible exposure.
2. Respond to missing and zero weights.
3. Calculate the mean.
4. Combine previously aggregated groups.

## 1. Bind the economic question

### LLD-SBX-A01-001810#I01

**FIXED.** The contribution evaluator qualifies the rate and exposure together. The underlying group, amount, unit, reference window and weighting convention determine what the resulting mean represents.

### LLD-SBX-A01-001810#R01

Freeze the target population, dated membership, actual rate convention, eligible business, temporal basis, evidence boundary, exclusions and precision. Distinguish outstanding balances at a close, new advances over an interval, time at risk, contracts and equally weighted groups. A rate observed at the final close cannot establish its active duration. For equal groups require that specific question and assign one unit per eligible group.

Enumerate the independent expected membership and match each exposure to a qualified [rate role](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r01). Establish disjoint coverage, including the treatment of any unassigned exposure. Check the actual total weight against independent control evidence where required. Preserve overlapping, missing, supplementary and changed assignments separately. Equal sums cannot validate swapped group labels.

## 2. Establish what is usable

### LLD-SBX-A01-001810#R02

Resolve each nonnegative exposure w in exact compatible units, retaining any uncertainty. An unknown weight stays unresolved. A negative weight requires another explicitly authorized method. For a known positive weight require a compatible rate r. A measured rate of zero still contributes w to the denominator. A verified zero exposure contributes nothing to numerator or denominator for this weighting. Record an unavailable associated rate explicitly. Do not assign zero to that rate.

A separately required rate, supporting check or later substitution retains its original requirement. If the weight could be positive, the zero-exposure exception cannot justify an unconditional underlying mean without additional evidence. A missing positive-weight rate blocks the unqualified full result. A narrower selection must identify its actual eligible exposure.

## 3. Calculate and challenge

### LLD-SBX-A01-001810#R03

For the supported selection sum exposures as W. At W = 0 return undefined. Otherwise retain weights and normalized fractions w/W. Compute S as the sum of the products wr over positive exposures, exactly in a common rate convention. Return S/W, its unit, W, S, group identities, effective dates and the treatment of each zero. The exact normalized weights sum to one. Rescaling every exposure by the same positive factor must preserve the mean.

Check the mean lies within the minimum and maximum of supported rates at positive weights. Each deviation from either extreme has the same weak sign before weighting, proving the bound. A violation requires investigation. A pass cannot validate assignment. Reconcile any [independent total](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r02) before giving the corresponding assurance.

## 4. Resolve second aggregation

### LLD-SBX-A01-001810#R04

**BOUNDED_OPEN.** Use raw pairs or qualified group sufficient quantities. For disjoint compatible groups g require their actual Sg and Wg or exact means and weights from which Sg can be recovered. Add Sg and Wg separately, including the stated zero-weight treatment. When only rounded means remain, carry each supported interval through the weighted sum and divide by the positive total under the [joint evidence decision](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02). Equal group weights need their own grounds.

Without the group weights report only what is invariant under the supported alternatives. For instance, identical exact means can establish that same mean if the complete compatible membership and a positive combined weight are independently established. Keep actual weights unknown and withhold a claim to have reproduced them. Bound groups, matching, exact arithmetic and alternate cases. Preserve open scope on interruption. Revisit any decomposition after a membership or exposure change.

### LLD-SBX-A01-001810#V01

Means of 4% and 10% at exposures 90 and 10 give 4.6%. At 10 and 90 they give 9.4%. Both lie inside the eligible range. Dropping the exposures cannot justify the equal-weight answer 7% for a volume question.

### LLD-SBX-A01-001810#V02

The pairs (0%, 30) and (10%, 70) give 7%. A third group at verified zero exposure with no rate leaves this mean unchanged. Moving ten exposure units from the second to the third group requires its rate. Supplying the earlier zero exposure in place of that rate would produce a false 6%.
