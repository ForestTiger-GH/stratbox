# LLD-SBX-A01-002540 · Partial correlation under fitted controls

**A control fitted to only one series cannot establish linear partial correlation.** This proposed [conditional comparison](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#3-which-controls-were-estimated) checks [both sets of residuals](../../../03-How/01-Stratbox/04-Integration-and-calculation/48-Checking-common-patterns-and-controls.md) on the same observations and measurement basis.

[Direct dependencies](150-Partial-association-dependencies.md#lld-sbx-a01-002540) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R03](#lld-sbx-a01-002540r03). Decides whether the residual vectors support the stated conditional association.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R01](#lld-sbx-a01-002540r01). Establishes the common sample after losses to controls.
- Contributes [ARC-SBX-A01-000150#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m01) · [R02](#lld-sbx-a01-002540r02). Supplies projection, rank and fit evidence for each response.
- Contributes [ARC-SBX-A01-000130#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m03) · [R03](#lld-sbx-a01-002540r03). Qualifies historical interpretation of fitted seasonal inputs.

## Contents

1. Specify a control space.
2. Recover the two projections.
3. Decide what variation remains.
4. Challenge a perfect control.

## 1. Specify a control space

### LLD-SBX-A01-002540#I01

**FIXED.** The fit owner establishes each projection on the specified terms. The coefficient owner verifies that the two projections address the same question and decides residual correlation. A known component, a term fitted on this sample and a forecast error have distinct meanings.

### LLD-SBX-A01-002540#R01

Take the eligible pair population, motivation for the controls, actual transformed observations and terms, order, lag, intercept convention, projection criterion, precision, treatment of missing values and information boundary. For this ordinary linear profile use equal pair weights and include a constant. Identify any different convention as a separate specification with its own interpretation.

Restrict to the same target occurrences with every required control available. Reconcile all losses and preserve the original comparison. Recalculate the uncontrolled comparison on those very dates. A change from the original number to this one measures a sample effect. A subsequent change on unchanged rows can describe the effect of conditioning.

## 2. Recover the two projections

### LLD-SBX-A01-002540#R02

Let X and Y be the two response columns and Z the shared matrix of control columns including the constant. Require evidence of the actual same Z and row identities in the two fits. For each response require its fitted vector in the column space of Z and residual e equal to observed less fitted. Verify that every column has zero product sum with e at the supported precision. These conditions characterize an ordinary least-squares projection. Any difference between two such fitted vectors would belong both to the control space and to its orthogonal complement.

Record the effective rank r, independent directions, sample count n, precision limits and n − r residual dimensions. If a redundant direction leaves coefficients unidentified, use a projection only when its uniqueness and permitted interpretation are established. Preserve the dependence warning. A preferred coefficient allocation cannot be inferred. If effective rank or projection varies enough under admissible precision to alter a required claim, withhold that claim.

## 3. Decide what variation remains

### LLD-SBX-A01-002540#R03

On the matched residuals calculate [the centred products](141-LLD-SBX-A01-002500-Linear-association.md#lld-sbx-a01-002500r02) and the corresponding linear coefficient. Check actual dispersion even with a positive residual dimension. A perfect fit on one side leaves no coefficient. With a constant and only one residual dimension, any two nonzero residual vectors give magnitude one. Flag the forced result and require a separate assessment for any stronger use.

Record how controls were chosen, fitted and renewed. A full-history seasonal adjustment or break selected on later dates prevents describing early segments as estimates available then. The return is a conditional descriptive relationship. It supplies no automatic discovery of an innovation, causal effect or common long-run equilibrium.

### LLD-SBX-A01-002540#R04

**BOUNDED_OPEN.** Use two qualified fits or a shared projection applied to both responses with proof of equal rows, terms and precision. Bound matrix extent, fits, retained projections and refinements. A failure on one side leaves the other fit on its own scope only. After a new cutoff or excluded row recover both projections again on the resulting support.

## 4. Challenge a perfect control

### LLD-SBX-A01-002540#V01

Take t = (−3, −1, 1, 3), u = (1, −1, −1, 1) and v = (−1, 3, −3, 1). They are centred and pairwise orthogonal. For X = 10 + t + u and Y = 20 + t + v the product sum is 20. With controls one and t the residuals are u and v. Their square sums are four and 20 and conditional correlation is zero.

### LLD-SBX-A01-002540#V02

Set X to 10 + t. The same two directions leave two residual dimensions but the X residual is exactly zero. Adding 2t as another control cannot restore it. An implementation reporting zero correlation here fails the variation check.
