# LLD-SBX-A01-001070 · Ten-sheet project finance history

**The last requested survey can determine the geography even when that survey is missing.** This proposed [history selection](../../../02-What/01-Stratbox/05-Product-and-release-obligations/02-Project-finance-history-workbooks.md#1-dates-and-rows) establishes what a [ten-sheet project finance workbook](../../../03-How/01-Stratbox/06-Edition-and-delivery/13-Checking-a-project-finance-history.md) owes before counting the reported numbers.

[Direct dependencies](72-Survey-history-dependencies.md#lld-sbx-a01-001070) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m03) · [R04](#lld-sbx-a01-001070r04). Resolves the history obligations, exclusions and qualified values.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001070r01). Establishes the usable survey edition for each requested day.
- Contributes [ARC-SBX-A01-000210#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01) · [R03](#lld-sbx-a01-001070r03). Binds each date and row to the correct measure view.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R04](#lld-sbx-a01-001070r04). Tests the observed position against the independently owed role.

## Contents

1. Preserve the requested issue set.
2. Establish the dated geography.
3. Build the ten views.
4. Calculate coverage by coordinate.

## 1. Identify the selection

### LLD-SBX-A01-001070#I01

**FIXED.** The banking survey interpreter establishes the expected issue, geography and measure positions. The presentation owner maps the resulting observations and qualified gaps to sheets. A missing column cannot shrink the original selection.

### LLD-SBX-A01-001070#R01

Distinguish named dates, a search of a local collection and discovery through an index. Require a nonempty selection. Preserve the bounds, distinct actual survey dates, order, issue policy, availability event and cutoff. For each requested issue record the [selected occurrence](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r01) and status as accepted, missing, ambiguous, failed, unattempted or pending. Keep a discovery failure separate from the ability to read a retained item.

Use an explicit finite list to close only that request. A claim covering the publisher's entire history requires an independent [expected population](../01-Issue-and-revision-selection/05-LLD-SBX-A01-000080-Observation-windows.md#lld-sbx-a01-000080r01) and the evidence of observation for all of it. A search of visible material alone cannot determine what was missing.

### LLD-SBX-A01-001070#R02

**BOUNDED_OPEN.** Use the last requested survey day as the reference for geography and preserve that issue's original row order. Require a supported issue for this role. A failed last issue cannot shift authority to the last successful retrieval. Alternatively accept an explicit ordered set of distinct verified territories. Bind the choice to the request. Changing it needs a revised order.

For every custom entry require the name and role together at least once within accepted material. Resolve the [actual dated identity and perimeter](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) separately for each applicable day. A name crossing two roles in neighboring months cannot settle an absent intervening assignment. Preserve unresolved correspondence and any affected obligation. Custom geography removes the need for a geography issue. It supplies no missing values.

## 2. Establish the ten views

### LLD-SBX-A01-001070#R03

Use the [ten dated positions](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r02) in order for the ten XLSX measure sheets. For each view bind the original date behind each displayed column, selected row and role, measure, source evidence, native unit, applicable method and status. Reconcile requests without columns through the permitted coverage account. Preserve historical fields outside the reference definitions as separately identified evidence. Never fill an inactive role with another native meaning.

Use sheet 4 for all open accounts and sheet 5 for funded accounts. Verify a [funded trend](67-LLD-SBX-A01-001050-Account-populations.md#lld-sbx-a01-001050r04) within sheet 5. Show the accumulation or [monthly basis](69-LLD-SBX-A01-001060-Escrow-releases.md#lld-sbx-a01-001060r01) independently for sheets 9 and 10 on each day. Retain the difference between issue membership, visible dates and periods represented.

## 3. Count positions before displaying totals

### LLD-SBX-A01-001070#R04

For each requested day, sheet and selected row form one expected coordinate. Resolve geography and applicability. Partition the established selection into inapplicable positions, applicable positions and any unresolved membership. Among applicable positions remove only [qualified debt exclusions](65-LLD-SBX-A01-001040-Survey-positions.md#lld-sbx-a01-001040r04). Let R be the remaining required set. Let V be the subset of R with one verified supported number on that exact basis. The gaps are R minus V. Count distinct keys, including genuine zero in V. An unexpected value and a duplicate cannot compensate for another position.

Return per issue and measure the observed presence anywhere, whether the selection has a positive numerical requirement, counts by status and the supported gap locations. A confirmed zero requirement provides no number. A full numerical claim requires all applicable obligations resolved, no unresolved membership, no unexplained conflict and no gap. State zero required separately from positive complete coverage. Preserve sample boundaries and omitted extent on every shortened return.

For D dates and G ordered positions the ten sheets require at most 10 × D × G coordinate classifications on a fixed roster before extra input and alias checks. Bound those checks, native material, rendering and retained evidence separately. Check the product before allocation. On interruption preserve only the verified scope. An unfinished inspection leaves its applicable duties open.

### LLD-SBX-A01-001070#V01

Request July and August. Only July is available. The last requested roster is unresolved. A verified custom set can establish the geography for a limited return, with August still missing. A row known as a district in June and a region in August needs independent July evidence.

### LLD-SBX-A01-001070#V02

For four eligible ordinary regions take debt zero, a blank with nine active contracts, a blank with ten and a dash with three. One is excluded, three required, one reported and two missing. Remove the physical debt column and all four remain required and missing. Select only the earlier valid exclusion and the numerical requirement is zero.

### LLD-SBX-A01-001070#V03

For June 2022 take one national, one district and one regional row. Roles 1, 2, 4, 6, 9 and 10 each require three positions. Role 8 adds only the district. The total is 19. Selecting the region alone requires six. An added weighted rate cannot discharge the simple average.
