# LLD-SBX-A01-001830 · Rate and weight substitutions

**A higher portfolio mean can accompany a fall in every group rate.** This proposed [factor calculation](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#1-can-i-recover-the-group-movements) compares [two orders of substitution](../../../03-How/01-Stratbox/04-Integration-and-calculation/37-Separating-rate-and-composition-effects.md). The answer depends on the specified population, the rate attached to each exposure and the question the reader asks.

[Direct dependencies](62-Rate-and-mix-dependencies.md#lld-sbx-a01-001830) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001830r03). Allocates the measured movement under each permitted substitution order.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001830r01). Establishes comparability of both actual portfolios.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001830r04). Assesses release of the factor explanation and its recoverable group information.

## Contents

1. Reproduce the two means.
2. Establish two intermediate populations.
3. Allocate the movement.
4. Distinguish opposite readings of the same total.

## 1. Recover both endpoints

### LLD-SBX-A01-001830#I01

**FIXED.** The contribution evaluator qualifies each weighted mean and each substitution separately. Every effect expressed in percentage points uses one common rate convention. The effects for an admitted path must add exactly to the difference between its endpoints before display rounding.

### LLD-SBX-A01-001830#R01

Freeze the earlier and later dates, membership relation, evidence cutoff, units, exposure basis, rate period, precision, permitted uses and proposed order. Resolve each group across both dates. For changing scope first settle the [dated membership](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r01). A change of group definitions can break a comparison even when every label persists.

Use the [eligible exposure totals](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) to reconstruct earlier and later means from actual pairs. Keep rates as percent numbers. Write a and b for the old and new fractions of exposure and r and s for the corresponding rate vectors. Let M(a,r) be the sum of products of matching entries. Verify A = M(a,r) and B = M(b,s) against each required control, retaining the group amounts. A separately supported overall change requires less information than this attribution.

## 2. Establish the substituted terms

### LLD-SBX-A01-001830#R02

Check the economic meaning of applying later rates to earlier business before forming U = M(a,s). For each positive a require the corresponding s. Independently validate the reverse question V = M(b,r), requiring r wherever b is positive. Repeat the coverage, rate convention and zero-weight checks for each new pairing. Treat changes in classification, product or eligible business explicitly. Label U and V as substituted comparisons. Neither claims a transaction at the substituted rate.

Preserve each feasible path separately. If several admissible rate vectors reproduce a published mean, test the proposed conclusion over all supported alternatives. Two witnesses with opposite effects disprove a unique direction. An independent aggregate does not determine every rate.

## 3. Assign effects by name

### LLD-SBX-A01-001830#R03

For rates first return rate U − A and weight B − U. For weights first return weight V − A and rate B − V. Use this factor naming even if the display changes the column order. Each path telescopes. Their difference in rate effects, second order less first, is J = B − U − V + A, equal to the sum of (b − a)(s − r) over groups. The corresponding change in weight effect is −J.

**BOUNDED_OPEN.** Use the specified order. For an expressly requested equally weighted allocation with both paths supported return rate (U − A + B − V)/2 and weight (V − A + B − U)/2. This allocates half of J to each relative to the pair U − A and V − A. Showing J as an additional contribution would count it twice. If one path fails, preserve the other under its own interpretation and hold the average.

### LLD-SBX-A01-001830#R04

Return basis, original rates and weights, applicable substitutions, evidence, limitations and the chosen order with the unrounded effects. Use [joint precision](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) for claims about actual rates behind printed values. Bound matching, alternatives, numerical size and retained cases. Reuse paired observations within the same revision. A stopped traversal cannot support attribution over all groups. Reassess the full explanation after any changed term, including an unchanged endpoint reproduced from different rates. Check exposure of a sign or an interval together with the original totals before release.

## 4. Distinguish explanations

### LLD-SBX-A01-001830#V01

Balances of 90 and 10 become 12 and 108. Rates of 4% and 10% become 3% and 9%. A, B, U and V are 4.6%, 8.4%, 3.6% and 9.4%. Both orders give rate −1 and weight +4.8 points. Later rates of 12% and 8% give the same B with U = 11.6%. Now the equal-order rate effect is +3 points. Its sign alone distinguishes the two alternatives.

### LLD-SBX-A01-001830#V02

At later rates of 3% and 8%, B = 7.5% and U = 3.5%. The rate and weight effects in points are (−1.1, +4.0) and (−1.9, +4.8). Return (−1.5, +4.4) under equal orders. A further −0.8 for interaction would leave +2.1 rather than the observed +2.9.
