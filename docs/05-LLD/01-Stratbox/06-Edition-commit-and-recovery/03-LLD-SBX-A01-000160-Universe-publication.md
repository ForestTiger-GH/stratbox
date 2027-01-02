# LLD-SBX-A01-000160 · Shared designation and recovery

**A shared name identifies a decision as well as an edition.** If the name moves from A to B and back to A, the two appearances of A have different predecessors and decision identities. A delayed writer prepared against the first A must fail.

Use the proposed [publication and recovery procedure](../../../03-How/01-Stratbox/06-Edition-and-delivery/10-Publishing-and-recovering-a-Universe-edition.md) after [qualification of a fixed candidate](01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r04). A direct analyst can read an existing edition without holding any publishing grant.

[Direct dependencies](04-Universe-publication-dependencies.md#lld-sbx-a01-000160) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000190#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m03) · [R02](#lld-sbx-a01-000160r02). Orders designation at the effective predecessor and recovers the original disposition for every shared publication.
- Contributes [ARC-SBX-A01-000190#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m04) · [R01](#lld-sbx-a01-000160r01). Supplies the conditional storage and inquiry boundary for the promised retention term.
- Contributes [ARC-SBX-A01-000190#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m02) · [R03](#lld-sbx-a01-000160r03). Resolves the committed version for a qualified reader.

## Contents

1. Decide whether this store can support the requested duty.
2. Commit one conditional designation.
3. Preserve a consistent read during change.
4. Recover the decision after loss or transfer.
5. Exercise competing and interrupted histories.

## 1. Bind authority and storage capability

### LLD-SBX-A01-000160#I01

**FIXED.** For a collection, shared name and audience scope, one effective authority owns the ordered designation history. Define nonoverlapping decision scopes or order every intersecting effect at a common authority. The Universe owner decides the meaning and eligibility of an edition. Physical storage supplies only its contracted guarantees. A new copy alone creates no publishing authority.

### LLD-SBX-A01-000160#R01

Resolve participant, capacity, purpose, destination, intended audience, term and content. Distinguish inquiry, reading, calculation in place, private retention, export, handoff and publication. A shared application rechecks its actual publishing mandate at commitment. A service capable of writing bytes cannot supply a missing mandate.

**BOUNDED_OPEN.** The custodian may use any storage adapter with evidence for the selected profile. Establish the capabilities before binding the operation.

| Requested use | Minimum guarantee |
| --- | --- |
| Read an existing edition | Bind its immutable version and supporting controls through the whole promised read, or signal loss before returning unsupported material |
| Prepare durable candidate | Retain exact membership and addressable evidence in a separate, unavailable-as-current state until qualification and designation |
| Publish and settle | One effective writer order, conditional transition with active authority, atomic durable history and disposition, coherent reader visibility and inquiry through the conferred term |
| Restore or transfer | Establish the complete relevant decision history, current grant, predecessor and exclusion of obsolete writers before reopening the affected role |

An adapter with only the first capability can serve a qualified read. Refuse publication on that adapter. If history and body are stored separately, make the immutable body durably complete and protected for the promised term before the history can refer to it. Only the authoritative designation grants current status. Unreferenced prepared copies remain outside it. Prevent disposal while a supported read or inquiry requires the material. Distinguish a longer decision retention term from a shorter content term.

## 2. Establish the transition

### LLD-SBX-A01-000160#R02

Freeze the order as authority scope, principal and capacity, request identity, purpose, predecessor **decision** or verified initial absence, exact candidate and supporting revision, audience, destination, effect and retention terms. Keep the durable request key unique within its governing scope across a change of writer. Compare the entire binding on reuse. A different principal cannot inherit a disposition by supplying someone else's key.

At one serial decision boundary do the following in order.

1. Establish the live authority generation and permission to inspect the requested disposition. Disclose nothing outside that scope. A pure inquiry follows R04 and can never enter the writer branch.
2. Look up the original order in the authoritative history. For a matching settled order return its permitted outcome, even after later changes to the name. A reused identity with different terms conflicts. An unresolved earlier attempt requires settlement before a fresh effect. An expired or incomplete history cannot be treated as an unused identity.
3. For an established fresh order require current designation authority, the [verified membership](01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r03), active controls, availability and retained support for the exact proposed edition. A lost grant cannot be repaired by having prepared earlier. Compare the actual latest decision with the expected predecessor. Reject stale, conflicting or unproved conditions. Retain the admissible order's final refusal or supersession under its own key. Do not advance the shared name on refusal.
4. Assign the next decision in this authority's order. Bind its predecessor, scope, authority generation, candidate, evidence, effective order and required follow-up. Persist that record, the new designation and the matching request outcome atomically. Before commitment none is visible as a new decision. After commitment every authorized inquiry must resolve to the new disposition for the promised term. A confirmation sent before this point has no standing.

Allow no alternate path that can change the name outside the comparison. Two writers cannot both take the same immediate predecessor. After losing a race the second author must review the new state and create a distinct authorized order for any changed intention. A reported failure after possible commitment requires inquiry before retry.

## 3. Protect readers

### LLD-SBX-A01-000160#R03

Resolve a name at the required boundary to one committed decision and immutable edition in a consistent read. Bind the actual representation, controls, access conditions and read term before returning the first member. A later designation does not change this selection. Recheck effective access at protected returns. If the required body, evidence or authority is gone, stop the promised reading with the supported extent. Never complete its remaining pages from a different edition.

Maintain the earlier decision even if a copy is lost. A retained receipt can establish a prior decision without providing present content. Preserve any outstanding obligations to readers of intervening editions. A withdrawal can block current access while permitting a more limited historical account.

## 4. Settle uncertainty

### LLD-SBX-A01-000160#R04

Under current inspection authority recover by governing history, original order and expected binding. Report accepted with the actual decision and supported interval, confirmed refusal, established supersession, pending, or unresolved with the missing coverage. A new grant to write is unnecessary for a separately authorized inquiry. A miss in a partial or restored history cannot exclude an earlier or late commitment. An affirmative conclusion of no effect requires definitive rejection or complete protected history and exclusion of any still-effective attempt. Retain uncertainty when the inquiry term has elapsed without such evidence. Check any external copy or delivery at its actual destination separately.

On restoration establish a trusted terminal decision boundary independently of the restored image. Reconcile all subsequent committed decisions, restrictions and outstanding orders. Fence prior writers at the actual point of change, establish current authority and reopen only the proven scope. If exclusivity, continuity or live rights cannot be established, hold publication and any disclosure depending on them. A verified historical read can remain possible under separate terms.

For h retained decisions a complete recovery can visit h history entries and their required evidence once in order. With unique indexed request and decision keys, lookup needs at most logarithmic comparisons in a balanced index plus binding checks. Bound storage and inquiry promises before admission. Stop at a gap, unsupported ordering or exhausted allowance. An unavailable guarantee precludes that profile. No automatic retry loop is needed.

## 5. Distinguishing checks

### LLD-SBX-A01-000160#V01

Start at decision d1 for A. Let two orders for B and C expect d1. Whichever becomes d2 first, the other cannot also succeed against d1. Restore A at d3. A delayed C expecting d1 remains stale. Replay the accepted request for B and expect its d2 disposition, with d3 separately current. Change the audience under the same key and expect conflict without another designation.

### LLD-SBX-A01-000160#V02

Lose the reply just before and just after the atomic change. In the first history a prepared body can exist without acceptance. In the second the recorded decision survives. Show only current A after a later return. Neither history can be selected from that display. Restore a copy predating a withdrawal. The obsolete writer and the withdrawn reader must both fail their current checks. An authorized older reader can finish only on its pinned edition and surviving rights.
