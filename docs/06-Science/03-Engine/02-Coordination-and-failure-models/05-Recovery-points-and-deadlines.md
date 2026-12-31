# Recovery points and deadlines

**The freshest backup and the quickest recovery can give an impossible promise when they describe different histories.** An analyst needs one history that preserves enough of the recent work and can be used in time. The operator needs to show both properties for that same recovery.

Consider a noon interruption during preparation of a briefing. The analyst needs balances with their units and the selection that produced them. An early copy is easy to open. Later ones preserve more changes. The times below describe a hypothetical exercise with fixed durations and explicit access rules. They give no estimate of a particular service's performance.

## Contents

1. Identify the events on either side of the interruption.
2. Find which of four histories can meet both limits.
3. Work backwards from the last permitted start.
4. Test what happens when two transfers can overlap.
5. Check whether the recovered material still answers the question.

## 1. Two clocks and one action

For this exercise a **recovery point** is a time through which the restored history includes all accepted changes in scope, in their required order, with the evidence needed to interpret them. A backup completed at 11:58 may contain changes only through 11:45. A later journal could extend that history if it supplies the right continuation without a gap.

The first limit concerns how far the history can fall behind at the incident. At noon a point of 11:45 leaves **15 minutes of exposure**. This measures a period during which changes might be lost. There may have been no changes at all or one indispensable correction. The number of records lost, the observation date printed in a table and the time since a backup job finished answer different questions.

The second limit concerns elapsed time **from the incident** to a specified recovery event. Three events are plausible here.

- The operator has checked the files and their associations.
- The analyst can begin an authorized read that can be completed.
- The analyst has finished the read and can use the result.

A recovery point objective bounds the tolerated loss of history in time. A recovery time objective needs an explicit definition of restored service. Here a separate deadline applies to the **finished read**. It includes time waiting for access and the duration of the read itself. A contract ending at operator readiness would yield a different result.

## 2. Four histories after a noon failure

Assume four alternative routes, each starting at noon if chosen. Each yields a consistent, stable copy for the same task. Only one route is used. There is no further replay. All times after noon are elapsed minutes on one clock. The operator has the necessary authority throughout.

The analyst needs two uninterrupted minutes of access. Access is available from minute 8 up to minute 12, then again from minute 17 onward. Reading from 10 to 12 is permitted because no access is needed at or after 12 for that read. The analyst is ready to act as soon as both the files and the permission allow it.

| Route | History through | Exposure at noon, min | Files checked by minute | Earliest start | Earliest finish |
| --- | --- | ---: | ---: | ---: | ---: |
| A | 11:30 | 30 | 5 | 8 | 10 |
| B | 11:45 | 15 | 8 | 8 | 10 |
| C | 11:52 | 8 | 11 | 17 | 19 |
| D | 11:58 | 2 | 16 | 17 | 19 |

Allow at most **10 minutes of exposure** and require completion **by minute 12**. Only C and D meet the first condition. Only A and B meet the second. No route qualifies. Reporting two minutes of exposure and completion at minute 10 would combine D with A or B.

The choice depends on what can change. If the briefing can wait until minute 19, D gives the freshest history. If the time is fixed and up to 15 minutes of exposure is acceptable, B qualifies. Neither change is implied by the original question. If the promise really ends at checked files, C already meets both limits on that basis.

## 3. The last permissible start

For a read of length *d* during a single access interval from *a* up to *b*, with completion required by *h*, call the time the checked copy becomes ready *r*. The earliest possible start in that interval is the later of *a* and *r*. The last possible start is the earlier of *b* and *h*, less *d*. The read fits exactly when

`max(a, r) + d ≤ min(b, h)`.

This uses the convention that a read may finish at either boundary. Try each permitted interval separately. Adding one minute before a break to one minute after it cannot satisfy a continuous two-minute read.

Here the first interval closes at minute 12, so **minute 10 is the last start**. A copy ready at minute 10 finishes at 12. One ready at 11 finishes at 19. A one-minute delay adds seven minutes to the earliest finish. A rule checking permission only when opening a file could permit a different result. Even under that rule an 11-minute start finishes at 13 and misses this deadline.

