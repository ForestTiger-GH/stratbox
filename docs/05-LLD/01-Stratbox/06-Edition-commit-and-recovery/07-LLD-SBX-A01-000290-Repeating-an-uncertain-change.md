# LLD-SBX-A01-000290 · Repeating an uncertain change

**Repeat an uncertain change only when every protected consequence is covered.** An agreement that admits one copy can still allow a second charge. An empty destination at inspection can still receive yesterday's delayed write.

This proposed settlement decision applies the [write contract](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#1-which-value-will-be-saved) and [reconciliation procedure](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/14-Reconciling-an-uncertain-write.md) to a local change, a named delivery and a change made through one or more services. The same test applies to a retry inside a provider.

[Direct dependencies](08-Repeating-an-uncertain-change-dependencies.md#lld-sbx-a01-000290) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000220#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m03) · [R04](#lld-sbx-a01-000290r04). Decides whether the entire intended change may be repeated under its original consequence terms and present rights.
- Contributes [ARC-SBX-A01-000550#M01](../../../04-Architecture/06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000550m01) · [R02](#lld-sbx-a01-000290r02). Records actual contact and protected effects on a service-backed attempt.
- Contributes [ARC-SBX-A01-000550#M02](../../../04-Architecture/06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000550m02) · [R03](#lld-sbx-a01-000290r03). Obtains attributable evidence from the original history under a separate inquiry mandate.
- Contributes [ARC-SBX-A01-000570#M04](../../../04-Architecture/06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000570m04) · [R04](#lld-sbx-a01-000290r04). Establishes which earlier consequences can be closed after a change of supplier.

## Contents

1. Decide exactly what the writer may change.
2. Place the boundary between preparation and contact.
3. Reconcile history and possible later action.
4. Distinguish a repeat from a new change.
5. Check the boundary with competing attempts.

## 1. Name the unit

### LLD-SBX-A01-000290#I01

**FIXED.** The release authority owns the intended outcome and its accounting. The destination owns the actual change. A participant reporting contact owns evidence of that contact. Only the deciding authority for a consequence can settle it or establish a protection effective against every competing writer.

### LLD-SBX-A01-000290#R01

Freeze an intention identifier with the issuing authority, principal, purpose, exact occurrence, stage, qualified content and version, representation, destination identity, audience, required predecessor, validity, policy and protection term. List each possible consequence with its decision owner, counting unit, condition and required, permitted or forbidden status. Include costs, notices, copies, retention, visibility, replacement and deletion wherever possible. Reject a plan that can cause a forbidden effect. Shrinking the return does not change this list.

For each required unit identify the observable event. Distinguish submission, durable placement, designation of an entire set and receipt by a specific party. A confirmation of one cannot settle another. For an indivisible set require one supported joint visibility decision before starting constituent changes. With separately permitted members preserve each disposition and evaluate completeness against the original roster.

## 2. Open an attempt

### LLD-SBX-A01-000290#R02

Check the effective [reviewed terms](../04-Plan-and-value-lifetime/17-LLD-SBX-A01-000240-Request-review.md#lld-sbx-a01-000240r03), actual destination, action, actor, purpose, audience, content, time and [remaining capacity](../04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r03). For a repeat also require R04. At the change the destination must enforce these conditions and the actual predecessor. Require absence for create-only and the authorized version or permitted condition for replacement. A redirected path or intervening occupant reopens the decision. A preliminary read cannot enforce the guard. Reject an unsupported guarantee before contact.

Assign a distinct attempt under the unchanged intention. Establish a recoverable inquiry route, evidence owner, contact authority, retention interval, expiry and permitted receipt. Persist the intention, attempt, protection basis and **possible contact** before the first irreversible handoff, including a handoff to a queue able to write. If this account cannot survive the promised failure, withhold that action. A prepared attempt known never to have escaped remains unsent. A crash after recording possible contact can leave uncertainty even if no message was sent.

## 3. Reconstruct the history

### LLD-SBX-A01-000290#R03

Under current inspection authority query each original decision history for the whole interval at risk. Resolve by issuer, intention, exact unit, attempt and consequence. Include internal attempts, old providers and delayed work. Track history coverage, effective order, remaining ability to act, expiry and attribution. Record the evidence before depending on it. A later matching file proves neither this writer nor this delivery.

| Evidence for one consequence | Record |
| --- | --- |
| Attributable confirmation | Occurred, including any established excess |
| Definitive rejection before this consequence with no remaining action | Rejected for that attempt |
| Complete negative history and no remaining ability | Absent for the examined attempts |
| Uncovered interval, unresolved actor or missing answer | Unresolved for that scope |
| Incompatible attributable evidence | Conflict requiring the deciding owner |

Keep a confirmed event even when other attempts remain unresolved. Never infer receipt from placement or absence from timeout. A pure inquiry cannot write on a miss. On interruption retain the established intervals and open remainder. Later observations can extend coverage only within their own evidence terms.

### LLD-SBX-A01-000290#R04

First withhold automatic repetition of an already fulfilled unit. If another obligation remains, specify which action could satisfy that remainder and include every side effect it can cause. Recheck need, permission, binding, predecessor and limits. For each consequence that could exceed the authorized count, require one of the following proofs.

1. For **every** earlier actor establish no prior occurrence and no remaining ability to cause it. Cover from earliest possible handoff through effective exclusion, including work already running. A negative record ending just before exclusion needs proof for the join. Where clock order is uncertain cover the full possible overlap.
2. Establish one enforceable decision covering all earlier and proposed actors, the same intention and consequence and the full interaction interval. It must constrain the total to the authorized count in every arrival order, including after restoration, delay or replacement. The first accepted outcome remains attributable. A reused label without common enforcement is insufficient.

**BOUNDED_OPEN.** The destination may offer either proof for each consequence. Require the complete conjunction at use. Never turn a protected repeat into evidence that the earlier action failed. A known excess or conflicting history requires reconciliation before further change. Sort h evidence intervals per history by effective start and merge only proven contiguous coverage, retaining endpoint inclusion. This takes O(h log(h + 2)) comparisons plus owner inquiries. Bound contacts, waiting, evidence volume and costs. On exhaustion or expiry keep unresolved scope and hold the unproved action.

## 4. Authorize a separate remedy

### LLD-SBX-A01-000290#R05

Distinguish inspection, recording a finding, recovery of material, reversal, correction and deliberate additional delivery. A new effect requires its own authority, intention, relationship to the original, guard against later work and protected consequences. Reconcile any overlapping old obligation. A deliberate second delivery after a confirmed first may be authorized. Changing an identifier cannot clear an uncertain duplicate. Return the independent calculation, actual attempt history, supported commitments, open duties, inquiry term and permitted next act within the audience grant.

## 5. Distinguishing checks

### LLD-SBX-A01-000290#V01

The earlier history is negative through 10:02. Exclusion takes effect at 10:05. Place an earlier commit at 10:04. Repetition based on the two endpoint reports alone duplicates it. Instead provide continuous negative history through 10:05 with exclusion of all late writers effective then. With all other conditions met the repeat is eligible.

### LLD-SBX-A01-000290#V02

Lose the reply after a change. The new provider shares a single placement decision with the old one but charges on every contact. With a one-charge authorization, hold the repeat even when a second copy is impossible. Extend common protection to charges and notices, preserve current permission and prove remaining need. Both arrival orders must then give at most one of each. A confirmed complete first delivery still ends the original demand.
