# LLD-SBX-A01-001860 · Can rounding explain a residual

**A discrepancy equal to the sum of the half-steps can require an excluded tie.** This proposed [precision decision](../../../02-What/01-Stratbox/01-Statistical-objects/33-Reconciling-totals-and-components.md#3-could-the-discrepancy-come-from-rounding) tests [a reported identity](../../../03-How/01-Stratbox/08-Recipient-verification/15-Reconciling-a-total-with-reported-components.md) in both directions. It can disprove a rounding explanation or show a way it could work.

[Direct dependencies](68-Residual-feasibility-dependencies.md#lld-sbx-a01-001860) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001860r03). Distinguishes nominal agreement from joint compatibility with the actual reporting rules.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001860r01). Establishes coefficient roles, compatible precision and common units.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001860r04). Resolves the reach of a changed rule or input through affected analyses.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001860r04). Checks release of an explanation including a numerical witness.

## Contents

1. Recover possible originals.
2. Check joint attainability.
3. Return the applicable finding.
4. Determine what survives.

## 1. Recover possible originals

### LLD-SBX-A01-001860#I01

**FIXED.** The contribution evaluator treats every required reading as a constraint on its actual underlying quantity. A compatible explanation needs one assignment satisfying all of them at once. Existence alone cannot establish that the producer used this assignment.

### LLD-SBX-A01-001860#R01

Take the [specified identity](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r01), signed unit conversions, distinct and repeated roles, original displayed readings, precision, reporting dates and dependence evidence. Require the complete applicable roster and origin findings. Preserve each exact nominal discrepancy separately. For each nearest-step reading p recover the [inverse interval](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r01) under the applicable rule and domain. Test each midpoint by actual forward rounding. Distinguish an exact input, a continuous unknown and a quantity restricted to a count or grid.

For an exact underlying relation T = sum of cx, the largest possible absolute nominal discrepancy under independent nearest-step enclosures is bounded by half the total's step plus the sum of half each component step times its absolute coefficient. Use zero error for an exact term. This follows by subtracting the underlying identity and bounding each reporting error. A larger discrepancy excludes this explanation. Equality needs simultaneous attainment.

## 2. Establish joint support

### LLD-SBX-A01-001860#R02

For independently variable continuous intervals and one linear identity, add the signed component intervals, reversing endpoints for a negative coefficient. Each finite extremum is included precisely when all contributing extrema are included. Intersect the sum with the total's interval. A singleton survives only with inclusion on both sides. Every interior sum is attainable by interpolating between supported assignments below and above it. For zero coefficients still verify the corresponding input domain.

With shared terms or other linear constraints combine coefficients of the same quantity and project the joint system by the [strict and weak bound elimination rule](../02-Source-methods/153-LLD-SBX-A01-001480-Population-controls.md#lld-sbx-a01-001480r03). Reuse its mathematical decision without importing any population identity. For finitely bounded grids enumerate the admissible discrete assignments and test residual continuous constraints for each. Check a witness against all original equations, domains and forward reporting rules. One witness suffices for existence. A negative decision needs exclusion of the whole admitted domain. Keep a bound on clauses, assignments, arithmetic and witness checks. A partial failed search is inconclusive.

## 3. Report the precise finding

### LLD-SBX-A01-001860#R03

Record exact agreement of the printed identity when the nominal difference is zero. When an underlying identity is required, classify joint support separately even in that case.

| Evidence | Decision |
| --- | --- |
| Complete required basis and established joint assignment or equivalent existence proof | Compatible under those rules |
| Applicable complete constraints and decisive exclusion | Incompatible on that basis |
| Missing premise, unresolved rule, unsupported relation or unfinished decision | Insufficient evidence |

Retain a proven contradiction for the tested subset even where the full control is incomplete. State any distinct tolerance result on its own grounds. Neither nominal agreement nor a permissive tolerance repairs incompatible underlying constraints. Check coverage, revisions and treatment before drawing a conclusion about the origin of the difference.

## 4. Retain the right claims

### LLD-SBX-A01-001860#R04

**BOUNDED_OPEN.** Use a decisive exclusion, a checked joint witness or an equivalent proof within the declared limits. Apply the result only to claims requiring that control. A separately admissible quotation can survive. Preserve source-specific controls and the independent evidence requirement. Reassess the entire dependent relation for a changed rule, term or revision even at the same printed total. Limit disclosure of detailed reasons and witnesses that could recover protected amounts.

### LLD-SBX-A01-001860#V01

Three positive tenths 3.1, 3.3 and 4.5 sum to 10.9. A printed 10.7 would need the lower endpoints 3.05, 3.25 and 4.45 and their sum 10.75. That total prints as 10.8 under positive half-up and ties to even. For 10.8 an interior witness is 3.07, 3.27 and 4.47 with sum 10.81 under either rule.

### LLD-SBX-A01-001860#V02

Three readings of 2.0 with a reported sum of 6.2 have the same absolute discrepancy. Under ties to even take three actual 2.05 values and total 6.15. All four ties qualify. Under positive half-up the components would display 2.1, excluding the only potential assignment. A revision of just the tie rule changes the control.
