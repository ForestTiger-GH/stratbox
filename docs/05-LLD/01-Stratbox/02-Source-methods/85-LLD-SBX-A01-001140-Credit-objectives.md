# LLD-SBX-A01-001140 · Ordered discrepancies and eligible prints

**The most balanced fit and the smallest total discrepancy can pick different answers.** This proposed [scoring decision](../../../02-What/01-Stratbox/01-Statistical-objects/11-Credit-estimates-and-competing-values.md#1-evidence-and-cost) separates [identification across ordered optima](../../../03-How/01-Stratbox/04-Integration-and-calculation/20-Comparing-credit-estimates-under-one-budget.md) from eligibility for a later preference. All discrepancies are amounts in millions of rubles.

[Direct dependencies](86-Credit-objectives-dependencies.md#lld-sbx-a01-001140) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m04) · [R02](#lld-sbx-a01-001140r02). Proves both attained minima before identifying a result on the final optimum set.
- Contributes [ARC-SBX-A01-000170#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m03) · [R04](#lld-sbx-a01-001140r04). Preserves competitor coverage and unresolved print intervals.

## Contents

1. Select the centres.
2. Establish two successive minima.
3. Identify an answer at the optimum.
4. Enumerate the eligible prints.

## 1. Select the counted set

### LLD-SBX-A01-001140#I01

**FIXED.** The regional credit interpreter owns the objective, its comparison population and proof. A change to the counted set creates a distinct optimization question. A better score has no power to relax a source restriction.

### LLD-SBX-A01-001140#R01

Freeze the [hard domain](79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r01), date, component, step, applicable [additional premises](81-LLD-SBX-A01-001120-Credit-proofs.md#lld-sbx-a01-001120r01), any [conditional scope](83-LLD-SBX-A01-001130-Industry-allocations.md#lld-sbx-a01-001130r03), requested target and admissible precision. From the [distinct quantities](75-LLD-SBX-A01-001090-Credit-supports.md#lld-sbx-a01-001090r04) on the declared scoring basis take each supported agreed published centre exactly once. Preserve all duplicate evidence and constraints. Give every included quantity unit weight. Keep the complete list of exclusions with reasons. Hold contradictory inputs for resolution. A required hard condition survives the absence of a scorable centre. With no supported centres withhold ranking.

For each included aggregate i let aᵢ be its implied amount, pᵢ its centre and dᵢ the absolute difference. Retain constant terms. For exact linear comparison introduce zᵢ ≥ aᵢ − pᵢ and zᵢ ≥ pᵢ − aᵢ. Compare maximum limits by requiring every zᵢ to fit, and sum limits by bounding their sum. Each feasible original point can take zᵢ = dᵢ. Conversely any feasible enlarged point bounds the true costs from above. Recalculate both actual costs on every returned witness.

## 2. Establish the final optimum set

### LLD-SBX-A01-001140#R02

First check common feasibility. Project a variable m constrained to dominate all zᵢ on the hard domain. Establish the exact infimum of m and whether it is attained. An equivalent certificate has a feasible point at m and an exclusion of every smaller value. If attainment is absent or unproved, preserve any justified bound and stop the ordered claim.

Fix the established maximum limit. Minimize the sum of zᵢ on that restricted domain with the same attainment test. Keep both values and witnesses. Intersect the hard domain with both attained cost limits. Every remaining original point is a final ordered optimum because a strict improvement in either ordered component has been excluded. For multiple permitted scenarios use their union at each stage. Keep all tied cases. Never give a case its own weaker maximum when comparing the joint optimum. Use the [checked projection or certificates](79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r03) within the authorized limits. An open lower endpoint cannot witness an optimum.

### LLD-SBX-A01-001140#R03

For each requested answer prove a common optimum exists and apply the [precision test](79-LLD-SBX-A01-001110-Stock-feasibility.md#lld-sbx-a01-001110r04) over the complete final set. A unique print can contain many points. Use [tier two or the weaker relied-on ground](81-LLD-SBX-A01-001120-Credit-proofs.md#lld-sbx-a01-001120r03) only at the proved precision, preserving the method, assumptions and domain. A chosen optimum can supply a benchmark without identifying every target.

Separately establish the free total-cost question on the hard domain with only the explicitly requested maximum cap, absent in the reference comparison. Retain its own feasibility, bounds, attainment and settings. The ordered maximum is never imported silently.

## 3. Establish actual competitors

### LLD-SBX-A01-001140#R04

**BOUNDED_OPEN.** Omit comparison or ask for eligibility on the authorized scope. Require a finite qualified projection over the final ordered optima with extrema limits L and U, U > L, and 4 × (U − L) ≤ max(|L|, |U|, h). A different restricted scope must be named. Impose no additional absolute width cap.

For each supported interval enumerate candidate multiples from the print at its lower limit through the print at its upper limit. Intersect each bin with the actual projection, honoring gaps and open ends. Alternatively require a checked feasibility decision for every candidate bin. Merge duplicates by integer step index. Require complete coverage, two to five actual prints, no possible zero, and one recorded benchmark from a common ordered optimum for the relevant set. Six witnessed distinct prints or any possible zero settles ineligibility early. A missing proof leaves eligibility open. Charge the [accepted search](77-LLD-SBX-A01-001100-Credit-inquiry.md#lld-sbx-a01-001100r02), including certification and candidate enumeration.

### LLD-SBX-A01-001140#V01

For implied amounts 1 + t, 2 + 0.75t and 3.4 − t over 0 ≤ t ≤ 0.4 at unit step, the largest discrepancy is max(t, 0.4 − t). It reaches 0.2 at t = 0.2, with sum 0.55. The unrestricted sum 0.4 + 0.75t reaches 0.4 at zero. Duplicating the third term changes the sum to 0.8 − 0.25t and moves its minimum to 0.4 on the t axis.

### LLD-SBX-A01-001140#V02

At unit step [9, 12] passes the relative boundary exactly with four prints. [10, 12.5) gives 10, 11 and 12. Closing the upper end adds 13. A proven union of the two singletons 10 and 12 permits only those two prints. In all three cases the benchmark still needs a joint witness.
