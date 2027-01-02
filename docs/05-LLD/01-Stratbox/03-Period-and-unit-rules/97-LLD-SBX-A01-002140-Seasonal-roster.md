# LLD-SBX-A01-002140 · Expected seasonal history and missing closes

**A history containing every submitted value can still lack the required last month.** This proposed [series decision](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#1-which-observations-belong) constructs [an independent calendar and economic inventory](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/25-Qualifying-history-for-seasonal-adjustment.md) before counting cycles or ordering an estimate.

[Direct dependencies](98-Seasonal-roster-dependencies.md#lld-sbx-a01-002140) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R03](#lld-sbx-a01-002140r03). Establishes every required measurement position and unexamined gap.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002140r01). Qualifies the economic roles of the intended source series.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-002140r02). Resolves the eligible increments of cumulative period reports.

## Contents

1. Identify every intended series.
2. Establish the initial flow profile.
3. Match actual periods to required closes.
4. Distinguish correction from imputation.

## 1. Establish the fit inventory

### LLD-SBX-A01-002140#I01

**FIXED.** The seasonal analysis owner establishes the expected series and dates before seeing successful returns. An adjustment fits one identified economic history at a time. Different members, a separately measured headline and an aggregate of adjusted components have separate obligations.

### LLD-SBX-A01-002140#R01

Freeze the target output, role of each series, scope, classification, members, valuation, frequency, treatment, unit, release basis and information end. Use the [expected membership rule](37-LLD-SBX-A01-001710-Panel-roster.md#lld-sbx-a01-001710r02) at each position. Resolve additions, removals and changed classifications on their effective dates. Include any separately required total, control, uncategorized amount and weight. Keep a direct target and all required component targets in the account even if different methods will apply.

For every intended fit distinguish visible periods, estimation span, actual earlier support for deriving a period, review window, auxiliary extensions and excluded positions. Additional support can be required outside the selected chart or table. A contribution to a derived input has its own date and evidence even if it is outside the fit.

## 2. Establish the applicable series profile

### LLD-SBX-A01-002140#R02

This first profile accepts regular calendar-month or calendar-quarter period flows on compatible measurement terms. Recover a period amount from cumulative positions only under the [applicable interval and reset decision](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r02). Preserve required monthly support for a quarter where the underlying method demands it. A moving three-month sum ending each month cannot serve as separate successive calendar quarters. Resolve original measurement intervals, units and any previously removed effects before treating the positions as one series.

Route stocks, shares, rates and indices to separately qualified profiles. An annual, weekly, daily or irregular history falls outside this profile. Preserve the actual observations for other supported questions. A reclassification as a flow based only on equal spacing is inadmissible.

## 3. Establish and compare the calendar

### LLD-SBX-A01-002140#R03

For each series generate the first through last required period inclusive by [calendar ordinal](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02). Require a specified first period no later than the last. For ordinals s through t expect t − s + 1 distinct positions. Set aside authorized earlier and later auxiliary terms by role. Normalize original labels to actual measurement periods with the applicable [closing rule](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01). Preserve native order, issue, label and occurrence. Sort by effective ordinal while retaining those associations.

Compare expected with supplied both ways. Require one qualified value at each intended close and a strictly increasing final sequence. Detect an extra period, a duplicate, two labels for the same close, an absent member, a missing end, a withheld amount or a disputed role separately. An authorized duplicate resolution must retain its grounds and the original alternatives. Never assign new consecutive dates by the surviving row numbers.

### LLD-SBX-A01-002140#R04

**BOUNDED_OPEN.** Under the initial complete-history decision hold the requested fit for every unresolved position. A separately admissible gap estimate must retain a mask, reason, actual supporting positions, procedure, uncertainty, applicable permissions and effect on each dependent result. Keep it separate from an observed value, including at a boundary. A corrected original must be requalified on its own revision.

Bound expected positions before expansion. With m supplied and n expected positions, allow sorting work of order m log(m + 1) and a merge linear in m + n. Account for each unresolved or uninspected series on interruption. Revisit affected roles when a later row or definition changes.

## 4. Test apparent completeness

### LLD-SBX-A01-002140#V01

From 82 expected months remove position 51. A sequence relabelled from its first date misplaces the remaining 31 months. Remove position 82 instead. There is no shifted value, but the same 81 rows still fail the end requirement.

### LLD-SBX-A01-002140#V02

Present June twice, once as the month and once as its closing date, and omit July. The original count can match the request. The normalized match exposes both an extra June occurrence and the missing July.
