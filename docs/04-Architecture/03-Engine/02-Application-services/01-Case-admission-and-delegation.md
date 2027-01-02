# Who can commit a request on a participant's behalf?

**Acceptance is an application decision about one intention. Delegated exploration and background watches can create new work only within the scope of their own terms.**

Proposed architecture for Engine. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

The host retains the origin, workspace, participants, pending questions and outstanding effects. Admission creates an obligation before execution is visible. An investigation can ask a user for a missing fact. A watch can propose a visit. Neither observation silently enlarges the grant. A queue-only acceptance would lose the answer to an inquiry after the worker leaves.

**FIXED.** [Request authority](#arc-sbx-a01-000360) · [Investigation controller](#arc-sbx-a01-000370) · [Watch coordinator](#arc-sbx-a01-000380). The [direct bindings](02-Case-admission-and-delegation-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000360

**Request authority.** The request authority owns the single disposition of each application intention and the references binding a conversation to its work. A submission can be accepted before dispatch. The authority must be able to account for every acceptance that survives a client departure.

[Direct dependencies of request authority](02-Case-admission-and-delegation-dependencies.md#arc-sbx-a01-000360)

#### ARC-SBX-A01-000360#P01

[Physical assignment ARC-SBX-A01-000360#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000360m01)

**Admit.** Receive an identifiable intention, origin, current mandate, reviewed terms, answer limits and protection period. Establish one acceptance, refusal or known pending disposition. Persist an acceptance with the corresponding dispatch obligation before confirming it in a durable profile.

Read [EA-03](../../../02-What/03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#2-when-application-work-begins) with [Accepting work in a chat](../../../03-How/03-Engine/03-Submission-and-supervision/01-Accepting-work-in-a-chat.md).

#### ARC-SBX-A01-000360#P02

[Physical assignment ARC-SBX-A01-000360#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000360m02)

**Inquire.** Resolve the original intention and terms across attempts. Return the decision, supported observation interval, outstanding work and result references to the permitted extent. A negative answer is bounded by the history it covers. Inspection performs no submission.

Read [EA-06](../../../02-What/03-Engine/01-Execution-profiles/01-Application-work-and-host-authority.md#3-which-answer-survives) with [Recovering an unanswered submission](../../../03-How/03-Engine/04-Outcome-recovery/01-Recovering-an-unanswered-submission.md).

#### ARC-SBX-A01-000360#P03

[Physical assignment ARC-SBX-A01-000360#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000360m03)

**Resume a case.** Restore the exact question, authorized history, unread boundary, pending assignments and evidence references. A personal cursor is independent of task state. Compare intervening changes. Require the exposure decision for this receiving audience, including earlier disclosures on other devices, before releasing the resumed view.

Read [HC-01](../../../02-What/03-Engine/04-Continuity-and-retention/09-Continuing-a-question-on-another-client.md#1-the-unfinished-question) with [Resuming one question on another client](../../../03-How/03-Engine/04-Outcome-recovery/02-Resuming-one-question-on-another-client.md) · [Finding unread work after a return](../../../03-How/03-Engine/04-Outcome-recovery/05-Finding-unread-work-after-a-return.md).

#### ARC-SBX-A01-000360#P04

[Physical assignment ARC-SBX-A01-000360#M04](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000360m04)

**Close intake for an intention.** Under a separate authorized act, order exclusion of a later acceptance against any acceptance already in force. Preserve the earlier obligation if admission won.

### ARC-SBX-A01-000370

**Investigation controller.** The investigation controller holds the allowed scope of an assisted inquiry. Keep the agreed objective, discretionary steps, selected evidence and remaining costs in the case. A suggestion carries no mandate by itself.

[Direct dependencies of investigation controller](02-Case-admission-and-delegation-dependencies.md#arc-sbx-a01-000370)

#### ARC-SBX-A01-000370#P01

[Physical assignment ARC-SBX-A01-000370#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000370m01)

**Bind discretion.** Require a permitted objective, visible limits, allowed observations, consequences and stop conditions. Separate reading, calculation, saving and publication. Hold actions outside the grant for a fresh decision.

Read [BH-01](../../../02-What/03-Engine/02-Participant-authority/06-Discretion-during-an-investigation.md#1-which-job-did-the-analyst-give-the-assistant) with [Granting discretion for an investigation](../../../03-How/03-Engine/02-Web-access-and-sessions/05-Granting-discretion-for-an-investigation.md).

#### ARC-SBX-A01-000370#P02

[Physical assignment ARC-SBX-A01-000370#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000370m02)

**Request input.** Bind a missing fact or choice to its exact question, authorized respondent and revision. Resume only the branch the response supports. A response about a date cannot by itself authorize a delivery.

Read [AN-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/04-Requests-for-additional-input.md#1-the-pending-subject) with [Resolving an open input](../../../03-How/03-Engine/03-Submission-and-supervision/03-Resolving-an-open-input.md).

#### ARC-SBX-A01-000370#P03

[Physical assignment ARC-SBX-A01-000370#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000370m03)

**Close or derive.** Stop further discretionary work and account for already admitted tasks separately. Recover decisions and assumptions before proposing a reusable procedure. Examples support only the established branches. A future use needs its own authority.

Read [BN-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/18-Ending-an-assisted-investigation.md#1-what-is-the-remaining-allowance) with [Closing an assisted investigation while work remains active](../../../03-How/03-Engine/03-Submission-and-supervision/11-Ending-an-assisted-investigation.md) · [Deriving a reusable procedure from a case](../../../03-How/03-Engine/03-Submission-and-supervision/12-Deriving-a-reusable-procedure-from-a-case.md).

### ARC-SBX-A01-000380

**Watch coordinator.** The watch coordinator owns the schedule, time basis, expected observation windows and remaining coverage. A successful visit, observed source change and delivered notice are three independently attributable events. Keep per-subscriber obligations separate from shared visits.

[Direct dependencies of watch coordinator](02-Case-admission-and-delegation-dependencies.md#arc-sbx-a01-000380)

#### ARC-SBX-A01-000380#P01

[Physical assignment ARC-SBX-A01-000380#M01](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000380m01)

**Register or move.** Bind the watch, responsible clock, membership, due windows, handover boundary and supported failure terms. Preserve outstanding visits on transfer. Duplicate registration cannot excuse an uncovered interval.

Read [BA-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/11-Background-activity-and-attention.md#1-independently-controlled-work) with [Reading background activity](../../../03-How/03-Engine/03-Submission-and-supervision/05-Reading-background-activity.md) · [Establishing and moving a watch](../../../03-How/03-Engine/03-Submission-and-supervision/06-Establishing-and-moving-a-watch.md).

#### ARC-SBX-A01-000380#P02

[Physical assignment ARC-SBX-A01-000380#M02](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000380m02)

**Classify a visit.** Compare dispatch, observation and return with the applicable clock and allowed lateness. Record delayed, missed and unobservable intervals. A later successful observation can establish the present state only.

Read [QK-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#1-what-was-promised-by-the-deadline) with [Checking observation deadlines](../../../03-How/03-Engine/03-Submission-and-supervision/07-Checking-observation-deadlines.md) · [Accounting for missed visits](../../../03-How/03-Engine/03-Submission-and-supervision/08-Accounting-for-missed-visits.md).

#### ARC-SBX-A01-000380#P03

[Physical assignment ARC-SBX-A01-000380#M03](../05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000380m03)

**Order follow-up.** Turn an eligible observation into attributed work for each permitted subscriber. Retain the observation if notice delivery fails. Recheck destination and permissions before sending.

## 3. Failure and recovery test

Accept a request, lose its reply and open a second client. Recover the one acceptance even when a question remains unanswered. Repeat with a negative inquiry at 10:02 and possible admission at 10:03. Only an ordered exclusion or applicable repeat protection resolves the gap.

## 4. Permitted variation

**BOUNDED_OPEN.** An operator can choose observation schedules, work limits and inquiry horizons before acceptance. A participant can restrict an assistant to read-only work. Demonstrate refusal beyond that scope and account for missed visits without reconstructing them from a current value.
