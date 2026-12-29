# Execution placement and shared capacity

**Choose a place to run an analysis by asking what must survive the loss of the caller.** A figure for immediate inspection may be computed entirely in the calling process. A request to finish and deliver an edition after the caller leaves requires evidence of who accepted that duty, which inputs remain available and how to find the outcome.

The distinction applies to a library call, a notebook, a desktop session and a remote service. None of the arguments depends on an operating system or a user interface. The examples below compare possible arrangements under explicit assumptions. All times and limits are illustrative.

## Contents

1. Determine the lifetime and evidence the request requires.
2. Compare eligible locations from submission to a usable result.
3. Identify the work that several requests can safely share.
4. Calculate demand at the resource where consumers actually compete.
5. Explain why a small request can require a large verification.
6. Reassess the choice after interruption or expiry.

## 1. Lifetime of the obligation

Imagine asking for the same table in three conversations.

| Request | What is sufficient in this case | Failure that distinguishes the promise |
| --- | --- | --- |
| L1 · “Show me the ratio from these two supplied values.” | A direct call using the intended inputs and rules, with the answer available while the caller inspects it. | Losing the calculation before return can be harmless if it has no other effect and all inputs can be supplied again. |
| L2 · “Let me reopen exactly what I saw tomorrow.” | A retained, readable result with the intended scope, version and qualifications, accessible under the applicable permissions. | Saving a notebook with its formula can leave the values and the selected issue behind when the session ends. |
| L3 · “Finish this edition even if I disconnect, and tell me what reached the destination.” | A party able to accept the duty, retain or recover the inputs, continue or account for interrupted work, and establish delivery or its remaining uncertainty. | Finding the right number tomorrow cannot establish whether an earlier write already occurred. |

L2 can be satisfied by a local copy if the device, copy and right of access survive the relevant loss. L3 might also be satisfied on the same machine by an independently surviving executor, if the failure is limited to closing the client. A promise that covers loss of the entire machine needs a different argument. A remote service with no recoverable history can fail either promise.

Consider a recurring calculation. Two processes wake for the same reporting month. That can mean two attempts at one obligation. One process wakes the next month with identical inputs. That can be a new obligation. The deciding evidence includes the schedule, calendar, period, particular inputs and the rule for missed occurrences. Skipping two missed periods, combining them into one report and delivering both separately have different consequences even if the latest visible value agrees.

## 2. Eligible locations and elapsed time

First exclude locations that lack a necessary input, compatible interpretation, permission, capacity, continuity or delivery guarantee. A remote worker may have permission to receive a filtered query but no right to receive a copy of the complete workbook. A permitted read inside one environment gives no general permission to stage a copy elsewhere. A local calculation may be able to read a table yet lack the evidence needed to issue a qualified result.

Compare local computation with a worker for one complete, verified answer. The worker has two possible starting conditions. Assume all intervals below occur in sequence, no setup is shared with another request and there is no further delivery duty.

| Route | Work on the critical path | Time units |
| --- | --- | ---: |
| Local | Calculate 12, verify 2 | 14 |
| Worker near a permitted copy | Queue and prepare 2, calculate 3, verify 2, return 1 | 8 |
| Same worker requiring a transfer | The previous path plus t to transfer and make inputs available | 8 + t |

When the worker needs a transfer, compare 8 + t with the local time of 14. The worker is faster for t below 6, ties at 6 and takes longer above 6. A separate approval taking 7 time units on the critical path raises the shortest worker path to 15. If permission is denied, the worker cannot perform that use at any price. Conversely, moving a narrow, permitted query to an already qualified copy could avoid transferring the full input.

State what each clock includes. A fresh process may have to establish applicable definitions and available capabilities before it can interpret even a small request. A persistent session can avoid setup while keeping outdated definitions. A changed capability can invalidate the saved preparation. When two phases overlap, only the parts that delay the required answer contribute to its critical path. A check timed inside calculation contributes once. Summing the parent interval and that check counts it twice.

A first usable table, a complete request and verified delivery can be three different endpoints. A worker can produce a preview earlier while finishing later. In a release requiring all members, the first member alone cannot establish that the release is complete.

## 3. Shared computation and independent obligations

One workbook contains principal, arrears and an unrelated summary. Three readers want principal, arrears and their ratio. A common read can serve them if it selects the same occurrence, covers all necessary controls, uses compatible interpretations and respects their access boundaries. Compare the results under four changes.

| Change | Consequence under the stated dependence |
| --- | --- |
| The ratio reader withdraws | Both balances can still be needed. The remaining requests determine which controls and temporary data can be released. |
| Only the arrears reader remains | The principal field can still be needed if it is a control for arrears. An unrequested output and an unnecessary input are different things. |
| Arrears contain a duplicate that prevents interpretation | The ratio loses its numerator. Principal can survive if its own evidence is independent of the failed check. A request requiring all three has lost completeness. |
| A correction supplies only a new principal | The earlier pair can still describe its old edition. Combining the new principal with the old arrears fails a common-edition condition unless there is separate evidence that the earlier arrears carry forward. |

