# LLD-SBX-A01-002710 · Common losses and missed decisions

**A large error on the one missed date can decide which service wins.** This proposed [loss comparison](../../../02-What/01-Stratbox/01-Statistical-objects/50-Predictive-value-against-a-baseline.md#3-what-happened-on-the-missing-date) separates [performance on common observations](../../../03-How/01-Stratbox/04-Integration-and-calculation/50-Comparing-predictions-with-a-feasible-baseline.md) from the cost of all intended decisions.

[Direct dependencies](76-Missed-decision-dependencies.md#lld-sbx-a01-002710) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m03) · [R02](#lld-sbx-a01-002710r02). Determines the matched loss comparison and preserves omitted decisions.
- Contributes [ARC-SBX-A01-000150#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m02) · [R01](#lld-sbx-a01-002710r01). Supplies separately eligible predictions and reference outcomes.
- Contributes [ARC-SBX-A01-000300#M02](../../../04-Architecture/02-Forecast/04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000300m02) · [R01](#lld-sbx-a01-002710r01). Supplies the applicable Forecast score and its original convention.

## Contents

1. Match errors to decisions.
2. Measure comparable losses.
3. Include fallback or a missed decision.
4. Find the charge that changes the winner.

## 1. Match errors to decisions

### LLD-SBX-A01-002710#I01

**FIXED.** The comparison owner requires a shared decision population and loss unit for every directly compared score. Both the original candidate and the strategy including fallback retain their identities. An absent forecast has no numerical forecast error.

### LLD-SBX-A01-002710#R01

From the [decision roster](73-LLD-SBX-A01-002700-Origin-evidence.md#lld-sbx-a01-002700r03) identify each requested arm, frozen output, deadline disposition, target measurement, horizon and intended outcome issue. Match one actual outcome to that identity and measurement basis. Record pending outcomes, unrecoverable releases and conflicting assignments separately. A corrected outcome supplies a new evaluation on the same frozen prediction under the new authorized basis.

Freeze the error convention. In this profile use prediction less outcome. For another declared convention retain its order and convert explicitly before signed comparison. With error e in units U the absolute loss is |e| in U and squared loss e² in U squared. Reversing the sign leaves both unchanged, although an asymmetric loss may change. Keep the requested full precision through aggregation.

## 2. Measure comparable losses

### LLD-SBX-A01-002710#R02

Within each horizon take the intersection of eligible predictions with matched outcomes on the same decision identities. Keep the full eligible counts and all original positions. For a common set of size c positive calculate each sum of losses divided by c in the same unit. For a weighted policy use the same preassigned nonnegative weights on both sides and require positive total weight. With no support withhold a numerical comparison.

For each matched decision retain baseline loss less candidate loss. A positive value favours the candidate. With identical weights the mean paired difference equals the difference of those two means. Separate each arm's standalone rate of timely output from the common scored count. A loss cannot be made smaller by restricting one arm alone to easier dates.

## 3. Include fallback or a missed decision

### LLD-SBX-A01-002710#R03

On the complete scheduled population apply only the agreed service policy. For a fallback recover its eligibility, authority, timing and actual order when the primary result was unavailable. Count the substitution once as the strategy result, retaining the primary failure. For a fixed missed-decision charge apply it exactly to the eligible missed event in the same loss unit. Do not assign both fallback loss and a missed-output charge unless that joint loss was specified.

A missing outcome differs from a missing response. Where the required service loss cannot be established retain the missing obligation and withhold the full ranking unless supported bounds settle it. A known charge independent of the outcome can survive that gap. Record the original service as well as any alternative sensitivity calculation.

### LLD-SBX-A01-002710#R04

**BOUNDED_OPEN.** Use the specified loss and eligible service policy. Bound the join, number of horizons, precision and retained evidence. Resume on the same decisions and cuts, preserving late attempts. Reassess coverage, fallback and wording when the actual response time or scoring basis changes. A break-even charge explains sensitivity and cannot select a policy retrospectively.

## 4. Find the charge that changes the winner

### LLD-SBX-A01-002710#V01

Baseline absolute errors 2, 4 and 12 and primary errors 1, 1 and absent give common means three and one, with coverage three of three and two of three. A feasible fallback to the baseline on the last decision gives totals 18 and 14 across all three.

### LLD-SBX-A01-002710#V02

A separately commissioned charge c gives rival total 2 + c. The services tie at 16. At 18 the rival loses by two in total and two thirds on average. No agreed fallback or charge leaves the whole comparison open. A forecast reported after the deadline cannot remove that missed decision.
