# Comparing time to a usable result

**A lower median can go with a longer wait on most of the same requests.** Even the direction of the change for a typical request can be lost when a report keeps each set of times but drops the correspondence between requests.

Consider two ways to prepare the same five statistical extracts. Each extract must cover the selected areas and periods, preserve its units and pass the same checks before the analyst can use it. The numbers below are invented elapsed seconds. They describe this finite set of requests. They give no estimate of the next reader's wait.

## Contents

1. Decide which event ends the wait.
2. Compare the two medians and the five changes.
3. Recover what was known at a deadline.
4. Bound a rank when some times are missing.
5. Check whether observation changed the outcome.

## 1. When does the wait end?

Start the clock when an eligible request is accepted. Stop it at the first instant the analyst can use the complete, verified extract. Count waiting, recovery and delivery whenever the analyst needs them. Preserve the request's original start if another attempt takes over. A second attempt starting at second 9 and finishing at second 13 took four seconds of its own. The reader waited thirteen.

For a different question, measure the calculation alone. If a valid result is ready at second 7 and delivery takes six more seconds, the calculation can meet a ten-second limit while the reader misses it. A correct refusal at second 2 can satisfy a test of the refusal rule. It supplies no extract.

Compare [equivalent work](01-Equivalent-work-and-reuse.md) under the stated access, starting state and endpoint. If A constructs a reusable table and B starts with that table, the difference can answer a question about a later use. A claim about the first use requires the construction cost as well. Repeating the measurements in the same order can preserve that advantage.

## 2. Which requests got faster?

Keep each row together. Let a positive change mean a longer wait with B. All ten results qualify.

| Extract | A | B | B minus A |
| --- | ---: | ---: | ---: |
| 1 | 10 | 11 | +1 |
| 2 | 20 | 21 | +1 |
| 3 | 30 | 31 | +1 |
| 4 | 40 | 5 | −35 |
| 5 | 50 | 6 | −44 |

A's middle time is 30. B's sorted times are 5, 6, 11, 21 and 31. Its middle time is 11. The **difference between medians** is −19 seconds. It answers a question about two distributions.

Now sort the five changes. The middle of −44, −35, +1, +1 and +1 is **+1 second**. B helped two readers and delayed three if each reader requested one extract. The two large gains dominate the sum. Across the five readers the total falls from 150 to 74 reader-seconds. If requests overlap, that saving of 76 reader-seconds need not shorten the time until the last reader finishes by 76 seconds.

Suppose the report lost the extract labels. Assign B's times in ascending order to extracts 1 through 5 instead. The changes become −5, −14, −19, −19 and −19. The same two medians and the same total now coexist with **five** improvements. An analyst cannot reconstruct which comparison occurred by sorting each column. The pairing is evidence.

Even without the labels, both 5 and 6 beat every A time. So at least two improvements are certain, and the original table attains that lower bound. Pairing is essential for a claim that a majority improved.

## 3. What did the deadline establish?

Use a separate trial. Keep A's five known times. For B, extracts 4 and 5 became usable at seconds 5 and 6. An authoritative observation establishes that none of the first three was usable by second 12. Observation stops there. The work may continue. Treat delivery exactly at a deadline as on time.

| Deadline | A on time | B certainly on time | B possibly on time, including certainties |
| --- | ---: | ---: | ---: |
| 5 | 0 | 1 | 1 |
| 10 | 1 | 2 | 2 |
| 12 | 1 | 2 | 2 |
| 25 | 2 | 2 | 5 |
| 50 | 5 | 2 | 5 |

At 12 seconds B has a definite lead. At 25 it could tie A or beat it. At 50 it can at best tie. Omitting the three unfinished requests would turn two of five into two of two. Treating all three as delivered at second 12 would claim five of five against direct evidence.

Change the observation. Suppose the connection for extract 1 vanished at second 8, when it was still pending. No one can establish its state at second 12. The count for B at 12 is now between two and three. If the endpoint were a receipt on that very connection and there were evidence that delivery could occur only through it, the loss could have a different implication. A [missing progress indicator](../../04-Desktop/02-Feedback-and-error-recovery/08-What-a-progress-indicator-measures.md) alone cannot settle this.

## 4. Can we recover the middle time?

Return to the complete observation through second 12. For illustration, suppose completion is recorded at whole seconds and every request eventually succeeds. The three unknown B times are at least 13. The median of all five is the earliest of those three. With times 13, 14 and 15 it is 13. With 41, 51 and 61 it is 41. The same partial evidence permits a lower or a higher median than A's 30. There is no finite upper bound without more information. With continuous time the median need only exceed 12.

For a finite set of requests, give each time its earliest and latest permitted value. For the *k*th smallest time, sort the lower endpoints and take entry *k* counting from one. Do the same for the upper endpoints. These two entries bound the requested rank.

To see why, let the lower entry be *l*. Fewer than *k* lower endpoints lie strictly below *l*. At most that many actual times can lie below it. For the upper entry *u*, at least *k* upper endpoints are at most *u*, so at least that many actual times are at most *u*. Equal times cause no difficulty. For a deadline count, include every request whose upper endpoint is within the deadline in the lower count. Include every request whose lower endpoint is within it in the upper count. Use these rules for closed bounds. For an open lower endpoint equal to the deadline, that request cannot meet it.

The bounds are attained if all earliest times can occur together and all latest times can occur together. Shared constraints can prevent this. Suppose each of the three unfinished extracts could individually finish at 13, but a single delivery channel can release at most one per second. By 13, at most one more can arrive. That makes three on time in total, even though each of the five could individually arrive by then. The fourth result must wait until at least 14.

If a service stops permanently without delivering an extract, there is no finite time to that result. Keep the failure count. One explicit convention places such requests after every finite completion when asking when the third of five results became usable. If only two ever qualify, that milestone is never reached. A median calculated only among successes answers a narrower question. A penalty for failure would introduce a separate judgment about the cost of going without the extract.

## 5. Did the check help finish the work?

A stored table should reflect seven accepted changes. The reader opens it and reports all seven. Consider two histories.

| Before opening | What opening did | What inspection found |
| --- | --- | --- |
| Seven changes applied | Checked the current table | Seven applied |
| Five changes applied | Applied the last two, then checked | Seven applied |

The last column settles a question about the state after opening. To establish readiness beforehand, retain an observation from before the update or grounds excluding such an update. To measure time to usability after a restart, include any required catch-up. To measure how often the table was ready before opening, keep the two histories separate.

There is a converse problem. A check asks whether applying the last change a second time preserves the table. An unchanged table can follow a safe repeat or a skipped repeat. The result needs evidence that the second application actually ran, as well as comparable observations on both sides. A timer around an omitted action can be extremely short.

For each reported gain, identify the requested endpoint, the original requests and their attempts, which observations establish the endpoint, the statistic and denominator, and what remains unknown. Publishing only the successful times can leave a reader unable to tell whether a quicker service or a smaller population produced the gain.

## Related reading

- [Which checks did an earlier stop hide?](06-Failures-hidden-by-an-earlier-stop.md)
- [How does a missing prediction change a ranking?](../../02-Forecast/01-Assumptions-and-information-sets/03-Rankings-with-missing-forecasts.md)
- [Which recovery point can meet the deadline?](../../03-Engine/02-Coordination-and-failure-models/05-Recovery-points-and-deadlines.md)