The age of the recovered history at the finish is a third quantity. Add elapsed time to the original exposure when the copy stays fixed. For A through D those ages are 40, 25, 27 and 21 minutes. C is fresher than B at the incident but older at the time each can first be used. This comparison still says nothing about the age of the underlying economic observations.

## 4. Can a second transfer help?

Only route C changes in this experiment. It requires two minutes to prepare, four to retrieve the table, three to recover its name, definition and issue assignment, and two to check the assembled result. Both transfers depend on preparation. Checking starts as soon as both transfers finish.

With one transfer resource the earliest ready time is 2 + 4 + 3 + 2 = 11. Reversing the transfer order saves nothing. With two independent resources the transfers can start together, giving 2 + 4 + 2 = 8. The analyst can finish at minute 10 using a history with eight minutes of exposure. This single route now satisfies both limits.

How much freedom is there to start later? Restrict starts to whole minutes. To be ready by 10, both transfers must end by 8. The table can start at 2, 3 or 4. The description can start at 2, 3, 4 or 5. All twelve pairs work with independent resources. None fits a single resource because seven minutes of work cannot fit in the six minutes from 2 to 8.

| Ready by minute | Latest end of either transfer | Pairs ready by then | Pairs first ready at that minute |
| ---: | ---: | ---: | ---: |
| 8 | 6 | 1 × 2 = 2 | 2 |
| 9 | 7 | 2 × 3 = 6 | 4 |
| 10 | 8 | 3 × 4 = 12 | 6 |

These counts describe schedules, with no probabilities attached. Two operators using the same limiting device may still face the first limit. Two independent resources might be expensive to reserve. If both transfers take two extra minutes under contention, starting together gives readiness at minute 10. One more minute on the longer transfer loses the window again. A higher transfer rate matters here only to the extent that it changes a usable finish.

## 5. What can the analyst recover?

Now suppose the four-minute transfer supplies one column of closing balances. Its first entry is 100. The issue's full table name gives the currency and a scale of thousands. The file received by the analyst has lost that name. Two candidate issues contain exactly the same rows, one in thousands of RUB and one in thousands of USD.

The first entry can mean 100,000 RUB or 100,000 USD. An exact match of the rows and a list of both filenames leave the assignment unresolved. A retained association between the requested issue and its full designation can settle the question once for the whole table. There is no need to repeat a constant currency in each row. A table containing both currencies would require a finer association.

Suppose that association is unavailable for C and every other route remains as in §2. Even with two resources C has **no established finish for this task**. It may still be possible to count the rows by the deadline. If the association instead arrives at minute 9 and the table is already present, the joint check ends at 11, too late for the first read. This is a timing failure with known meaning. The missing association was a different failure.

A recovery exercise can also expose an earlier unresolved write. The analyst may be able to read a restored comparison while the operator still cannot establish whether a previous copy reached another reader. Sending another copy can create an additional effect. A claim about resuming publication needs evidence about that earlier act and about who can still publish.

For each incident covered by a promise, look for a usable history and an attainable schedule **together**. An exercise that assumes the old host remains reachable cannot establish recovery after its loss. If a single recovery plan must be chosen before the kind of loss is known, check that same plan against every covered loss. Choosing a different plan after seeing each incident establishes a weaker result unless that choice really is available.

## Related reading

- [Recovery from separate histories](09-Recovery-from-separate-histories.md) tests whether the separate copies can supply a coherent history in the first place.
- [Consistent snapshots and replay](04-Consistent-snapshots-and-replay.md)
- [Recovery after loss of a store](../../06-Plugins/02-Provider-guarantees-and-limits/04-Recovery-after-loss-of-a-store.md)
- [Compact records and table identity](../../01-Stratbox/07-Data-roles-and-transformations/07-Compact-records-and-table-identity.md)
- [Transfer and notification](02-Transfer-and-notification.md)
