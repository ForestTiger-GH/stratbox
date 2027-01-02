# LLD-SBX-A01-002770 · Inspection, new work and late returns

**Focusing a number should leave the calculation queue unchanged.** This proposed [inspection boundary](../../../02-What/01-Stratbox/05-Product-and-release-obligations/22-Showing-context-for-a-number.md#3-which-actions-request-new-work) distinguishes [reading a prepared explanation](../../../03-How/01-Stratbox/06-Edition-and-delivery/26-Presenting-context-for-a-number.md) from retrieving more evidence, acquiring inputs or starting another analysis.

[Direct dependencies](88-Inspection-intent-dependencies.md#lld-sbx-a01-002770) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m03) · [R01](#lld-sbx-a01-002770r01). Determines what can be shown as prepared context without starting analysis.
- Contributes [ARC-SBX-A01-000450#M01](../../../04-Architecture/04-Desktop/04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000450m01) · [R01](#lld-sbx-a01-002770r01). Protects Windows focus and the selected analytical question.
- Contributes [ARC-SBX-A01-000360#M01](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000360m01) · [R02](#lld-sbx-a01-002770r02). Admits a new hosted intention only under its specific terms.
- Contributes [ARC-SBX-A01-000360#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000360m02) · [R02](#lld-sbx-a01-002770r02). Inquires about the earlier order and unresolved work.
- Contributes [ARC-SBX-A01-000010#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m03) · [R02](#lld-sbx-a01-002770r02). Resolves direct work against the original invocation.
- Contributes [ARC-SBX-A01-000450#M02](../../../04-Architecture/04-Desktop/04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000450m02) · [R03](#lld-sbx-a01-002770r03). Matches Windows responses to the active selection at presentation.
- Contributes [ARC-SBX-A01-000430#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000430m02) · [R03](#lld-sbx-a01-002770r03). Applies the current workspace and question checks to a browser return.
- Contributes [ARC-SBX-A01-000410#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000410m02) · [R04](#lld-sbx-a01-002770r04). Revalidates authority before further use after interruption.

## Contents

1. Bind the reader's selection.
2. Separate inspection from work.
3. Order returns against changes of view.
4. Race a revised question against an old return.

## 1. Bind the reader's selection

### LLD-SBX-A01-002770#I01

**FIXED.** The comparison owner limits the action to the intended reading. The active surface owns focus and view state. The request authority alone admits new hosted work. A restored preview, an accepted command and a completed calculation have separate evidence.

### LLD-SBX-A01-002770#R01

Bind an active selection by principal and capacity, workspace, case, view instance and increasing local selection generation, result and version, coordinate, period, measurement, treatment and active issue. Capture a return reference to the original reading. Reusing the same visible label or row number does not restore an earlier generation.

On focus, hover, keyboard traversal or equivalent navigation inspect only the already prepared permitted material for that selection. Verify current access and freshness immediately before display. If missing, expired or obsolete, present only a supported status and available actions. Do not fetch raw inputs, refresh an analysis, dispatch a search or fit a model to populate a preview.

## 2. Separate inspection from work

### LLD-SBX-A01-002770#R02

Identify the distinct operation on explicit user action. A retained evidence inquiry names the exact answer or prior intention. Additional acquisition, a changed basis, new calculation or requested analysis requires its own effective terms and authorization. Show changed periods, units, adjustments, operands and costs before a consequential submission. A scheduled comparison relies on an existing mandate covering that occurrence.

A hosted work intention receives a stable order identity independent of the view generation. An unanswered submission requires inquiry on that same intention. A direct library operation returns within its invocation and cannot promise a durable host job. Returning from a detail view makes neither a further order nor a change to an earlier saved selection.

## 3. Order returns against changes of view

### LLD-SBX-A01-002770#R03

Bind every return to its originating question, revision and requesting context. The surface serializes the final comparison of that binding and selection generation with actual presentation. On a match, apply the supported state including pending, partial, failed, withdrawn, superseded or complete. On a mismatch leave the current reading unchanged. Retain the old outcome in its actual history where permitted. Reject a result from another workspace even if its coordinate and generation collide.

Keep a pending return separate from a cancelled request and a verified stop. Closing a view may only detach its consumer. On the way back restore the original coordinate and context if still eligible. Otherwise show a qualified stale or unavailable state without repositioning to the newest result.

### LLD-SBX-A01-002770#R04

**BOUNDED_OPEN.** Use a local evidence panel or a separately requested hosted reading. Limit retained previews, pending returns and refresh lifetime. On interruption recover the original intention and any newer selection before accepting a return. A narrowed mandate takes effect even for cached material. Resume only on current authority. Never substitute automatic re-execution for uncertain delivery.

## 4. Race a revised question against an old return

### LLD-SBX-A01-002770#V01

Select A, then B, then A again while an old answer for the first A is delayed. All three visits have different generations. The old reply cannot fill the last selection merely because the same point is highlighted.

### LLD-SBX-A01-002770#V02

A missing preview is focused fifty times. There are zero new acquisition or calculation orders. A separately authorized refit may create one. A timeout and renewed inspection of that intention alone create no second admitted refit.
