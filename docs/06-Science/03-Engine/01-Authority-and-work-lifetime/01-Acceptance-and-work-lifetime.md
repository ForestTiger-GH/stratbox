# Acceptance and the lifetime of work

**Silence after submission can fit at least two histories.** A request may have disappeared on the way in, or the responsible party may have taken it on before the reply disappeared on the way out. Both histories leave the requester with silence. Any conclusion based on silence alone must give the same answer in both histories.

The distinction matters when a repeated calculation could also deliver a second copy, replace an earlier result or send a notice twice. The cases below concern the evidence needed to tell those events apart.

## Contents

1. Identify who can establish each event.
2. Separate loss of contact, loss of a worker and cancellation.
3. Reconcile a transfer whose second receipt is missing.
4. Decide what an inquiry can settle before another attempt.

## 1. Responsibility for a particular event

**Acceptance** means that an accountable party has taken responsibility for a specific request under stated terms. A **receipt** is a record supplied as evidence about a named event. Its meaning depends on who issued it, what that party could establish and how the event is tied to this request.

| Key | Claim | Evidence that would support it | Remaining question |
| --- | --- | --- | --- |
| A1 | A request was prepared | Retained terms, intended actor and proposed action | Did it leave the sender? |
| A2 | Work was accepted | The responsible party's record of taking on those terms | Did execution start or finish? |
| A3 | The calculation finished | A result tied to the attempt, inputs and required outputs | Which external changes occurred? |
| A4 | A destination stored a member | Evidence from the responsible destination for that member, attempt and level of storage | Can an entitled reader still retrieve those bytes? |
| A5 | A notice was accepted by a channel | Evidence about that communication under its own identity | Was it delivered, opened or acknowledged by the intended person? |

Even where one party performs several roles, the answers can differ. A completed calculation can have an uncertain delivery. A confirmed delivery can have an unsent notice. A channel can lose its response after dispatch. In the unsent case there has been no dispatch. With a missing reply after dispatch the channel may already have acted.

## 2. Three different interruptions

Suppose a worker has written a first result and is waiting to write a second. If contact with an observer breaks, the worker may continue independently. If the worker itself stops, the first result may survive while the second remains absent. If the observer's departure also sends a stop request, that request competes in time with the second write. The mere fact of departure cannot select among these cases.

An obligation survives a specified failure when a responsible party can still recover what was accepted and account for what remains due. A record can preserve that obligation through worker loss. Continued execution also requires a capable executor, available resources and applicable authority. Conversely, a worker can continue long enough to make a change even if the record needed to explain it is lost.

Consider a cancellation just before an irreversible change and another just after it. Both waits can end as cancelled. In the first history the change may have been prevented. In the second it already occurred. A separate withdrawal, if permitted, would be another event. Where several requests share one computation, even a settled cancellation of one request leaves open the needs of the others.

## 3. Two missing confirmations and one remaining write

A sender transfers three members in order. Each write can succeed separately. The destination records the exact transfer and the member stored. It can later answer an authorized inquiry without repeating the write. The sender pauses on a missing response.

| Key | Event | Members confirmed to the sender | Members stored at the destination |
| --- | --- | --- | --- |
| T1 | The first write is acknowledged | 1 | 1 |
| T2 | The second write takes effect and its reply is lost | 1 | 1, 2 |
| T3 | Inquiry establishes the original second write | 1, 2 | 1, 2 |
| T4 | An authorized executor finishes the original transfer | 1, 2, 3 | 1, 2, 3 |

At T2 the sender lacks evidence for two members. Resending both would repeat one successful write. If the second request had also been lost, the sender's evidence would look identical and two writes would still be needed. T3 distinguishes the histories. Permission to inquire does not by itself permit T4.

The example depends on retaining the initial selection, attempt, destination and trustworthy member records. A fourth member discovered during the pause belongs outside this original transfer. A matching copy placed independently at the destination cannot identify the original writer. Conversely, if the second member changes later, its earlier receipt can remain true while a present read returns different bytes.

## 4. Strength of a recovery inquiry

Start with a way to identify the original request independently of its missing reply. An identifier issued only in that reply is of little help unless the authority can also find the request through another surviving association. The same identifier paired with changed terms creates a conflict. A fresh identifier for the same obligation can also duplicate its effect.

A positive inquiry settles only the event the evidence covers. Suppose an earlier request was accepted and a later request replaced it. Retrieving the first receipt can confirm the past acceptance while leaving the second request unanswered. Evidence of acceptance and permission to disclose that evidence can also change independently. If a local change and its receipt commit together, that receipt may settle the local change. An external write outside that boundary needs evidence from the party able to observe it. Recomputing the value cannot establish the earlier write.

For a **negative** conclusion, ask whether the inquiry covers the right history, the full interval and the relevant effects. A restored copy can omit the end of the history. A complete answer through noon can still precede a delayed request that takes effect at 12:01. Ruling out later execution of the old request requires a further basis before a repeat can be considered safe.

Preserving records and supporting inquiry costs storage and operating effort. If that evidence has expired, a verified historical result may still be useful while the fate of the attempted delivery remains unresolved.

## Related reading

[Check whether several publications could all have preceded withdrawal](09-Publication-after-withdrawal.md)
