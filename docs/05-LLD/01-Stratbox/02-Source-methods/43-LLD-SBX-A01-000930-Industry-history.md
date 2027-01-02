# LLD-SBX-A01-000930 · Industry history and its missing controls

**A complete regional APK history still cannot reproduce the original industry matrix.** This proposed [coverage decision](../../../02-What/01-Stratbox/01-Statistical-objects/05-Industry-loan-aggregates.md#4-result-coverage-and-reuse) reconciles [the industry claim](../../../03-How/01-Stratbox/04-Integration-and-calculation/14-Calculating-agribusiness-and-forestry-aggregates.md) against its own expected population, monthly inputs and retained controls.

[Direct dependencies](44-Industry-history-dependencies.md#lld-sbx-a01-000930) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01) · [R03](#lld-sbx-a01-000930r03). Returns coverage of all requested industry positions and controls.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-000930r01). Supplies the applicable issue and revision for each date.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-000930r02). Checks the consistent grouping basis across the full period.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R03](#lld-sbx-a01-000930r03). Reconciles the application disclosure risk of a combined response.

## Contents

1. Derive the expected positions.
2. Combine months without losing evidence.
3. Reconcile results, controls and absent rows.
4. Reopen after a revision.

## 1. Build the expected population

### LLD-SBX-A01-000930#I01

**FIXED.** The banking interpreter returns an explicit population of native positions, calculated results and supporting controls. The economic book owner decides whether these satisfy a particular regional product. Keep the two obligations separate. A requested coverage check on the publisher's overlapping rows does not authorize adding those rows together.

### LLD-SBX-A01-000930#R01

Freeze the target roster, geographic identity and exclusions, source family, observation dates, native roles, issue selection, permitted evidence, [calculation identity](41-LLD-SBX-A01-000920-Industry-components.md#lld-sbx-a01-000920r02) and extent of the history claimed. Derive the cross-product by issue, actual required geography and applicable measure and denomination. For complete regional APK require all three C08 roles for issuance or all six C07 roles for principal and overdue over the requested geography. For narrower orders preserve the exact scope.

Expand the expected activity positions and [paired controls](41-LLD-SBX-A01-000920-Industry-components.md#lld-sbx-a01-000920r03) before reading results. Count each original position once at its own grain. Record multiple uses separately. For the full 96-row layout a complete regional debt grouping requires 96 × 6 × 5 = 2,880 activity positions before additional controls. The full native debt matrix has 96 × 6 × 26 = 14,976. An issue with a different layout needs a new roster.

## 2. Establish longer periods

### LLD-SBX-A01-000930#R02

For quarterly or annual issuance require [all calendar months](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r01). A C08 issue on 1 January can supply the preceding December when eligible at the requested cutoff. C07 on that same day remains a point. Do not accumulate debt snapshots as issuance.

Resolve the source terms for each month first. Require [qualified monthly inputs](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) with each month's actual [industry definitions](41-LLD-SBX-A01-000920-Industry-components.md#lld-sbx-a01-000920r01) and complete selected grouping. Preserve a documented common correspondence over the full interval. Require the [qualified period return](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r06) for each necessary elementary issuance series. Compute the sum of supported monthly groupings and compare with the grouping on those same period totals. These two evaluations must agree in exact arithmetic. They share inputs and cannot independently verify the source.

For the grouped precision calculation collect signed weights by identical original occurrence, revision and value role under the [common error rule](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r05). The same A cancels for regional APK only after validation on both uses. Keep its membership and revision dependencies. Apply any display rounding to the final result alone. A missing control month cannot be inferred from equal outer totals.

## 3. Account for the gaps

### LLD-SBX-A01-000930#R03

For each expected output list actual selected positions, formula, operand and control roles, source locations, exact unit, result and all supported limitations. Keep absent geography, absent operand, failed control and separate contrary evidence. Require every due position to be uniquely resolved for a complete claim. A missing ruble amount leaves a separately qualified total and foreign result available within rights. Their difference cannot restore a published ruble observation. Independently evaluate [currency coverage](39-LLD-SBX-A01-000910-Currency-components.md#lld-sbx-a01-000910r04) where requested.

**BOUNDED_OPEN.** Use ordered comparison with the expected roster or bounded indexed matching. Require a completed scan and control assessment for a full history. Bound positions, attempts, terms per month, exact arithmetic, mappings, retained evidence and elapsed work. Keep checks for different series distinct. With n due and m received keyed occurrences an ordered merge needs at most n + m advances after sorting, plus the per-position tests. On interruption retain the permitted verified subset and the remaining coverage gap. Examine combined disclosure including subtraction before release.

### LLD-SBX-A01-000930#R04

On reuse recover the original revision, source assignments, complete calculations and all remaining control evidence. Verify current access and intended use. Keep the native matrix claim conditional on its [complete original positions](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r03). Mark calculated columns explicitly. An aggregate cannot allocate unobserved classes or a different territory.

For an amendment traverse [all actual dependent roles](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) including zero-weight controls and eligibility decisions. Reassess the exact changed scope. A supported historical reading remains identified on its earlier basis. Supply the newly qualified evidence to the [regional directory](../07-Delivery-and-reader-evidence/31-LLD-SBX-A01-000570-Regional-directory.md#lld-sbx-a01-000570r02) under its own order. A revised calculation grants no authority to replace any book.

### LLD-SBX-A01-000930#V01

A full requested C08 issue needs 288 regional results across 96 rows. Remove all three roles of one territory. All 285 remaining results can pass and the issue remains incomplete. The five activities for a complete issue cover 1,440 native positions. Claiming the entire matrix leaves another 6,048 to prove.

### LLD-SBX-A01-000930#V02

Three months have B, F, M and W equal to 100, 30, 10 and 20 each. All initially have A = 70. Both quarterly APK totals are 480. Amend only the middle A to 101. If the four other terms retain independent support, the limited result stays 480. The revised regional result is disputed because one month fails, even though the quarterly A of 241 remains below B of 300.