Suppose each of two consumers can accept either the old or the new edition in isolation. Four ordered pairs are possible. Only two have a common edition. If the first consumer finds the old one cheaper and the second prefers the new one, two individually optimal choices can fail a joint obligation.

With six binary choices there can be 64 distinct combinations. Stopping a search after examining 32 without finding a valid one leaves the other 32 open unless a separate argument excludes them. A large deterministic calculation can have many more steps yet only one admissible interpretation. It is safe to decide parts independently only to the extent that their joint obligations and costs permit it.

Counting calls can also mislead. A planner can remove seven of eight identical reads before any worker receives a request. A worker-side counter of duplicate submissions then records zero. Count the admitted physical reads as well as the separate eligible answers. A common read does not by itself permit sharing a result, a delivery or the authority to change one.

## 4. Capacity at a shared resource

Two services each permit three active transfers. They can simultaneously hold six places. If both use one store that can sustain three, neither local limit protects that store by itself.

An allocation of two places to the first service and one to the second protects the common ceiling if every user is covered and each transfer consumes one place. The first can then leave a place unused while it waits and the second is idle. A common allocator can lend that place, but the next user needs evidence that the former holder has released it or can no longer consume it. A timeout can end the permission while the actual writer remains active.

The unit matters. Suppose each workbook needs two units of expanded storage while being read and one additional unit for a staged output before release. At a simultaneous peak two such jobs can need six units. A five-unit limit permits either alone. Whether both can progress depends on overlap, the point of release and the ability to defer one phase. Adding peaks from separate runs proves no actual overlap. Measuring only the compressed input can miss both demands.

A single count of workers cannot express processor time, waiting for a source, memory, temporary space and exclusive access to a destination. Even with many idle workers, one indivisible batch of sequential reads permits no overlap within that batch. And if every available place is held by a job waiting for a cancellation decision that itself needs a place, the application can lose the ability to interrupt work. Reserving capacity to inquire and cancel can preserve responsiveness. A worker that cannot cooperate may still retain the resource.

## 5. Verification scope, page size and data shape

Imagine nine rows read four at a time. Three independent pages contain four, four and one row. If each page promises that the **whole selected edition** still agrees with a trusted reference, and establishing that promise requires a complete pass, the reader pays for three passes. At 3,072 rows and 128 per page this becomes 24 passes.

For N positive rows and a fixed k rows per page except the last, the number of pages is the ceiling of N/k. If verifying the edition consumes B units per pass, verification work alone is B times that ceiling. Byte limits can create more pages. An indivisible row beyond the byte limit cannot be returned even with k equal to one.

One continuous read can pay for verification once when all rows come from the same stable, verified view. That requires the view to survive for the entire use. It can hold resources longer. Returning independently verifiable pages supports a different kind of resumption. After a restart a position in the old ordering is insufficient evidence of the selection, its version or continued validity. An edit outside the returned rows can break the promised whole-edition check. Conversely a promise limited to a separately verified subset needs explicit grounds for that narrower scope. A rule rejecting any conflicting row may require screening the entire selection before showing its first row.

Another limit concerns **shape**. Count distinct objects in a collection containing n distinct values, each enclosed in d wrappers of its own. There is one outer collection, n values and nd wrappers. A limit of 10,000 objects admits 1,000 values with eight wrappers each, or 9,001 objects. A ninth wrapper per value raises the count to 10,001. No row became corrupt. Shared wrappers would change the count.

A checked table body with a compact description can reduce work on control information only if the body and its references remain independently trustworthy. Hiding an unresolved reference would remove a check. Similarly, a one-pass writer can emit rows under a known schema. If a final row introduces a new column, earlier rows may have to be replayed. A temporary copy and the growing result can then occupy space together. Interrupting the writer can leave partial material until the responsible owner cleans it up.

## 6. Recovery, expiry and a changed choice

After an interruption, distinguish three losses.

| Loss | What may still survive | Evidence needed for the next answer |
| --- | --- | --- |
| The record of a write expired | A file with the expected content | Evidence linking that effect to the original operation. A new calculation cannot identify the writer. |
| The reader's permission expired | The historical result and an intact receipt | Current authority to inquire or disclose. An entitled observer may still be able to resolve the history. |
| The statistical selection became stale | Both the earlier receipt and continued access | A fresh comparison against the newly applicable issues and rules. The old result can remain useful as a historical quotation. |

Suppose a service reports a completed calculation and then loses contact during delivery. Starting another calculation locally might satisfy a fresh question about the number. It cannot settle the interrupted transfer. If the expected files arrived but notification failed, the unresolved duty may instead be just the notice. Identify the missing effect before comparing the cost of another attempt.

## Related articles

- [Acceptance and the lifetime of work](../01-Authority-and-work-lifetime/01-Acceptance-and-work-lifetime.md)
- [Competing histories and transfer of writing authority](../02-Coordination-and-failure-models/01-Competing-histories-and-writer-handover.md)
