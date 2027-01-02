# Borrowing a reader and returning its state

**A notebook lends a reader at position 12. The next four units belong to its own calculation.** Agree on what the notebook must be able to do after the service returns. A matching position on a different edition can still change its calculation.

**Target Plugins procedure.** For the caller lending a resource and the service acquiring further resources. Follow each actual use through return, including a failed start.

## Contents

1. Set the loan terms.
2. Account for a partial start.
3. Check what the owner recovers.
4. Distinguish a detached result from a continuing loan.
5. Establish the end of responsibility.

## 1. Who controls the reader?

**A1 · Agree before using it.** For [RO-01](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#1-who-controls-the-resource) identify the resource and edition, owner, permitted participants, actions, time, cost, release authority and evidence owed. Classify each resource as borrowed, acquired under the service's own responsibility or explicitly transferred with an accepting party. Acquiring a reader gives no independent right to distribute the material.

Under [RO-02](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#1-who-controls-the-resource) name the permitted movement and state on return. A sequential loan may allow advancement. Inspection with restoration requires a means of preserving or restoring the owner's use. If the reader can only advance, use a permitted independent reader or decline that inspection before consuming the owner's next units. Obtain separate authority to copy, lend onward or close.

## 2. What happened during startup?

**A2 · Record each obligation as it arises.** Under [RO-03](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#2-when-is-a-resource-in-use) separate offer, selection, reservation, acquisition and first use. Suppose the service reserves one slot, borrows the notebook reader and tries to open a second reader. A reservation can consume capacity before the first charged read.

For [RO-04](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#2-when-is-a-resource-in-use) suppose the second opening fails. Protect the first reader, restore its state as agreed and recover the reservation. If the second opening lost its reply, inquire whether another holding exists. Identify each returned, transferred, retained and uncertain item with the responsible party. An alternate service cannot settle that opening by starting successfully.

## 3. Can the notebook resume?

**A3 · Check the next permitted operation.** Under [RO-05](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#3-what-comes-back-to-the-caller) positions denote the next unread unit. Reading 12 through 15 advances to 16. Compare what came back with the actual term.

| Return | Advance by four | Inspect and restore |
| --- | --- | --- |
| Same edition, usable at 16 | Position satisfied | Fails |
| Same edition, usable at 12 | Fails the promised advance | Position satisfied |
| New edition at 12 | Fails | Earlier continuity unproved |
| Same edition at 12 with exclusive use still held by borrower | Cannot resume | Cannot resume |

Verify [the actual object](04-Reading-the-right-object-and-extent.md), pending writes, temporary copies, outstanding activity and access restrictions. A check that consumes unit 12 itself must restore the promised state or use a separate authorized observation.

## 4. Can the result travel alone?

**A4 · Follow dependencies.** For [RO-06](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#3-what-comes-back-to-the-caller) distinguish a table with all required values, labels and context from a view that still has to read rows. For the latter identify the dependent resource, permitted use, expiry and what becomes unavailable. Before promising a detached table, check the required reading without further access to that resource.

For [RO-07](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#4-which-duties-can-survive) establish whether an admitted secondary use has an independent term. Preserve its eligible access and assigned release owner after the outer operation ends. A retained reference cannot extend the underlying grant.

## 5. When is custody over?

**A5 · Obtain the disposition.** For [RO-08](../../../02-What/06-Plugins/03-Resource-obligations/01-Borrowed-and-owned-resources.md#4-which-duties-can-survive) identify the event ending each duty, the party competent to establish it and the available evidence. Follow [closure and release](../03-Replacement-and-cleanup/06-Closing-a-resource-with-work-outstanding.md) for any remaining reservation, temporary copy or loan. If the service changes, recover the original obligation before accepting a successor.

**FIXED.** The state the owner can actually use and each remaining obligation determine return.

**BOUNDED_OPEN.** Agree on advancement, preservation or access through a separate reader. Fail the second opening and restore only the position on another edition.
