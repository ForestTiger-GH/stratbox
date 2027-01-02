# What can remain on a disconnected device?

**A notice supplies an invitation to inspect an event. The device may retain a permitted observation or draft. Neither can establish that a remote decision is still open.**

Proposed architecture for Mobile. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Separate stored drafts, pending submissions, released files, host decisions and notification summaries. The operating system can delay or discard a notification or evict the process. Host work continues on its own terms. A single last-message cache would erase intervening changes and could expose a prior account.

**FIXED.** [Device retention](#arc-sbx-a01-000510) · [Notice and return](#arc-sbx-a01-000520). The [direct bindings](02-Local-holdings-and-notices-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000510

**Device retention.** The device owner retains permitted cache entries, unsent drafts and unresolved transmissions under distinct terms. Scope them by host, workspace, participant and use. Process eviction removes volatile context. It cannot settle an earlier submission.

[Direct dependencies of device retention](02-Local-holdings-and-notices-dependencies.md#arc-sbx-a01-000510)

#### ARC-SBX-A01-000510#P01

[Physical assignment ARC-SBX-A01-000510#M01](../03-Device-layout/01-Android-participation-and-return.md#arc-sbx-a01-000510m01)

**Refresh or revoke.** Order incoming updates against their original context. Suspend mismatched, expired or unconfirmed states. Conceal prior-account holdings before another login. Distinguish a session closure from the disposition of copies already exported.

Read [MV-01](../../../02-What/05-Mobile/02-Offline-and-stale-state/03-Refreshing-a-partial-view.md#1-starting-view) with [Reconciling overlapping updates](../../../03-How/05-Mobile/01-Session-and-refresh/06-Reconciling-overlapping-updates.md) · [Recovering access on a shared or lost phone](../../../03-How/05-Mobile/02-Background-and-resume/02-Recovering-access-on-a-shared-or-lost-phone.md) · [Checking disclosure across views](../../../03-How/05-Mobile/02-Background-and-resume/05-Checking-disclosure-across-views.md).

#### ARC-SBX-A01-000510#P02

[Physical assignment ARC-SBX-A01-000510#M02](../03-Device-layout/01-Android-participation-and-return.md#arc-sbx-a01-000510m02)

**Stage.** Record a local change and identify its base revision. Before transmission retain the original intention and possible contact on the permitted durable route. If that recovery requirement cannot be met, withhold sending and preserve an eligible draft.

Read [MU-01](../../../02-What/05-Mobile/02-Offline-and-stale-state/01-Local-drafts-and-suspension.md#1-before-losing-contact) with [Returning to an unsent or edited draft](../../../03-How/05-Mobile/02-Background-and-resume/08-Returning-to-an-unsent-or-edited-draft.md).

#### ARC-SBX-A01-000510#P03

[Physical assignment ARC-SBX-A01-000510#M03](../03-Device-layout/01-Android-participation-and-return.md#arc-sbx-a01-000510m03)

**Reconcile.** Use the original reference to seek the authorized disposition. Relate late replies to the exact attempt and disclose any remaining uncertainty. A later refusal cannot establish what happened on an earlier attempt.

Read [MA-01](../../../02-What/05-Mobile/02-Offline-and-stale-state/02-Reconciling-an-unanswered-action.md#1-what-happened-before-contact-broke) with [Finding out whether a response was accepted](../../../03-How/05-Mobile/02-Background-and-resume/09-Finding-out-whether-a-response-was-accepted.md).

### ARC-SBX-A01-000520

**Notice and return.** The notice handler owns the information sent to the device's notification surface and the local route back to the event. Delivery and opening have no decision authority. Background execution can be paused or lost while the host continues.

[Direct dependencies of notice and return](02-Local-holdings-and-notices-dependencies.md#arc-sbx-a01-000520)

#### ARC-SBX-A01-000520#P01

[Physical assignment ARC-SBX-A01-000520#M01](../03-Device-layout/01-Android-participation-and-return.md#arc-sbx-a01-000520m01)

**Expose a notice.** Select a permitted summary for the actual audience and device state. Where even the existence of the subject is protected, suppress all revealing signals. Recheck access on opening before showing the underlying event.

Read [MN-01](../../../02-What/05-Mobile/03-Notification-disclosure/01-Notices-before-opening-the-app.md#1-where-will-the-notice-appear) with [Choosing what a notice may reveal](../../../03-How/05-Mobile/02-Background-and-resume/03-Choosing-what-a-notice-may-reveal.md) · [Opening a late notice on Android](../../../03-How/05-Mobile/02-Background-and-resume/04-Opening-a-late-notice-on-Android.md).

#### ARC-SBX-A01-000520#P02

[Physical assignment ARC-SBX-A01-000520#M02](../03-Device-layout/01-Android-participation-and-return.md#arc-sbx-a01-000520m02)

**Reconstruct events.** Compare occurrence order with arrival order. Keep an intervening correction or earlier incident even when a reversal or recovery arrives first. Recover assignment and deadline from the responsible history. A local reminder never extends a deadline.

Read [QN-01](../../../02-What/05-Mobile/03-Notification-disclosure/04-A-correction-after-an-earlier-notice.md#1-what-may-the-device-reveal) with [Following a correction after a reversal](../../../03-How/05-Mobile/02-Background-and-resume/06-Following-a-correction-after-a-reversal.md) · [Reading a recovery notice before the warning](../../../03-How/05-Mobile/02-Background-and-resume/07-Reading-a-recovery-notice-before-the-warning.md) · [Recovering review position and deadline](../../../03-How/05-Mobile/02-Background-and-resume/10-Recovering-review-position-and-deadline.md).

## 3. Failure and recovery test

Deliver a recovery first and its earlier warning later. Reconstruct the event order and outstanding correction. Revoke the grant before opening. Conceal protected content and actions while preserving the original inquiry for a permitted participant. Inspect earlier exported material separately.

## 4. Permitted variation

**BOUNDED_OPEN.** The device owner may choose cache duration and background refresh within the permitted retention and disclosure terms. Offer no protected offline use that depends on a current grant the device cannot establish.
