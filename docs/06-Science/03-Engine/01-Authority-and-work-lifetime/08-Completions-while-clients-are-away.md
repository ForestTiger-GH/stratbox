# Completions while clients are away

A colleague loses the connection on a phone. An analyst then closes the desktop application. When they return, both see all five checks on a June workbook complete. Did any check finish while **neither client was connected**?

The final count alone leaves the question open. With the timing evidence below, **at least two checks finished during their common absence**. Yet for each of the five checks there is a possible history in which it finished with a client connected. The example uses an invented schedule to show what a reviewer can establish from limited records.

## Contents

1. Identify the work, the event and the clients.
2. Bound the number of completions in the gap.
3. Reconstruct the possible histories.
4. Choose the next question when access to the history is limited.
5. Test the conclusion against another connection or a faster worker.

## 1. Which events count?

A host, the service responsible for the shared work, accepted one request to check a regional workbook. The checks concern the reporting period, units, regional coverage, totals and source edition. Call them A through E. Each finished once for that request. A finish means the worker completed the check, whether the finding was favorable or adverse.

An operator has trustworthy records of eight successive time slots. Every finish falls in one slot. The operator knows the following intervals for the actual finishes. For example, the worker had yet to finish A at the end of slot 1 and had finished it by the end of slot 4.

| Check | Possible finish slots |
| --- | --- |
| A · Period | 2, 3, 4 |
| B · Units | 2, 3, 4 |
| C · Coverage | 4, 5, 6 |
| D · Totals | 4, 5, 6 |
| E · Edition | 1 through 8 |

Assume that **at most one check can finish in each slot**. Every assignment of the five checks to distinct allowed slots is possible. There is no required order between checks. All records concern the same request and use the same time boundaries.

The phone was disconnected throughout slots 2 through 5. The desktop was disconnected throughout slots 3 through 6. Each was connected for all other slots. These were the only clients. The interval with no client connected therefore consists of **slots 3, 4 and 5**. Slot 2 still has the desktop and slot 6 has the phone.

A missing update on a phone alone could mean the application stopped refreshing. A record of which clients were attached supplies a different fact. Similarly, a report delivered in slot 6 might describe a finish in slot 3. Using arrival times in the table would change the question.

## 2. At least two and at most three

There are five slots outside the gap and five checks. At first sight all five might fit outside. Try placing the first two.

- A and B have only slot 2 outside the gap. At least one of them must finish inside it.
- C and D have only slot 6 outside the gap. At least one of them must also finish inside it.

The pairs contain different checks, so these two contributions add. The available slots for the pairs overlap at 4. Counting that slot twice would be a mistake. There are just three slots inside the gap.

Both limits are attainable. The table shows the finish slot for each check.

| History | A | B | C | D | E | Finishes in the gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| First | 2 | 3 | 5 | 6 | 1 | 2 |
| Second | 2 | 3 | 5 | 6 | 4 | 3 |
| Third | 3 | 2 | 6 | 5 | 8 | 2 |

Compare the first and third rows. Each check has at least one row where a client is connected when it finishes. A reviewer can defend the count of **at least two** without being able to name even one check that certainly belongs to it.

The difference matters for a claim that the worker recorded a finish in every slot of the gap. The first history leaves slot 4 empty. It is also possible to leave slot 3 or slot 5 empty. Evidence that no check finished in *two* of these slots would contradict the assumptions. Review the time bounds, capacity and identity of the five checks before drawing a conclusion from conflicting records.

## 3. How many histories fit?

First set E aside. Choose two of 2, 3, 4 for A and B, and two of 4, 5, 6 for C and D. There are nine pairs of choices. Four use slot 4 twice because each pair has two ways to include it. The five remaining choices appear below.

| Slots for A and B | Slots for C and D | Gap slots occupied before E | Available slots for E |
| --- | --- | --- | --- |
| 2, 3 | 4, 5 | 3, 4, 5 | 1, 6, 7, 8 |
| 2, 3 | 4, 6 | 3, 4 | 1, 5, 7, 8 |
| 2, 3 | 5, 6 | 3, 5 | 1, 4, 7, 8 |
| 2, 4 | 5, 6 | 4, 5 | 1, 3, 7, 8 |
| 3, 4 | 5, 6 | 3, 4, 5 | 1, 2, 7, 8 |

Each row permits two orders of A and B, two orders of C and D and four positions for E. That makes 16 histories per row and 80 in total.

- In the first and last rows all three gap slots are already occupied. This accounts for 32 histories with three finishes in the gap.
- In each middle row only one of the four positions for E fills the remaining gap slot. That adds 3 × 4 = 12 histories with three finishes. The other 3 × 4 × 3 = 36 histories have two.

