# Where do approval, issue and delivery take effect?

**Only the review authority closes an assigned position. The issue register designates an approved version. The circulation manager reconciles the copies authorized to leave. All three remain identifiable after a lost reply.**

Proposed architecture for Forecast. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

A contact service locates a person. The review owner establishes the active holder, required advice and actual proposition. In a shared setting the application supplies an effective decision order and checks current powers. A local collection can supply an equivalent order within a narrower authority. Counting mail receipts as votes would allow one person or one repeat to fill several positions.

**FIXED.** [Review authority](#arc-sbx-a01-000320) · [Forecast issue register](#arc-sbx-a01-000330) · [Circulation manager](#arc-sbx-a01-000340). The [direct bindings](02-Revision-review-and-distribution-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000320

**Review authority.** The review authority decides what a response means and whether it settles a position. It can run with a local durable collection or with an application-supplied ordering service. Only one effective decision history governs a given assignment. Transport, contact discovery and authentication supply evidence to this decision.

[Direct dependencies of review authority](02-Revision-review-and-distribution-dependencies.md#arc-sbx-a01-000320)

#### ARC-SBX-A01-000320#P01

[Physical assignment ARC-SBX-A01-000320#M01](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000320m01)

**Open and assign.** Fix the question, subject, revision, representation, permitted evidence, participants, deadlines and requested effect. Resolve verified contacts, scope assisted drafts and keep discussion separate from binding acts. Permit advice on forecasts without actuals where the question allows it.

Read [QR-01](../../../02-What/02-Forecast/03-Review-and-decision-rights/01-What-is-being-requested.md#1-what-can-the-sender-ask) with [Opening a forecast review](../../../03-How/02-Forecast/03-Discussion-and-approval/01-Opening-a-forecast-review.md) · [Assigning positions to contacts](../../../03-How/02-Forecast/03-Discussion-and-approval/02-Assigning-positions-to-contacts.md) · [Fixing the question and the reviewed copy](../../../03-How/02-Forecast/03-Discussion-and-approval/03-Fixing-the-question-and-the-reviewed-copy.md) · [Checking the presentation approved for use](../../../03-How/02-Forecast/03-Discussion-and-approval/04-Checking-the-presentation-approved-for-use.md) · [Resolving a question in discussion](../../../03-How/02-Forecast/03-Discussion-and-approval/05-Resolving-a-question-in-discussion.md) · [Using assisted drafts in a review](../../../03-How/02-Forecast/03-Discussion-and-approval/06-Using-assisted-drafts-in-a-review.md) · [Reviewing a forecast without current actuals](../../../03-How/02-Forecast/03-Discussion-and-approval/07-Reviewing-a-forecast-without-current-actuals.md).

#### ARC-SBX-A01-000320#P02

[Physical assignment ARC-SBX-A01-000320#M02](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000320m02)

**Delegate.** Order required opinions, advice, joint participation and transfer of the deciding position. Record the effective holder and what earlier assignees still owe. Prevent one mandatory place from being filled twice by the same repeated answer.

Read [AD-01](../../../02-What/02-Forecast/03-Review-and-decision-rights/05-Assigning-advice-and-retaining-the-decision.md#1-what-can-the-manager-assign) with [Assigning sections for advice](../../../03-How/02-Forecast/03-Discussion-and-approval/08-Assigning-sections-for-advice.md) · [Checking the order of required opinions](../../../03-How/02-Forecast/03-Discussion-and-approval/09-Checking-the-order-of-required-opinions.md) · [Verifying a joint set of advisers](../../../03-How/02-Forecast/03-Discussion-and-approval/10-Verifying-a-joint-set-of-advisers.md) · [Transferring an open decision](../../../03-How/02-Forecast/03-Discussion-and-approval/11-Transferring-an-open-decision.md).

#### ARC-SBX-A01-000320#P03

[Physical assignment ARC-SBX-A01-000320#M03](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000320m03)

**Decide.** Compare the exact act, current grant, appointment, time, evidence, prior disposition and competing responses at acceptance. Record the answer and changed standing together. Preserve uncertainty on an offline attempt. Issue the joint conclusion only after required participation and conditions hold.

Read [RN-01](../../../02-What/02-Forecast/03-Review-and-decision-rights/09-Repeated-and-competing-answers.md#1-what-is-being-repeated) with [Reconciling repeated and competing answers](../../../03-How/02-Forecast/03-Discussion-and-approval/12-Reconciling-repeated-and-competing-answers.md) · [Resuming an offline review](../../../03-How/02-Forecast/03-Discussion-and-approval/13-Resuming-an-offline-review.md) · [Counting participation and support](../../../03-How/02-Forecast/03-Discussion-and-approval/14-Counting-participation-and-support.md) · [Resolving review deadlines](../../../03-How/02-Forecast/03-Discussion-and-approval/15-Resolving-review-deadlines.md) · [Deciding on the combined forecast](../../../03-How/02-Forecast/03-Discussion-and-approval/16-Deciding-on-the-combined-forecast.md) · [From a limited reply to a released forecast](../../../03-How/02-Forecast/03-Discussion-and-approval/18-From-a-limited-reply-to-a-released-forecast.md).

#### ARC-SBX-A01-000320#P04

[Physical assignment ARC-SBX-A01-000320#M04](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000320m04)

**Require a decision history.** Require one effective order for the position, current grant and reviewed identity, atomic decision with evidence and supported inquiry by original act. A standalone collection supplies this locally. A shared application must bind the same conditions at its effective decision.

### ARC-SBX-A01-000330

**Forecast issue register.** The issue register designates which agreed copy is effective for a purpose. It owns the issue chain and retained standing of earlier decisions. Designation is separate from availability to a recipient. A workbook awaiting release remains a candidate.

[Direct dependencies of forecast issue register](02-Revision-review-and-distribution-dependencies.md#arc-sbx-a01-000330)

#### ARC-SBX-A01-000330#P01

[Physical assignment ARC-SBX-A01-000330#M01](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000330m01)

**Designate or withdraw.** Check the issuing authority, approved body and note, scope, effective time, predecessor and unresolved conditions. Order the designation and record its inquiry answer together. A lost reply cannot justify a parallel successor.

Read [IA-01](../../../02-What/02-Forecast/03-Review-and-decision-rights/14-Permission-to-issue-and-distribute.md#1-who-can-issue-the-forecast) with [Checking issue and distribution rights](../../../03-How/02-Forecast/03-Discussion-and-approval/17-Checking-issue-and-distribution-rights.md) · [Issuing the agreed forecast](../../../03-How/02-Forecast/04-Handoff-and-reopening/03-Issuing-the-agreed-forecast.md).

#### ARC-SBX-A01-000330#P02

[Physical assignment ARC-SBX-A01-000330#M02](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000330m02)

**Start another round.** Select the actual starting version and comparison baseline. Reconcile competing drafts and carry eligible entries with explicit lineage. A repeated amount cannot inherit a prior appointment or agreement.

Read [OR-01](../../../02-What/02-Forecast/04-Revision-continuity/01-Starting-the-next-round.md#1-why-start-again) with [Opening the next forecast round](../../../03-How/02-Forecast/04-Handoff-and-reopening/10-Opening-the-next-forecast-round.md) · [Carrying selected work into a new round](../../../03-How/02-Forecast/04-Handoff-and-reopening/11-Carrying-selected-work-into-a-new-round.md) · [Reconciling competing drafts](../../../03-How/02-Forecast/04-Handoff-and-reopening/12-Reconciling-competing-drafts.md).

#### ARC-SBX-A01-000330#P03

[Physical assignment ARC-SBX-A01-000330#M03](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000330m03)

**Recover standing.** Locate the earlier issue, later changes of standing and outstanding work for the permitted participant. Reopen the original assignment even when the current round displays the same figure.

Read [IH-01](../../../02-What/02-Forecast/04-Revision-continuity/04-Reopening-an-issue-and-its-history.md#1-which-object-was-reopened) with [Recovering an earlier issue and its use](../../../03-How/02-Forecast/04-Handoff-and-reopening/13-Recovering-an-earlier-issue-and-its-use.md) · [Returning to outstanding forecast decisions across devices](../../../03-How/02-Forecast/04-Handoff-and-reopening/14-Returning-to-outstanding-work.md).

### ARC-SBX-A01-000340

**Circulation manager.** The circulation manager owns who may receive which representation, the task of sending it and the account of known or possible exposure. The chosen channel decides its own acceptance. One issue can support multiple mailings with different grants.

[Direct dependencies of circulation manager](02-Revision-review-and-distribution-dependencies.md#arc-sbx-a01-000340)

#### ARC-SBX-A01-000340#P01

[Physical assignment ARC-SBX-A01-000340#M01](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000340m01)

**Authorize copies.** Resolve actual recipients and destinations, overlaps, current permission and required parts of the issue. Verify the material exposed by each copy. An incomplete roster requires authority for proceeding with a subset. In independent use, the local authority must also account for combined disclosure or decline distribution. A list prepared earlier is insufficient at send time.

Read [AU-01](../../../02-What/02-Forecast/04-Revision-continuity/07-Choosing-the-audience.md#1-who-was-meant-to-receive-the-issue) with [Resolving the authorized audience](../../../03-How/02-Forecast/04-Handoff-and-reopening/04-Resolving-the-authorized-audience.md) · [Preparing a copy for each audience](../../../03-How/02-Forecast/04-Handoff-and-reopening/05-Preparing-a-copy-for-each-audience.md).

#### ARC-SBX-A01-000340#P02

[Physical assignment ARC-SBX-A01-000340#M02](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000340m02)

**Submit and reconcile.** For every submission, including internal repeats, check the exact issue, allowed copy, sender, live destination, grant, cost and deadline at their governing events. A changed destination invalidates earlier preparation. Record possible contact before dispatch. Recover each original submission and consequence. Draft creation and successful submission are distinct outcomes.

Read [BS-01](../../../02-What/02-Forecast/04-Revision-continuity/09-Bulk-email-and-other-delivery-routes.md#1-which-route-fits-the-use) with [Arranging a bulk mailing](../../../03-How/02-Forecast/04-Handoff-and-reopening/06-Arranging-a-bulk-mailing.md) · [Reconciling an interrupted mailing by destination and attempt](../../../03-How/02-Forecast/04-Handoff-and-reopening/07-Reconciling-an-interrupted-mailing.md).

#### ARC-SBX-A01-000340#P03

[Physical assignment ARC-SBX-A01-000340#M03](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000340m03)

**Stop or correct.** Stop further submissions at the applicable boundary, retain possible exposures and address corrections to the affected audience. A revoked grant can block a further mailing while investigation remains permitted.

Read [WX-01](../../../02-What/02-Forecast/04-Revision-continuity/11-Withdrawal-and-possible-exposure.md#1-what-was-withdrawn) with [Stopping distribution and bounding exposure](../../../03-How/02-Forecast/04-Handoff-and-reopening/08-Stopping-distribution-and-bounding-exposure.md) · [Correcting an earlier distribution](../../../03-How/02-Forecast/04-Handoff-and-reopening/09-Correcting-an-earlier-distribution.md).

## 3. Failure and recovery test

Let two reviewers act on 117, replace the proposed Central figure by 115, then deliver one old answer twice. Recover its original disposition once. Leave 115 open. After a later valid issue let one mailing destination time out. Preserve the issue and the outstanding destination separately.

## 4. Permitted variation

**BOUNDED_OPEN.** The review organizer may choose an authorized advisory structure, approval rule and channel before reliance. Check actual independent participation, scope of representation, identity and permitted distribution against those terms. A change of question reopens affected decisions.
