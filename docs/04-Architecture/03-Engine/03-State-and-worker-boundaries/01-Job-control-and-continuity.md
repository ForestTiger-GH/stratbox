# What survives loss of a worker or host?

**A worker owns an attempt. The application still owes the accepted job and a usable account of it. Continuity depends on the decision history, recovery authority and evidence outside the worker.**

Proposed architecture for Engine. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Place admissions, grants, exposure reservations and required follow-up in a consistent decision order wherever their conditions interact. The store supplies the order. The responsible application or domain supplies the decision. External services can have already acted before the host resumes. Restoring a queue alone could repeat an effect or lose an accepted obligation.

**FIXED.** [Worker supervisor](#arc-sbx-a01-000390) · [Application continuity store](#arc-sbx-a01-000400). The [direct bindings](02-Job-control-and-continuity-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000390

**Worker supervisor.** The supervisor owns the attempt inventory, worker leases, capacity and outcomes for an accepted undertaking. A worker supplies evidence of execution. A worker cannot replace the original admission or settle another participant's effect by declaring success.

[Direct dependencies of worker supervisor](02-Job-control-and-continuity-dependencies.md#arc-sbx-a01-000390)

#### ARC-SBX-A01-000390#P01

[Physical assignment ARC-SBX-A01-000390#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000390m01)

**Dispatch.** Claim a pending obligation under the active authority. Check capacity, cost, deadline, dependencies and mandate. Bind the execution attempt to the request before release to a worker. Count genuinely independent evaluations and reused results separately.

Read [JQ-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/05-Queued-work-runs-and-attempts.md#1-what-is-counted) with [Dispatching and rescheduling work](../../../03-How/03-Engine/03-Submission-and-supervision/02-Dispatching-and-rescheduling-work.md) · [Counting independent evaluations](../../../03-How/03-Engine/03-Submission-and-supervision/09-Counting-independent-evaluations.md).

#### ARC-SBX-A01-000390#P02

[Physical assignment ARC-SBX-A01-000390#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000390m02)

**Stop and settle.** At the effective boundary check the current participant, target and power to withdraw. Order the decision against completion and outstanding commitments. A view can detach without cancelling a job. Preserve every unresolved effect for inquiry and shared work still owed elsewhere.

Read [WD-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/09-Withdrawal-and-remaining-obligations.md#1-scope-of-the-request) with [Withdrawing work and settling results](../../../03-How/03-Engine/03-Submission-and-supervision/04-Withdrawing-work-and-settling-results.md) · [Closing a view during a calculation](../../../03-How/03-Engine/03-Submission-and-supervision/10-Closing-a-view-during-a-calculation.md).

#### ARC-SBX-A01-000390#P03

[Physical assignment ARC-SBX-A01-000390#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000390m03)

**Contain blocked work.** For a report or conversion, retain the first blocked prerequisite, safe partial evidence, available capacity and authority to resume. Never turn progress on an earlier attempt into acceptance of a changed result.

Read [SJ-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/15-A-report-waiting-for-a-resource.md#1-which-choice-did-the-host-accept) with [Handling a report blocked before release](../../../03-How/03-Engine/03-Submission-and-supervision/13-Handling-a-report-blocked-before-release.md) · [Resuming a conversion within its limits](../../../03-How/03-Engine/03-Submission-and-supervision/14-Resuming-a-conversion-within-its-limits.md).

#### ARC-SBX-A01-000390#P04

[Physical assignment ARC-SBX-A01-000390#M04](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000390m04)

**Return an outcome.** Accept only an attributable report from the current attempt or a recognized earlier obligation. Retain evidence of late effects. Publish completion of the application job separately from analytical qualification, issue and delivery.

### ARC-SBX-A01-000400

**Application continuity store.** The store supplies ordered durable changes and consistent recovery for application-owned state. A named authority interprets each change. Retain the policy basis, attempt references, result addresses and evidence lifetimes needed for the promised inquiry. Domain content can have a different custodian.

[Direct dependencies of application continuity store](02-Job-control-and-continuity-dependencies.md#arc-sbx-a01-000400)

#### ARC-SBX-A01-000400#P01

[Physical assignment ARC-SBX-A01-000400#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000400m01)

**Order a change.** Compare the expected state, current authority, grant and any affected reservations at the same effective boundary. Record the decision, predecessor and required follow-up atomically. Return its existing disposition for an admissible repeat. A store incapable of that boundary cannot host the operation.

#### ARC-SBX-A01-000400#P02

[Physical assignment ARC-SBX-A01-000400#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000400m02)

**Restore or transfer.** Recover an isolated consistent decision interval under an operator's explicit recovery authority. Keep missing prerequisites visible. Establish exclusion of old actors before enabling conflicting work. Verify the current grant for each subsequent inspection, disclosure, continuation or new admission separately. An isolated restore alone permits none of them.

Read [RR-01](../../../02-What/03-Engine/04-Continuity-and-retention/04-Interruption-and-restored-history.md#1-the-recovery-promise) with [Restoring and transferring authority](../../../03-How/03-Engine/04-Outcome-recovery/03-Restoring-and-transferring-authority.md) · [Resuming work after a shared failure](../../../03-How/03-Engine/04-Outcome-recovery/04-Resuming-work-after-a-shared-failure.md).

#### ARC-SBX-A01-000400#P03

[Physical assignment ARC-SBX-A01-000400#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000400m03)

**Read or import history.** Return the authorized prefix, gaps and evidence still available. Keep imported personal history distinct from effective decisions. A copy can explain a case without becoming its deciding history. The storage operation is internal. It conveys no right to expose a recovered record to the person requesting a view.

Read [KT-06](../../../02-What/03-Engine/04-Continuity-and-retention/02-Retained-answers-and-file-custody.md#3-from-host-to-participant) with [Taking a copy and importing history](../../../03-How/03-Engine/04-Outcome-recovery/06-Taking-a-copy-and-importing-history.md).

#### ARC-SBX-A01-000400#P04

[Physical assignment ARC-SBX-A01-000400#M04](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000400m04)

**Retire.** Close new admissions in order, establish the custodian for each surviving obligation and retain the actual inquiry horizon. A lost historical interval stays explicit even after a successful service transfer.

Read [EX-01](../../../02-What/03-Engine/04-Continuity-and-retention/06-Expiry-correction-and-retirement.md#1-different-end-conditions) with [Retiring a service with outstanding obligations](../../../03-How/03-Engine/04-Outcome-recovery/07-Retiring-a-service-with-outstanding-obligations.md).

## 3. Failure and recovery test

Recover an acceptance without a dispatch. Restore dispatch responsibility. Recover a dispatch without its final receipt. Investigate the actual attempt before a consequential repeat. Block a returning writer at the effective destination. Preserve the earlier interval for inquiry even if that block succeeds.

## 4. Permitted variation

**BOUNDED_OPEN.** Placement and storage technology can vary if the chosen operator demonstrates the promised recovery point, usable recovery time and capacity at the relevant failure boundary. A profile unable to protect a durable admission must withhold it before acceptance.
