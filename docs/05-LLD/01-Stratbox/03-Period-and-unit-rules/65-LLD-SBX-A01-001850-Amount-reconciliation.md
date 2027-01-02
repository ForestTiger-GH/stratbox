# LLD-SBX-A01-001850 · Independent totals and signed residuals

**A sum can agree exactly with a total derived from the same incomplete rows.** This proposed [control decision](../../../02-What/01-Stratbox/01-Statistical-objects/33-Reconciling-totals-and-components.md#1-which-identity-is-being-tested) separates [the expected identity, the independent challenge and the residual](../../../03-How/01-Stratbox/08-Recipient-verification/15-Reconciling-a-total-with-reported-components.md). It also supplies the unallocated term in a two-date comparison.

[Direct dependencies](66-Amount-reconciliation-dependencies.md#lld-sbx-a01-001850) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001850r03). Establishes the signed residual for the actual declared identity.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001850r01). Resolves the quantities and coverage of the proposed reconstruction.
- Contributes [ARC-SBX-A01-000180#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000180m01) · [R02](#lld-sbx-a01-001850r02). Identifies the work that must be repeated separately for a commissioned independent check.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001850r04). Traces the actual affected claims after a premise changes.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001850r04). Controls joint exposure of named components and the unallocated amount.

## Contents

1. State the expected identity.
2. Establish what the control can detect.
3. Preserve the signed remainder.
4. Explain its change.

## 1. Bind the terms before inspection

### LLD-SBX-A01-001850#I01

**FIXED.** The contribution evaluator compares the declared total with the particular signed reconstruction. Both sides retain their own origin, input status and eligibility. Any conclusion about a source or a release remains separate from this arithmetic control.

### LLD-SBX-A01-001850#R01

Freeze the target total T, signed roles c for the expected components x, unit, economic population, date or span, issue basis, classification, source selections, information boundary and claimed relation. Use c = +1 for an addition and −1 for a deduction after applying the stated sign convention. A negative amount and a deduction are separate decisions. Specify whether the relation asserts an exact identity, an identity before rounding or a partial list with a possible balance. Establish the tolerance, its grounds, comparison operator and precision independently of the observed gap.

Resolve each [economic occurrence](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01). Require disjoint coverage for a partition. For adjustments or eliminations give the signed relationship to the included terms explicitly. Compare the expected roles and actual occurrences in both directions. An extra aggregate may duplicate its components. A missing required position leaves the full identity untested even at apparent equality. A partial list that was deliberately commissioned can still have every required position.

## 2. Establish an independent control

### LLD-SBX-A01-001850#R02

Trace the supplied aggregate and each reconstructed term to their actual origins, transformations and shared premises. Specify the failure to be challenged. A separately supplied amount can expose a missing input in the reconstruction if its derivation is independent of that omission. Two views of one recalculation can check transcription while sharing a defect in membership. Unknown derivation limits the assurance to the demonstrated difference of paths. If independent repetition is required, apply the [actual work history](../05-Selective-recomputation/07-LLD-SBX-A01-000200-Independent-repetition.md#lld-sbx-a01-000200r03) at the protected step.

Return separate findings for existence, compatibility, coverage, independence for the stated purpose and the arithmetic comparison below. To grant the requested assurance require every mandatory finding for that claim. Keep a separately supplied quotation on its own evidence. A value substituted from the components cannot serve as the independent check of those components.

## 3. Carry the difference

### LLD-SBX-A01-001850#R03

For a compatible complete roster of required terms compute S = sum of cx and D = T − S in exact common units. Keep all original readings. Return positive for a higher printed total. If a source defines the opposite diagnostic direction, invert it explicitly before comparing. Record nominal equality, any permitted tolerance result and the [joint reporting test](67-LLD-SBX-A01-001860-Residual-feasibility.md#lld-sbx-a01-001860r03) when required. An accepted difference remains D.

Distinguish a known separate component, a permitted unspecified balance, a discrepancy under a claimed equality, missing evidence and incompatible basis. Retain a named additional component only on its own grounds. Revise the identity and recompute if it becomes part of S. Do not shift a residual into a convenient member. A material failed compulsory check holds the dependent use even where the signed discrepancy is exactly measurable.

## 4. Bridge two dates

### LLD-SBX-A01-001850#R04

**BOUNDED_OPEN.** Use a single-date control or a two-date account. For two dates require comparable definitions, signs, membership correspondence and both eligible controls. Subtract earlier from later for T, each signed term and D. Check that the signed component changes plus the change in D recover the change in T. A stable D can cancel in the movement without validating either level.

Bound roster, provenance traversal, numerical size and retained evidence. Keep unexamined positions open on interruption. Revisit affected claims on a changed issue, origin, control or precision rule. Check the visibility of the residual and its explanation with the rest of the response.

### LLD-SBX-A01-001850#V01

A reconstructed 12 + 108 gives 120. Copying that value into another cell checks no omission. An independent total of 120 permits comparison, but a missing required third component still blocks the full identity. With an explicitly scoped list instead, 140 less 20 gives 120 and adding the deduction again as a negative adjustment would count it twice.

### LLD-SBX-A01-001850#V02

Totals of 100 and 108 with named subtotals of 99 and 106 give differences of 1 and 2. Preserve +7 from named amounts and +1 from the residual. Raising the later named subtotal to 107 changes the explanation while preserving the total movement of +8.
