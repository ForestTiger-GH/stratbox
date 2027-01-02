# LLD-SBX-A01-001870 · Contribution to growth and share of movement

**A segment growing by 10% can contribute six points to total growth and 150% of the net increase.** This proposed [additive account](../../../02-What/01-Stratbox/01-Statistical-objects/32-Contributions-to-growth-and-net-change.md#1-what-adds-up) keeps [the denominator of each statement](../../../03-How/01-Stratbox/04-Integration-and-calculation/38-Measuring-contributions-to-growth.md) visible even when the movement cancels.

[Direct dependencies](70-Growth-contributions-dependencies.md#lld-sbx-a01-001870) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001870r03). Determines contribution points and shares of a signed change on separate bases.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001870r01). Checks additive roles on the intended population.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001870r02). Computes the applicable own amount and growth on the original quantity.

## Contents

1. Recover both decompositions.
2. Calculate each change and its own growth.
3. Assign points and shares of movement.
4. Test offset and uncertainty.

## 1. Freeze the population

### LLD-SBX-A01-001870#I01

**FIXED.** The contribution evaluator carries signed amount changes on the original common population. It decides the denominator for each requested column separately. A failure confined to one column preserves all other independently qualified columns.

### LLD-SBX-A01-001870#R01

Resolve earlier and later dates or intervals, information boundary, definition, classification, amount units, valuation, issue, precision and control terms. Use the same additive rule at both positions. Reconcile membership across mergers, splits and changes in coverage. Require one disjoint allocation per economic position for a partition. Remove no apparent duplicates without a decision on their identity. A group already included in another cannot be an extra independent component.

Obtain the [two residuals and their change](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r04) with their actual status. A qualified unallocated remainder has a separate role. When coverage, control or the accounting relationship is unresolved, retain permitted individual changes but hold the full attribution. A partial decomposition with an authorized remainder does not identify its unknown constituents.

## 2. Establish the original change

### LLD-SBX-A01-001870#R02

For earlier and later totals T and U compute D = U − T. For each eligible signed term take the later contribution to the level less the earlier contribution, preserving the original values and signs. Include the permitted residual change exactly once. Call the resulting signed changes d. Require their exact sum to equal D. Preserve the difference and hold the full bridge if reconciliation fails.

Use [ordinary growth](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) only on the component's own eligible original quantity and positive opening base. A proved opening zero permits an amount contribution from entry while leaving own growth undefined. A missing opening report cannot establish entry. An adjustment defined as a deduction retains its deduction sign in the bridge regardless of how its underlying positive amount grew.

## 3. Choose the stated denominator

### LLD-SBX-A01-001870#R03

For ordinary total growth with eligible positive T and applicable U, report 100d/T points for each term. Their sum must equal 100D/T in percentage numbers. If T is zero, withhold this column and total growth. For a nonzero signed D, independently return 100d/D percent as each share of net movement. Their exact sum must be 100. A negative D reverses the order of the signed changes in this last column. Do not truncate at zero or 100.

At D = 0 return undefined for all net shares even when an individual change is zero. Retain the signed amounts and any qualified points. Keep exact fractions for reconciliation. Report a display difference separately if the rounded terms fail to add to the rounded total.

### LLD-SBX-A01-001870#R04

**BOUNDED_OPEN.** Return the commissioned columns on printed or supported underlying amounts. Preserve offsets by giving positive and negative sums where authorized. With opposing signs report gross movement G = sum of absolute changes and, for G positive, |D|/G. A small value reveals cancellation. Apply any specified small-denominator rule in its own units, retaining equality treatment. In its absence report the ratio and opposing signs without inventing a cutoff.

Use the [joint evidence set](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) for underlying decisions. Where D can be zero, withhold an unconditional underlying net percentage. Where its sign can change, expose that sensitivity. Bound all positions, evidence alternatives and rational size. On interruption preserve only supported positions, hold unresolved sums and resume under the same contributions or requalify a changed population.

## 4. Distinguish offsets

### LLD-SBX-A01-001870#V01

Amounts of 60 and 40 become 66 and 38. Return +6 and −2, own growth +10% and −5%, points +6 and −2, net shares +150% and −50%. With a new segment going from proved zero to 2 instead of an increase of 2 within an existing segment, its own growth is undefined even when both total movements agree.

### LLD-SBX-A01-001870#V02

Change the second closing amount to 34. The points +6 and −6 survive while both net shares are undefined. At 33 the changes +6 and −7 give D = −1, G = 13 and shares −600% and +700%. If the compatible later second amounts include 34, those nominal percentages cannot establish an always-defined underlying comparison.
