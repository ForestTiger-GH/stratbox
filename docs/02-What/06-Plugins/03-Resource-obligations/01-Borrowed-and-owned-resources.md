# Borrowed and owned resources

A notebook lends a reader to a calculation. The calculation opens a second reader of its own. **Finishing the calculation creates two different duties.** The notebook must be able to resume the agreed use of its reader. The calculation must account for the one it obtained.

**Target definition RO-1.** Proposed resource obligations under [PS-06](../01-Provider-capabilities/01-Optional-services-and-effect-evidence.md). A resource can be a reader, a connection, a temporary holding, an allocation or another facility whose continuing use, cost or release matters to the caller.

## Contents

1. Who controls the resource?
2. When is a resource in use?
3. What comes back to the caller?
4. Which duties can survive?

## 1. Who controls the resource?

**RO-01 · Ownership.** The caller and supplier can establish the resource, its owner, authorized users, permitted operations, term, applicable limits and party responsible for release. Identify whether the service borrows a resource, acquires one under its own responsibility or accepts an explicit transfer of responsibility. The right to use material and the duty to release the means of access are separate.

**RO-02 · Loan.** A loan gives only the agreed use. The borrower must preserve any promised continuing access, position and state. No right to dispose of the underlying resource, lend it further or retain a copy follows from receipt. An agreement allowing consumption of a stream can permit advancement without permitting closure of the owner's reader.

## 2. When is a resource in use?

**RO-03 · Actual acquisition.** Distinguish an available offer, a selected service, a promised allocation and the resource actually obtained. For example, reserving an unopened reader may cost a unit of capacity without incurring a reading charge. State where costs, use limits and release duties begin under the actual offer.

**RO-04 · Incomplete start.** If the service requires two resources and obtains only the first, the caller can establish whether that first resource was released, transferred, remains held or has an uncertain disposition. A failed operation does not extinguish its cleanup. Discovery of another service cannot certify that release.

## 3. What comes back to the caller?

**RO-05 · State on return.** Identify the state the owner is entitled to recover and any permitted change, including position, pending output, temporary material, locks on use and outstanding activity. A returned reference is insufficient if the next promised operation fails because the borrower retained exclusive use.

| Agreed use of a reader initially at position 12 | State observed on return | Result |
| --- | --- | --- |
| Read four units and advance | Open at 16 after consuming four | Position term met |
| Inspect four units without disturbing the owner | Open at 16 | Position term breached |
| Inspect and restore the position | Open at 12 with the same edition available | Position and edition terms met |
| Inspect and restore the position | Open at 12 on a later edition | Continuity of the earlier reading unestablished |

**RO-06 · Independent result.** A materialized result can remain usable after the reader closes. A result that still requires the resource must expose that dependence and the term of access. A user promised a detached copy must receive the required content and context under [KT-02 through KT-05](../../03-Engine/04-Continuity-and-retention/02-Retained-answers-and-file-custody.md).

## 4. Which duties can survive?

**RO-07 · Nested use.** A permitted second use can outlast the first. Identify who still depends on the resource, which uses may continue and who must establish final release. Finishing an outer operation cannot withdraw a surviving independent right. An expired permission cannot be prolonged merely by retaining a reference.

**RO-08 · End of custody.** Identify the event that ends each party's responsibility and the evidence available to the entitled caller. A service changing ownership must account for outstanding loans and [remaining duties](09-Closing-and-releasing-resources.md). Loss of contact, a failed start or the same service name in a new session cannot establish a return.
