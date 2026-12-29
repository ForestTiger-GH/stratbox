# Provider replacement after an interrupted transfer

A replacement provider can write a new file and still be unable to answer for an earlier write. To continue an interrupted transfer, the decisive evidence concerns **the original recipient, the exact request and the writers that can still change its outcome**.

Suppose three files were due. The first was confirmed, the reply for the second was lost and the third has yet to be sent. This article uses that case to compare delivery guarantees, explain which evidence survives replacement and show why an apparently clean restart can duplicate work. The conclusions depend on the stated contracts and failure assumptions.

## Contents

1. Identify the effect and interpret the recipient's promise.
2. Count the possible results of a three-file transfer.
3. Determine what a replacement can learn and what it can still do.
4. Test who controls the resource when permission changes.
5. Distinguish transfer, receipt, current condition and notification.
6. Compare ways of keeping evidence available through a change of provider.

## 1. What a receipt establishes

A client asks a provider to deliver three named files to a recipient. The provider can prepare a package before the recipient has seen anything. The recipient can take responsibility for the package before the files become available. Someone can read those files much later. The word *success* needs a precise event.

Consider three possible contracts. The labels serve only to distinguish the promises in this example.

| Code | Requested result | Evidence assumed sufficient here | Remaining question |
| --- | --- | --- | --- |
| A | Accepted for processing | The recipient records responsibility for the exact request and returns its receipt. | Which members reached the destination? |
| D | Delivered | The recipient verifies the expected bytes at the agreed destination. Identical bytes already present may satisfy this condition. | Who created them, and will they still be there tomorrow? |
| S | Stored with readback | The recipient returns a receipt for the exact write and a separate lookup verifies the same receipt and stored content. | What retention period, later integrity or recovery after site loss is promised? |

An acknowledgement of storage might appear stronger than one of delivery. Suppose, however, that storage refers to a holding area while delivery concerns a named destination. One could succeed while the other fails. Even at the same destination, a caller requiring an exact receipt type may have no rule for interpreting another type. Substitution requires the promised fact to follow under the same conditions and the consumer to be able to verify it. A second query against the same faulty recipient can repeat its error.

### 1.1 Request identity and meaning

In one possible contract, a sending collection, transfer attempt and position together identify **one occurrence**. A separate description fixes the recipient's scope, destination, member, required prior state, selected source issues, package, ordered names, expected contents and sizes, requested evidence and whether the set is indivisible. A receipt can be checked against this description even after the caller has restarted.

For example, the second position means file B in the original order A, B, C. A new source file D becomes eligible tomorrow. Starting a new search and taking the second entry can now select a different file. Even if B remains second, a change to the recipient or expected prior state changes the request. Reusing the occurrence name with this altered description makes the receipt ambiguous. Creating a fresh name leaves the earlier effect outstanding.

Matching a request also requires its proper authority. An actor can have permission to inspect a receipt and lack permission to write a file. The saved plan describes what was intended. It supplies neither the file contents nor a transferable grant to send them.

## 2. Three files and one missing answer

Assume A, B and C are initially absent. A committed member is complete. There are no partial bytes, later deletions, competing writers or hidden members. Observe only the set of committed files. Before using any replies, the possible sets depend on the recipient's commitment to the batch.

| Code | Rule | Possible visible sets | Count |
| --- | --- | --- | --- |
| I | Each member can commit independently in any order. | Empty, A, B, C, AB, AC, BC, ABC | 8 |
| P | Send in order and wait for confirmation before starting the next member. Stop at the first uncertain result. | Empty, A, AB, ABC | 4 |
| T | The recipient makes the whole set visible in one indivisible change. | Empty, ABC | 2 |

In I, each member contributes two possibilities, so there are 2 × 2 × 2 = 8. In P, only the four prefix lengths zero through three are possible. In T, the unit of commitment is the set. These are counts of possibilities, with no probabilities attached. Packaging three members in one archive changes what is transferred. A recipient extracting members one by one can still expose a partial set.

