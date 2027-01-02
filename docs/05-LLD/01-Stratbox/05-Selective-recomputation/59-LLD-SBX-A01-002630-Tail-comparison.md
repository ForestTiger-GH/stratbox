# LLD-SBX-A01-002630 · Reference tails and finite precision

**A tie with the observed maximum can change a decision at the threshold.** This proposed [reference comparison](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#3-which-threshold-was-crossed) distinguishes [the numerical grid](../../../03-How/01-Stratbox/08-Recipient-verification/19-Checking-uncertainty-after-a-search.md) from the sampling precision of an estimated tail.

[Direct dependencies](60-Tail-comparison-dependencies.md#lld-sbx-a01-002630) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M06](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m06) · [R02](#lld-sbx-a01-002630r02). Decides which reference outcomes count and what their known extent establishes.
- Contributes [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R01](#lld-sbx-a01-002630r01). Supplies the original measured statistic on the applicable scale.
- Contributes [ARC-SBX-A01-000170#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000170m01) · [R04](#lld-sbx-a01-002630r04). Accounts for actual attempts without adding another reference outcome.

## Contents

1. Resolve which calculation applies.
2. Count exceedances and unresolved mass.
3. Reproduce the decision and qualify precision.
4. Cross the boundary by one tie.

## 1. Resolve which calculation applies

### LLD-SBX-A01-002630#I01

**FIXED.** The uncertainty owner fixes the reference construction and comparison before examining its outcome. An exact finite probability, a rank among exchangeable scores and a simulation estimate of a tail probability have different denominators and evidence.

### LLD-SBX-A01-002630#R01

Take the justified [reference population](57-LLD-SBX-A01-002620-Reference-selection.md#lld-sbx-a01-002620r03), actual observed statistic, ordering, outcome for no winner, tail direction, planned finite count B for simulation, stopping rule and any decision threshold α with strictness specified. Resolve comparison on the original supported precision. When both signs can win, use magnitude on the observed and reference sides alike.

For exact enumeration sum the authorized weights for reference outcomes at least as extreme as observed. The observation receives only the mass conferred by the model. There is no extra trial. For a rank test with B simulated scores require the stated joint exchangeability of the observed score and B reference scores under the null. Simulation from fitted parameters alone gives no such assurance.

## 2. Count exceedances and unresolved mass

### LLD-SBX-A01-002630#R02

Under that exchangeable rank rule count b reference scores at least as extreme, including equal scores. Return (1 + b)/(B + 1). Under exchangeability the observed position is symmetric among the labelled positions. Giving a tied observation the full adverse tie count is conservative for an upper-tail rejection. Compare the rational result directly with α. For rational α = a/d and an inclusive threshold require d(1 + b) ≤ a(B + 1).

For u unfinished or unresolved comparisons bound b between the established exceedance count and that count plus u. Convert both to bounds on the planned result. For exact enumeration use the known adverse mass and that mass plus unresolved weight. A conclusion fixed at both extremes can support only the limited bound allowed under the original policy. Incomplete evaluation cannot be recast as a completed smaller experiment. Distinguish invalid generation from lost comparisons.

## 3. Reproduce the decision and qualify precision

### LLD-SBX-A01-002630#R03

For independent simulated exceedance indicators conditional on the observation and fixed comparison law, the fraction b/B estimates the underlying conditional tail p for B positive. Its conditional variance is p(1 − p)/B. This calculation does not establish independence or characterize uncertainty in the model. The grid spacing 1/(B + 1) describes the resolution of the rank test. Estimating a standard error requires the applicable variance assumptions.

Retain the actual data cut, generation procedure and version, parameters, initial state or enumerated choices, deterministic draw order, achieved counts, ties, losses and precision. Preserve any alternate calibration as a separate exercise. Selecting the most favourable result after repeated simulation changes the decision procedure.

### LLD-SBX-A01-002630#R04

**BOUNDED_OPEN.** Retain ordered draws or a reproducible keyed reconstruction. On retry match each planned identity and keep one supported outcome. A conflicting retry needs review. Charge actual attempts and bound any refinement before observing its effect. Return the decision, claim, sensitivity and unresolved work separately. A failure to reconstruct the reference does not certify the observed winner.

## 4. Cross the boundary by one tie

### LLD-SBX-A01-002630#V01

With B = 999, 48 strictly larger and one tied score give 50/1,000. One more tie gives 51/1,000. At an inclusive 0.05 the first qualifies and the second fails. With one outstanding comparison and 49 established exceedances the interval crosses the decision.

### LLD-SBX-A01-002630#V02

At p = 0.05 and B = 999 the standard deviation of the simulated fraction under the stated independence is about 0.00690, well above 0.001. With zero observed exceedances the exchangeable rank rule gives 0.001. It cannot establish a zero population probability.
