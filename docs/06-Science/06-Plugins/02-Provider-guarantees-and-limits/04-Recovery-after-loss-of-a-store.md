# Recovery after loss of a store

**Every member of an edition can survive a failure while no surviving store offers the whole edition.** Whether the provider's protection is sufficient then depends on how the reader may assemble the result. Counting receipts or copies alone misses that distinction.

Suppose a provider has already confirmed every requested write. A custodian needs to decide what those copies can protect before relinquishing an original. The examples concern the evidence needed for that decision. They assume no particular storage service or right to remove material.

## Contents

1. Identify what the reader will need to recover.
2. Contrast two ways of reading three stored members.
3. Count placements that survive a single loss.
4. Challenge the independence and usability of the copies.
5. Separate recovery evidence from permission to remove an original.

## 1. The recovery obligation

An edition contains three required items. A table supplies the amounts, a record identifies the selected contributors, and a set of definitions gives the units and reporting perimeter. A reader who needs only a quotation may be able to work from the table. A reader checking a forecast against the exact selection needs all three. Suppose the latter is the agreed purpose.

For this comparison each member has an established identity and an assignment to the same edition. The expected assignments are available independently of any one store. Each counted copy is complete, readable under the assumed grant, correctly associated and held for the required interval. Treat an unverified assertion of presence as insufficient to count a copy. Lack of verification alone leaves actual presence open.

A provider might offer a copy of every latest table, a retained copy of each version marked for removal or a recoverable package including order and names. These are different protections. A later table with the same filename can leave an earlier decision unrecoverable. Conversely one retained sequence of bytes can support two assignments when the bytes are identical and the associations themselves survive. Restoring a byte-identical enclosing package can require more information than recovering its members.

## 2. Two kinds of recovery

Assume three stores. One failure removes at most one store. A reader can inspect the complete placement before deciding how much protection it supplies.

| Required member | Store 1 | Store 2 | Store 3 |
| --- | --- | --- | --- |
| Table | Present | Present | — |
| Contributors | — | Present | Present |
| Definitions | Present | — | Present |

With **combined recovery** the reader may assemble the three verified members from any surviving stores. Lose store 1. Store 2 supplies the table and contributors. Store 3 supplies the definitions. Lose store 2 or 3 instead and each row still has a surviving copy. The set can be recovered in every case.

With **single-store recovery** the reader must obtain all members from one survivor. This can matter when a recipient can open one authorized collection but cannot combine evidence from different custodians. No store in the table has the full set, even before a loss.

Place all three members on stores 1 and 2 instead. Leave store 3 empty. This also uses six member copies. Now either of two complete stores can supply the edition after the loss of the other. Six copies can also leave the table unprotected. Put its only copy on store 1, the contributors on all three stores and the definitions on stores 2 and 3. Loss of store 1 now defeats both promises.

## 3. A count of the possible placements

For each of three distinct members choose any nonempty subset of three stores. There are seven choices per member, giving 343 ordered placements. Distinguish the following guarantees for **every** loss of one store.

| Guarantee | Placements | Reason |
| --- | ---: | --- |
| Even combined recovery can fail | 279 | At least one member has just one copy. |
| Combined recovery always works but single-store recovery can fail | 42 | Every member has at least two copies, yet fewer than two stores are complete. |
| Both always work | 22 | At least two stores are complete. |

For combined recovery, each member may occupy any of three pairs or all three stores. That leaves 4³ = 64 placements. For single-store recovery, choose a pair of complete stores. The third can hold any of eight subsets, including the empty set. Multiplying three by eight counts the placement with all stores complete three times. Subtract the two extra counts to obtain 22. Hence 64 − 22 = 42 pass only the combined test, and 343 − 64 = 279 can lose a member.

A second way to reproduce the table is to remove each column in turn. Check whether each row still contains a copy. Then check whether any one remaining column contains them all. Classify a placement by the tests it passes after **all three** removals tried separately. The counts give no probabilities of failure.

For an arbitrary placement and up to f distinct store losses, each required member needs copies in at least f + 1 stores for unrestricted combined recovery. Otherwise losing exactly its stores defeats it. Conversely f losses cannot exhaust f + 1 locations. Apply the same reasoning to complete stores for the single-store promise. These rules assume entire usable copies. A provider reconstructing a member from coded fragments has a different recovery test.

## 4. A failure larger than one store

Return to the first placement. Suppose stores 1 and 2 rely on one resource that can become unavailable. One incident removes both columns. The table disappears. Separate addresses and independent successful writes give no guarantee against this loss.

To test a stated set of incidents, remove **all** the resources affected by each incident before inspecting the rows and columns. Include the reader's access to the expected inventory. If every surviving copy needs one missing description to be interpreted, more copies of the data alone cannot restore the described edition. A common withdrawal can also end access while every byte remains intact.

A time limit adds another condition. A provider can preserve the required material but take too long to release it for the intended review. A useful recovery exercise starts with the designated resources unavailable, uses the intended reader's actual capabilities, verifies each member and its assignment against independent expectations and checks that the reader can interpret the set in time. Recovering a directory listing would test a narrower promise. One successful exercise also leaves untried failure combinations open.

## 5. The original after a successful copy

Suppose a provider verifies a copy of version 7, then finds version 8 at the original location. The verified set can protect version 7 perfectly. Removing whatever now occupies that location could destroy the only copy of version 8. Even when the bytes match, the second occurrence can carry different retention duties.

Three separate checks matter to the custodian.

- **Protection.** Does the evidence cover every exact member due for preservation, the associations and the applicable failures for the whole interval?
- **Authority.** Does the actor still have permission to change the particular source, with any outstanding claims on it resolved?
- **Condition at the change.** Can a competing replacement invalidate the observation between checking and acting? A condition enforced at the change can exclude a newer version where a preliminary inspection cannot.

If a copy may have completed before its reply was lost, a fresh observation may establish present recoverability. If the promise included evidence of that particular transition, identical bytes already at the destination can leave the question open. A replacement provider able to recover every member may still lack the evidence to settle the earlier act. No placement in the table grants authority to repeat a disputed operation or to remove a source.

## Related reading

[Replacement after an interrupted transfer](01-Replacement-after-an-interrupted-transfer.md) · [Validation of a retained source](02-Conditional-validation-of-a-retained-source.md)
