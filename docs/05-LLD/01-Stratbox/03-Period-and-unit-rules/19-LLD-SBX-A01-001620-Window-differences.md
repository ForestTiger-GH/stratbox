# LLD-SBX-A01-001620 · Overlapping windows and permitted cancellation

**An unchanged common part can cancel in a difference while remaining essential to its growth rate.** This proposed [window comparison](../../../02-What/01-Stratbox/01-Statistical-objects/25-Rolling-totals-and-moving-averages.md#3-what-does-the-comparison-require) reconstructs the [overlap and the two issue choices](../../../03-How/01-Stratbox/04-Integration-and-calculation/32-Comparing-rolling-totals-and-means.md) before crediting entering and leaving observations.

[Direct dependencies](20-Window-differences-dependencies.md#lld-sbx-a01-001620) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R03](#lld-sbx-a01-001620r03). Determines the difference supported after permissible cancellation.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001620r01). Establishes the distinct assignments at a shared calendar position.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R03](#lld-sbx-a01-001620r03). Establishes whether a narrowed difference can be disclosed with earlier answers.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001620r04). Supplies affected window uses and the remaining inspection scope.

## Contents

1. Reconcile expected calendar positions.
2. Recover the contribution of the overlap.
3. Prove a difference with limited evidence.
4. Assess revisions and interrupted work.

## 1. Count membership and support

### LLD-SBX-A01-001620#I01

**FIXED.** The comparison evaluator owns both window decisions and the authorized comparison. A calendar position can be common to both windows while requiring two distinct source readings.

### LLD-SBX-A01-001620#R01

Generate each [actual window](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r01) independently on its own evidence basis. For equal length n with anchors h whole positions apart on the same contiguous calendar and the same anchor convention, h ≥ 0, overlap has max(0, n − h) positions. The union has n + min(n, h). This counts time slots. Preserve both assignments, including issue, scope and status, at every shared slot.

For other supported pairs merge the two ordered lists by the approved time correspondence. Tag leaving, entering and shared positions. Unmatched definitions or a change of exposure require a separate eligibility decision. Preserve any necessary earlier closes, resets, weights or other controls outside this union. Where h exceeds n, a gap between windows belongs to neither unless independently required.

## 2. Establish two levels

### LLD-SBX-A01-001620#R02

For complete additive windows derive earlier A and later B with the [qualified totals](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r02). In a common unit compute B − A as the sum of entering amounts less the sum of leaving amounts plus the sum of later less earlier over shared slots. Verify equality to the direct difference. On a shared economic basis a contribution can change through correction. A sum of zero across such changes need not indicate unchanged members.

For means use the [actual denominators](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r03). The contribution at a shared position is its later value times its later normalized weight less the earlier value times its earlier normalized weight. Divide every weight by its own eligible window total. Use 1/n for a complete unweighted mean of length n. Changing one exposure can change every normalized coefficient. Do not compare unscaled entering and leaving levels as the change of a mean.

## 3. Decide a limited difference

### LLD-SBX-A01-001620#R03

**BOUNDED_OPEN.** Where authorized to assess an additive difference without full levels, construct its exact signed terms. For each unresolved term require independent proof of a defined quantity and a common value across the relevant assignments, including units, time, coverage, revisions and precision at the claimed level. Group proven identical quantities and add their signed coefficients. Drop a group from the arithmetic only at exact coefficient zero. Retain the identity and proof in the evidence. A blank on both sides supplies no such proof.

If any necessary term still lacks support, withhold this result. Preserve every separate obligation for history, controls, completeness and disclosure even after cancellation. A stated complete-window requirement still fails when a mandatory amount is lost. A resolved difference alone cannot establish levels, direction of a ratio on a possibly signed base or [ordinary growth](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03). A different qualifying route needs its own evidence.

## 4. Reopen exact uses

### LLD-SBX-A01-001620#R04

For a changed source recover [affected uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) including both sides and any hidden controls. For a trailing window of length n on a stable calendar, a term at i can enter ends i through i + n − 1. Intersect with commissioned ends. Include both sides of any affected comparison and check whether the version changed for one or both. Preserve historical choices and the arithmetic under each. A new basis can change the rate while leaving the difference unchanged.

A merge of sorted windows visits each membership once. Limit retained assignments, proof of identity, exact products and traversal of dependent uses. A stopped merge leaves the unvisited range open. On restart bind both original windows and revised rights before relying on an earlier partial result.

### LLD-SBX-A01-001620#V01

Two trailing twelves displaced by one month need thirteen calendar slots. Displacement twelve needs twenty-four. With a departing 20, entering 30 and eleven retained 10s the totals are 130 and 140. Growth is 100/13 percent. A +3 revision in the later window alone gives 143 − 130 = 13. Rebuild both on that revision and obtain 133 and 143 with growth 1,000/133 percent.

### LLD-SBX-A01-001620#V02

Keep the same 20 and 30 but lose visibility of the eleven common values. If an authorized proof establishes the same defined contributions on both sides and the difference may be released, +10 survives. The ordinary full levels and percentage remain unsupported. Remove proof for one common month. A later-only correction of +3 in that month is now possible and the exact +10 is no longer established.
