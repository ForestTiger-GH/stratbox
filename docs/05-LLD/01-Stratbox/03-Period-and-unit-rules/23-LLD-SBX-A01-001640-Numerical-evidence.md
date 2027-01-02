# LLD-SBX-A01-001640 · Which decisions survive uncertainty

**A bound crossing a threshold leaves a question open. Two feasible cases on opposite sides settle that the answer can change.** This proposed [precision assessment](../../../02-What/01-Stratbox/01-Statistical-objects/28-Precision-of-a-comparison.md#3-do-the-data-support-the-conclusion) distinguishes [what was printed, what could have been measured and what can be repeated](../../../03-How/01-Stratbox/08-Recipient-verification/13-Verifying-precision-and-rounding.md).

[Direct dependencies](24-Numerical-evidence-dependencies.md#lld-sbx-a01-001640) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001640r02). Qualifies the requested decision on the admissible joint values.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001640r01). Establishes which quantities can be treated as the same measurement.

## Contents

1. Recover the admissible quantities.
2. Prove a decision on its full domain.
3. Contain a failed calculation.
4. Reproduce the exact decision.

## 1. Describe the evidence

### LLD-SBX-A01-001640#I01

**FIXED.** The statistical evaluator qualifies each numerical assertion at its requested scope. The existence of a printable number cannot enlarge the evidence for an underlying rank, sign, threshold or last digit.

### LLD-SBX-A01-001640#R01

For each [original occurrence](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r01) distinguish an exact quantity for this purpose, a printed representative with supported measurement constraints and an unknown precision basis. Resolve scale, reporting step, domain and actual rule. For rounding to the nearest positive step s, start with the interval from printed p less s/2 to p plus s/2. Keep a boundary precisely when its forward rounding gives p. Intersect with domain constraints and reject an empty set. Other rules require their own inverse. A declared conservative error bound can supply an enclosure without proving its endpoints attainable.

Use one variable per actual underlying quantity. Share that variable across its repeated uses only with evidence of identity at the requested precision. Carry known dependencies, weights, admissible revisions and shared sign restrictions. Two editions printing the same amount can represent different quantities. Keep an unproved bound unknown. A precise calculation on reported inputs remains separately available.

## 2. Establish the claim

### LLD-SBX-A01-001640#R02

Check the existence of a feasible assignment first. Empty support is a contradiction. Unknown feasibility leaves the unconditional claim unresolved. Evaluate the requested expression and decision over joint assignments. Preserve undefined cases. In particular test a denominator for zero on that domain before using any quotient enclosure. If zero is possible do not claim a universally defined quotient. A conditional result must name the restriction.

**BOUNDED_OPEN.** Use exact enumeration of a finite supported set or a justified proof over its entire extent. For a linear form first combine coefficients of repeated quantities. For each positive coefficient take its lower bound for the minimum enclosure and upper for the maximum. Reverse for a negative coefficient. Add exactly and retain open ends if an indispensable extremum is excluded. Shared constraints may narrow this enclosure. For independent rectangles the ends follow by choosing each extremizer. For nonnegative products use monotonicity. Check whether a zero product could occur before excluding an endpoint at zero.

For a strict threshold greater than t a lower bound above t, or at t with equality excluded, suffices. For a nearest-even preview test containment in one display cell, including the actual parity rule at both ends. Retain the sign decision separately at printed zero. Crossing a decision boundary with a conservative bound requires refinement or an unresolved finding. To claim variability show feasible witnesses for the distinct outcomes.

## 3. Preserve numerical isolation

### LLD-SBX-A01-001640#R03

For each calculation fix the required decisions, precision policy and resource terms before evaluation. Keep exact signs, operands, units, constants and proof of rounding local to that calculation. Regrouping independent rows, changing reader settings or adding an unrelated long decimal cannot silently change any promised decision. A declared shared budget can instead limit which results are established. Report the affected scope and the unfinished questions.

Bound work, digits, joint cases, refinement steps, memory and elapsed time. Stop on a proof, witnessed nonuniformity for the requested property, proven contradiction or exhausted allowance. An interrupted refinement supports only completed claims within the agreed return terms. Never replace an unresolved number with a convenient zero.

## 4. Replay the decision

### LLD-SBX-A01-001640#R04

Return the authority and edition of the evidence, inputs, basis, processing order, conversions, exact value or expression, justified bounds, threshold, display unit, places, rounding rule and stage. Recompute from the original terms in isolation and again under the declared table arrangement. Compare exact quantity, available evidence, presentation and editorial choice separately. A difference confined to unused intermediate digits does not establish a changed economic reading. Limit supporting detail to the [authorized account](../05-Selective-recomputation/13-LLD-SBX-A01-000310-Evidence-for-a-bounded-question.md#lld-sbx-a01-000310r04).

### LLD-SBX-A01-001640#V01

For the test strictly above 5 the range (5,6] suffices. The attainable range [5,6] includes an equality case. Let one operand x vary in [1,2]. Independent subtraction of two ranges gives [−1,1] for x − x. Shared identity proves zero. Subtract two genuinely independent observations instead and both signs are possible.

### LLD-SBX-A01-001640#V02

The quotient of a positive amount by itself is one. If the admitted set also permits the same occurrence to be zero, the cancelled form still prints one but the original can be undefined. Repeat the adjacent-count growth test beside a separate hundred-digit value. Any loss of the confirmed threshold decision needs an explicit shared limitation.
