# LLD-SBX-A01-001300 · Reported budget balances and precision

**A discrepancy inside a rounding allowance is still a difference in the reported figures.** This proposed [balance check](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#1-three-numbers-for-one-interval) keeps the [native residual, precision judgment and preview](../../../03-How/01-Stratbox/04-Integration-and-calculation/22-Reconciling-budget-balances-and-releases.md) identifiable for each requested fiscal period.

[Direct dependencies](118-Budget-balances-dependencies.md#lld-sbx-a01-001300) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000080#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02) · [R02](#lld-sbx-a01-001300r02). Establishes the signed balance residual and its supported precision.
- Contributes [ARC-SBX-A01-000080#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01) · [R01](#lld-sbx-a01-001300r01). Verifies the actual reported triple and its statuses.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001300r01). Establishes the common perimeter, representation and unit.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001300r04). Evaluates exposure across operands, residuals and previous application disclosures.

## Contents

1. Bind the reported triple.
2. Calculate and bound the discrepancy.
3. Produce a distinct preview.
4. Limit the finding and its release.

## 1. Bind the triple

### LLD-SBX-A01-001300#I01

**FIXED.** The fiscal calculation owner judges the exact signed control. The publication interpreter supplies the original amounts. A successful control can establish arithmetic agreement at the tested representation. It gives no independent proof of date, completeness of detail or correctness of every input.

### LLD-SBX-A01-001300#R01

Generate one triple per intended perimeter, frequency, definition, source occurrence and edition, actual interval and representation. Use [the applicable economic lines](111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r02). Require reported revenue R on 1, expenditure E on 2 and signed balance B on 3, each exactly once in compatible billion RUB units. Preserve signs and original statuses. Treat unresolved duplicates and contrary role evidence as conflicts. A missing, withheld or unreadable term makes the control untestable. Record concurrent reasons. Line 3.1 cannot supply B.

For native reading require actual stored observations or qualified stored formula results. Missing formula results stay missing. A local recalculation cannot provide an issuer value. For issuer display require the actual display evidence at the claimed precision. Where only that display survives limit the answer accordingly.

## 2. Establish sign and precision

### LLD-SBX-A01-001300#R02

Represent finite decimal amounts as signed integer coefficients and fractional digit counts. Align to the maximum count by exact powers of ten. Compute the implied balance I = R − E and signed residual D = B − I on this common scale. Positive D means the reported balance exceeds the implied one. Return R, E, B, I and D with their roles and the original evidence. Never overwrite B.

For each exact operand use zero error. For a known nearest step require a positive step in the same unit and exact divisibility on a common scale. Reject a conflicting grid. Use half that step as the absolute error bound. Another rounding rule needs its own established bound. For unknown precision retain the nominal calculation with an unknown combined allowance. Where every limit is supported add all three to get A. This encloses the discrepancy error regardless of dependence.

Report D = 0 separately from |D| ≤ A. If |D| > A, the discrepancy exceeds the allowance. Equality at the limit is inside this conservative test. A claim of feasible underlying agreement needs the actual endpoint rules and common assignments. For independent scalar intervals, intersect the balance interval with the revenue interval minus the expenditure interval, reversing the expenditure endpoints and retaining their inclusion. A sole excluded contact fails.

## 3. Compare displays

### LLD-SBX-A01-001300#R03

**BOUNDED_OPEN.** Evaluate native, evidenced issuer or requested reference preview readings separately. For the reference preview round each available reported operand once to tenths of a billion. Divide its absolute magnitude by 0.1 in exact units, taking quotient and remainder. Increment when twice the remainder exceeds the divisor or equals it with odd quotient. Restore the sign, treating a rounded zero as a preview. Recompute I and D from these three new operands. Never round the old residual to obtain the new check.

For a fixed warning record the comparison, unit, threshold, treatment of equality and representation. Use it only on the stated reading. A missing input cannot become a zero or an inferred value by changing precision. No alert threshold supplies a reporting step.

## 4. Preserve a limited finding

### LLD-SBX-A01-001300#R04

Return per occurrence and interval the checked representation, exact difference, precision status, alert status, affected positions and dependent conclusions. Withhold an unsupported reconciliation. Preserve an independently qualified series reading with its material warning. Bound periods, candidates, decimal widths, evidence and elapsed time. After selection a complete pass uses three reported positions per applicable control. An interrupted pass identifies pending triples.

Before disclosure test prior and simultaneous releases, including any combination of totals, residuals or reasons revealing protected inputs. Withhold unsafe or unresolved releases. Reassess [dependent decisions](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) after changed operands or methods even at equal balance. Neither a discrepancy nor its resolution authorizes delivery or source changes.

### LLD-SBX-A01-001300#V01

At R = 10.1, E = 11.0 and B = −1.0, I is −0.9 and D is −0.1. Three nearest steps of 0.1 give A = 0.15. Change B to −1.1 and D becomes −0.2. Both nonzero discrepancies fail an exact equality requirement. Only the latter exceeds the stated rounding allowance.

### LLD-SBX-A01-001300#V02

For 0.15, 0.17 and 0.14 the native D is +0.16. The preview operands 0.2, 0.2 and 0.1 give +0.1. A strict absolute alert above 0.15 therefore changes. Rounding just the native residual gives +0.2 and the wrong preview verdict.