Now apply **P**. A is confirmed. The provider sent B and lost the reply. C has never been sent. Two sets remain possible, A and AB. Calling the transfer a failure hides a possible committed B. Calling it complete adds an impossible C. A provider offering only T cannot simply take over with a new three-member transaction. Its all-or-none promise says nothing about B from the earlier attempt.

That reduction to two possibilities depends on the assumptions. A client disconnect may leave a worker running. If the worker receives B's confirmation and proceeds, ABC becomes possible to the disconnected client. A crash while writing B can leave debris when writes lack member-level atomicity. A partial view can hide C. A count of two visible files cannot distinguish these failures.

## 3. What the next provider can establish

Keep the sequential case and assume the original sender has stopped. A journal records the original plan, which positions were attempted and which answers were confirmed. The destination can answer questions about exact occurrences. Before assuming a change of provider is harmless, vary what the successor inherits.

| Case | Surviving evidence | Warranted conclusion |
| --- | --- | --- |
| C1 | The journal and an authorized lookup confirm B under the original conditions. | One query and zero new sends can settle B. Only C remains to be sent, subject to its own current permission and precondition. |
| C2 | The authoritative recipient proves that B was rejected before any write, and no earlier attempt can still commit. | B is known absent from this attempt. A permitted retry may now be possible. C still depends on confirmation of B. |
| C3 | The recipient times out, denies lookup or has no matching receipt in an incomplete history. | B remains unresolved. A refusal to answer a query is compatible with a successful earlier write. |
| C4 | The journal is missing. A fresh worker sees no attempt in its local state. | The absence of a local entry cannot distinguish an unattempted B from a lost history. Independent recipient evidence may still settle it if the exact request can be recovered. |
| C5 | A new destination accepts writes but cannot query the original recipient. | It may support new deliveries. Its empty history gives no evidence about B at the original destination. |

The distinction between C2 and C3 rests on **where the recipient records its evidence**. Suppose a writer first places B and then records the receipt in another store. Failure between these acts leaves a file with no receipt. A test that interrupts the writer only after both acts will miss this case. With a single atomic change covering the effect and the authoritative receipt, a complete, current lookup can exclude a committed B if its receipt is absent, the history is intact and no earlier write can still complete. A local transaction that covers only the sender's journal lacks that force.

A different contract permits repeated submission of the exact request. It gives repeated and concurrent calls one effect at the recipient, stores the original result, and rejects a different body under the same identity. This can settle a lost reply if the same authority still recognizes the occurrence, the evidence is retained and repetition is authorized. The same final file bytes alone would allow a second charge or notice. Each promised effect needs its own argument. If duplicate detection lasts 24 hours, a retry 25 hours later cannot rely on that promise alone.

Even perfect duplicate detection by request identifier leaves another question. Suppose B occupies the only permitted position for a particular edition. Two providers can submit different request identifiers for that position. Each request is unique. Only a separate rule covering the position can prevent both from filling it. Conversely, observing an occupied position can prevent further writes while leaving the first caller unable to recover its receipt.

## 4. Revocation while a write is in flight

An access probe succeeds. The provider prepares B. Before the recipient commits, the old writer's permission expires and a successor receives a grant. Two contracts give different answers.

| Case | Rule at the resource | Implication |
| --- | --- | --- |
| W1 | Admission gives the accepted work permission to finish under its original conditions. | The old request can still commit. The successor must account for it before claiming an empty destination or taking a conflicting action. |
| W2 | Authority must remain valid at commit. The recipient checks the current writer and expected resource revision as part of the change. | A fully enforced revocation ordered before that change prevents the old write. A prior commit can still need confirmation. |

Consider a supposed implementation of W2. A worker checks permission, pauses, loses permission and resumes. If the resource accepts the earlier check, the old worker can write despite revocation. Rejecting its final acknowledgement protects only the acknowledgement. Even if a uniqueness rule prevents a second write, the one surviving write can belong to the wrong actor. The decisive check concerns the change itself, including any earlier reservation that already excludes another writer.

