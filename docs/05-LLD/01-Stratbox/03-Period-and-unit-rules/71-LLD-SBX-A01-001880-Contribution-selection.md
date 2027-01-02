# LLD-SBX-A01-001880 · Extremes and omitted contributions

**Filtering a contribution table can hide the entire offset to its leading item.** This proposed [selection decision](../../../02-What/01-Stratbox/01-Statistical-objects/32-Contributions-to-growth-and-net-change.md#3-what-happens-when-changes-cancel) preserves [extremes, ties and the undisplayed amount](../../../03-How/01-Stratbox/04-Integration-and-calculation/38-Measuring-contributions-to-growth.md) under the scope of the original calculation.

[Direct dependencies](72-Contribution-selection-dependencies.md#lld-sbx-a01-001880) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R03](#lld-sbx-a01-001880r03). Preserves the full denominator and the sum of omitted effects.
- Contributes [ARC-SBX-A01-000420#M01](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m01) · [R01](#lld-sbx-a01-001880r01). Resolves permitted visibility for the selection and comparison.
- Contributes [ARC-SBX-A01-000110#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m04) · [R02](#lld-sbx-a01-001880r02). Establishes the eligible extreme set and all ties.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R03](#lld-sbx-a01-001880r03). Assesses combined recovery from filtered views, original totals and inferred effects.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R04](#lld-sbx-a01-001880r04). Resolves economic support for the proposed interpretation.

## Contents

1. Define the comparison set.
2. Select all applicable extremes.
3. Account for what is omitted.
4. Limit the explanation.

## 1. Recover the full account

### LLD-SBX-A01-001880#I01

**FIXED.** The contribution evaluator qualifies the extremes and remainder on the authorized population. A presentation choice cannot silently change that population, the unit of contribution or the original denominator.

### LLD-SBX-A01-001880#R01

Freeze the [eligible column](69-LLD-SBX-A01-001870-Growth-contributions.md#lld-sbx-a01-001870r03), original account, membership, point in time, issue, disclosure terms, ordering and requested universe. Specify whether the question concerns named components or every term in the reconciliation. Identify a residual separately even if it is the largest term. A residual cannot win a ranking of named components. Preserve it in the additive account.

For a statement about every contributor require a qualified comparison against every eligible position or a decisive bound excluding a competitor under the same evidence. Distinguish the population authorized for the calculation from the one visible to the recipient. Resolve which question may be answered before returning a rank, tie count or exclusion reason.

## 2. Establish extremes

### LLD-SBX-A01-001880#R02

Inspect the exact signed values of the specified column. For the greatest increase retain the maximum strictly positive value and all attaining positions. For the largest drag retain the minimum strictly negative value and all attaining positions. Return an empty side for proved absence of that sign. Preserve zero separately. An undefined column supports neither assertion. A net-share rank on a decline answers a different question from the greatest positive amount change.

For a complete roster a single traversal retaining both current extremes and their equal members suffices. Replace a set on a strictly better candidate and append on equality. List tied members in the agreed stable order. For an assertion about underlying values test the proposed comparison jointly against every competitor, including exact equality when claiming a tie. Equal printed values alone establish only a display tie. Incomplete evidence leaves the unrestricted claim open.

## 3. Preserve the accounting boundary

### LLD-SBX-A01-001880#R03

For each additive column divide the original keyed roles into selected and omitted exactly once. Sum each part before rounding. Check selected plus omitted against the [complete movement](69-LLD-SBX-A01-001870-Growth-contributions.md#lld-sbx-a01-001870r02) or its corresponding normalized total. Include the residual on whichever side owns it. Do not sum own growth percentages. Return scope, selected terms, permitted remainder, denominator, adjustment and precision. An explicit recomputation on a new population requires a new qualified account.

**BOUNDED_OPEN.** Use a full display, an approved selection or a qualified partial assertion. Review the combined exposure of original totals, names, order, ties, omitted contributions and earlier views. Suppressing a remainder alone cannot protect a value recoverable from the visible sum and the grand total. Restrict additional terms or withhold the response. Bound comparison work, tie storage and projected detail. Interruption preserves undecided extent. Reassess the original and restricted account together after a correction.

## 4. Explain only the measured movement

### LLD-SBX-A01-001880#R04

Preserve membership changes and unallocated differences. A shift in balances cannot identify the same customers moving between groups. Require an admissible transition history for that assertion. Use [rates and their actual exposures](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r01) for a portfolio rate, [qualified differences of shares](53-LLD-SBX-A01-001790-Part-and-whole.md#lld-sbx-a01-001790r04) for a share and a supported index calculation for a chain. A split of an additive amount alone supplies none of those results.

### LLD-SBX-A01-001880#V01

Changes +6, +6, −5 and a residual of −3 give +4. Keep both ties at +6. Showing one positive term leaves −2 omitted. Showing both leaves −8 omitted. With a base of 100 the corresponding points have the same numbers. For one term growing from 60 to 66, +10% is its own growth.

### LLD-SBX-A01-001880#V02

Balances of 90 and 10 become 12 and 108. The effects are −78 and +98 points on 100, explaining +20% balance growth. The same figures permit old customers to leave and new customers to enter, or retained business to move across groups with extra inflows. The largest positive contribution cannot choose between these histories.
