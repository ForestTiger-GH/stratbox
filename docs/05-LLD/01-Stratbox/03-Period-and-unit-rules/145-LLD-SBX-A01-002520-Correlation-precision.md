# LLD-SBX-A01-002520 · How precisely can a correlation be read

**A coefficient printed as 1.00 can fall short of perfect agreement.** This proposed [precision decision](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#2-how-is-linear-association-measured) protects [the reported statistic](../../../03-How/01-Stratbox/04-Integration-and-calculation/47-Calculating-linear-and-rank-correlations.md) and its thresholds without requiring a floating point square root.

[Direct dependencies](146-Correlation-precision-dependencies.md#lld-sbx-a01-002520) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002520r02). Establishes exact threshold and display decisions from the qualified sign and dispersions.

## Contents

1. Identify an exact comparison.
2. Produce a certified decimal.
3. Limit the inference from uncertain inputs.
4. Move a value across a rounding boundary.

## 1. Identify an exact comparison

### LLD-SBX-A01-002520#I01

**FIXED.** The coefficient owner decides signs, equalities and thresholds on the strongest supported evidence for the quantity actually asked about. An exact computation on published numbers may answer a different question from the correlation of the underlying amounts.

### LLD-SBX-A01-002520#R01

Take signed rational C and positive rational D with C² ≤ D from a verified product and dispersion calculation. Interpret the value as C/√D. Keep zero variation and insufficient evidence outside this operation. For a signed threshold compare signs first. For equal positive signs compare C² and the product of D with the squared threshold. Reverse that magnitude order for two negatives. At zero decide equality directly. Preserve the requested strict or inclusive condition.

For two eligible statistics use the same sign test, then compare C₁² D₂ with C₂² D₁ for magnitude. For selection by absolute value retain the original signs and state the actual tie rule. Different populations need prior eligibility to compare. For magnitude one require exact equality C² = D on a defined statistic.

## 2. Produce a certified decimal

### LLD-SBX-A01-002520#R02

For a requested nonnegative decimal count k take T = 10^k. Unless the output has an explicit different rule use nearest with ties to even. Search for the largest integer q in [0, T] with q²D ≤ T²C². A binary search keeps zero as a valid lower bound and T + 1 as an invalid upper bound, moving the applicable bound to the integer midpoint until adjacent. Each step strictly shortens the interval.

Compare 4T²C² with (2q + 1)²D. Increment q if the left side is greater or equal with odd q in the equality case. Restore the sign, retain k fractional places and display rounded zero without suppressing the actual sign in evidence. Preserve the signed radical alongside the display. For an explicit different rule record its stage and certify its own boundary. Never round the square or denominator first.

## 3. Limit the inference from uncertain inputs

### LLD-SBX-A01-002520#R03

For uncertain observations apply the [joint evidence rule](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) to support, rank ordering, both dispersions and the result. Require positive dispersion throughout for a universal numerical claim. With several feasible assignments return only what they jointly establish. A tie on reported amounts may split on underlying values. For a certified enclosure refine until the entire feasible set yields one decision or carry the limit. A wide outer bound is no proof that an extreme can occur.

For known exact inputs a display can be settled while a more precise threshold remains untested. Keep the two obligations separate. A failed minimum-spread check for the intended purpose cannot be repaired by carrying more display digits.

### LLD-SBX-A01-002520#R04

**BOUNDED_OPEN.** Exact cross products or rigorously enclosing arithmetic may be used. Bound digits, interval subdivisions, number of feasible assignments and comparisons, including construction of T. On exhaustion retain any exact sign or bound already established and hold stronger wording. A changed input precision or comparison rule reopens dependent ranking, tie and threshold uses.

## 4. Move a value across a rounding boundary

### LLD-SBX-A01-002520#V01

For C = 199 and D = 40,000 the result is 0.995. At two places q = 99 at the lower step. The tie advances to 1.00. For C = 197 the 0.985 tie stays at 0.98. Neither underlying result equals one.

### LLD-SBX-A01-002520#V02

For C = −199 and D = 40,000 the result exceeds −1 but falls below −0.99. A display of −1.00 cannot reverse either decision. When one variable can be constant on the available evidence, displaying a rounded zero coefficient as a fallback is invalid.