The same issue applies to concurrent creation. Seeing an empty destination before sending B leaves time for another writer to create it. A create-only promise requires exclusion of competing creation or a condition enforced when the resource changes. Successful preparation and successful listing are insufficient. Access denied before creation and failed verification after creation can both appear as an error while leaving zero or one new file respectively.

A replacement executor can act under delegation by the same continuing recipient. It can then finish C in case C1 if the delegation covers C. In a different contract the scope includes a particular resource, profile and principal. Changing one of them changes the scope. Reading a copied journal under the new identity cannot revive the old permission. The old authority or a verified successor may still answer the original question.

## 5. Historical confirmation and present condition

Suppose a receipt says that A was stored and verified. Later, one byte changes without changing the length. Replaying a valid receipt answers the historical question correctly. A fresh comparison against the original contents detects present damage. A replacement that can retrieve only receipts can support the first inquiry. A replacement that can inspect only today's files may support the second. Neither power implies the other. Repair would be a new intervention.

Cancellation can stop the next write while preserving a completed one. Withdrawal of an edition can end eligibility for new distribution while leaving evidence of its earlier delivery. A failed notice can leave the release and the delivery intact. Someone entitled to see a receipt yesterday can lack permission to inspect it today.

### 5.1 The empty queue counterexample

Assume a channel accepts a notice, loses the reply and remembers its identifier. The sender retains a pending entry. On the first restart lookup is unavailable. On the next, lookup works. Compare two senders whose visible records eventually show the same latest event, one distinct identifier and zero pending entries.

| History | First restart | Next restart | Total calls including the original |
| --- | --- | --- | --- |
| N1 | The sender remembers the uncertain attempt and makes one unsuccessful lookup. | One lookup confirms it. | One send, two lookups |
| N2 | Only the pending entry survives. The sender treats it as new, sends again and loses that reply too. | One lookup confirms the identifier. | Two sends, one lookup |

The missing history in N2 changes behavior before the final visible state converges. A channel that suppresses repeats can expose one notice. A channel acting on every delivery can expose two. Neither count establishes that anyone saw the notice. Recovering a queue alone therefore cannot establish continuity of the recipient's effects.

## 6. Custody of the history

A provider may also be responsible for maintaining the history that answers future inquiries. Consider three ways to preserve it.

| Model | Useful guarantee under stated conditions | Cost or failure that can change the choice |
| --- | --- | --- |
| H1 | A detached packet supports offline inspection of exactly the supplied material. | Current status and missing replies require separate contact. The sender field alone cannot authenticate its author. |
| H2 | A supervised directory with a single accepting writer can order requests and regenerate receipt files from the writer's records. | Intake, handover, delay and custody remain material. A missing receipt file need not mean a missing decision. Directory order supplies no acceptance order. |
| H3 | An independently available service can answer while the original client is away, if it retains the history and authorizes the caller. | Availability, access control, storage and recovery now depend on the service. It can be unreachable precisely when evidence is needed. |

A small index can reduce repeated transfer of packet bytes. Suppose 100 entries each carry the same 9,000-byte packet. Sending 100 copies costs 900,000 payload bytes. Sending one copy on demand saves 891,000 payload bytes if all references denote the same retrievable object. The comparison excludes index size, encoding, compression, protocol overhead and the extra round trip. A reader who needs the packet offline loses that use if only the index arrives.

**A valid copy can be an invalid successor.** Copy a history at position 1 into two stores. Each permits one creation at position 2. The first records file X, the other file Y. Each rejects a second creation locally. Equal positions and matching collection names cannot tell a reader which continuation governs. A larger position would show only that one copy accepted more entries.

A defensible handover therefore needs a trusted point of continuity, coverage of subsequent changes and pending requests, surviving receipts and referenced material, current grants and effective exclusion of conflicting earlier writes. Where an old writer cannot be reached, an independent control at the resource might still exclude it. Silence cannot do so. Under continuing read permission, a reader may still inspect the last verified common history while the later outcome remains open.

Return to the three files. The useful question for a new provider is whether it can **settle B without changing B**, then establish whether someone may finish C. A provider able to do only the first job can already resolve a material uncertainty. One able to do only the second job has yet to establish that C is due.