The count is three in 44 histories and two in 36. To interpret 44/80 as a probability we would need grounds for weighting these histories equally. The time records alone supply none.

## 4. Which slots should the reviewer ask about?

Suppose the operator can answer a question about **one slot** at a time from a fuller record. All answers concern the same history. The reviewer wants to establish the exact count in the gap with as few questions as possible in the worst case.

### Two questions chosen in advance can fail

Even if the operator can name the check in a slot, any two slots leave at least one of 3, 4, 5 unexamined. Call that slot G. They also leave at least one of 1, 7, 8 unexamined. Call it X.

In the middle three rows of the table, the first four checks leave respectively 5, 4 and 3 free. Select the row that leaves G free. Assign A through D in any allowed order for that row. Put E in G in one history and in X in the other. The two requested replies agree, yet the counts differ. Three questions chosen in advance suffice by checking 3, 4 and 5.

### Start in the middle

If the reviewer can choose the second slot after hearing the first answer, ask about **slot 4** first.

| Answer for slot 4 | What follows | Next question |
| --- | --- | --- |
| Empty | Slots 3 and 5 must both be occupied. | None. The count is two. |
| E | A and B must occupy 2 and 3. C and D must occupy 5 and 6. | None. The count is three. |
| A or B | C and D must occupy 5 and 6. Slots 4 and 5 already count. | Was slot 3 occupied? |
| C or D | A and B must occupy 2 and 3. Slots 3 and 4 already count. | Was slot 5 occupied? |

On the last two branches a yes means three and a no means two. At most two questions suffice. A single question cannot always settle the count, as the construction for two fixed questions also shows.

The reviewer can even use three possible first replies. Keep *empty* and *C or D*. Combine *E* with *A or B* and ask about slot 3 for that group. When E is in the middle, slot 3 is always occupied. This costs a second question in that case but avoids identifying the check.

### If the operator may report only occupied or empty

Now the answer describes only whether a slot contains a finish. Let the reviewer choose the second slot in response to the first. Consider replies saying *occupied* for any question about slots 2 through 6 and *empty* elsewhere.

These replies are possible. The second history in section 2 fits them. After any two questions take the same G and X as above. The history with E in G occupies exactly 2 through 6. Moving E to X preserves both replies. The reviewer would therefore have asked the same second question in both histories and still could not distinguish them.

Three questions are again necessary in the worst case. The cost depends on what the operator can disclose. If a reliable count for the whole gap is available and permitted, one aggregate answer suffices under a different rule.

## 5. What can overturn the conclusion?

**A third client.** A browser was also connected during slot 4 only. The interval with nobody attached now consists of slots 3 and 5. At least one of them must have a finish because the original gap contained at least two. The first history in section 2 gives two. The assignment A=2, B=3, C=4, D=6, E=1 gives one. If the browser instead covered both 3 and 4, that same assignment gives zero.

**More capacity.** Restore the original two clients but allow two finishes in a slot. Put A and B in 2, C and D in 6 and E in 1. All five can now finish with a client connected. One worker or a slow average rate alone cannot justify the original limit of one finish per slot.

**Other evidence.** A replayed notice can count the same finish twice. A replacement attempt can finish after the old one stopped. A reader who cannot see some events may get the same answer for a hidden finish and a genuinely empty slot. In each case the basis for using the five-check table needs fresh support.

A defensible report under the original assumptions is “At least two of the five checks finished during the three slots when neither client was connected. Whether a third check finished then is uncertain.” Even three finishes cannot establish continuous activity between them. A worker could complete checks while the host was unavailable to receive new work. Whether the workbook passed, was published or reached its recipients remains a separate inquiry.

## Related reading

- [Acceptance and the lifetime of work](01-Acceptance-and-work-lifetime.md) separates the original duty from the survival of a worker.
- [Execution placement and shared capacity](../03-Execution-placement/01-Placement-and-capacity.md) examines which resources a task actually needs.
- [What a progress indicator measures](../../04-Desktop/02-Feedback-and-error-recovery/08-What-a-progress-indicator-measures.md) tests the relationship between counts and elapsed time.
- [Choosing the next review question](../../05-Mobile/02-Constrained-participation/07-Choosing-the-next-review-question.md) considers what happens if two answers refer to different versions.
- [Decision times and clock uncertainty](../../05-Mobile/02-Constrained-participation/06-Decision-times-and-clock-uncertainty.md) examines whether the records share a time basis.
