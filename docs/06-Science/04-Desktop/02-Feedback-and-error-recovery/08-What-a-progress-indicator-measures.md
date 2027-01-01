# What a progress indicator measures

**Two of four commands complete can mean that 20% or 80% of the execution time has elapsed.** The count can be accurate in both cases. To judge a deadline, identify the attempt, what the total includes and how the remaining commands consume time.

This article uses a small model of sequential work, then varies the population, the schedule and the observation. It distinguishes evidence about progress from evidence about a calculated amount or its delivery.

## Contents

1. Decide which work the fraction describes.
2. Recover the time range behind a half-full bar.
3. Use an elapsed time to test a deadline.
4. Challenge a changing total and a smooth transition.
5. Check what remains after completion.

## 1. Which four commands?

An analyst has two attempts called *June comparison*. Attempt 17 used the first edition. Attempt 18 checks a correction. The details still show attempt 17 when a report arrives for attempt 18.

Suppose the report for 18 means *two commands completed out of four planned*. To read it as half of a fixed list, establish that the four are the complete list for this attempt and that each completion counts a distinct member once. Ask which outcomes qualify. A skipped command can be settled for scheduling purposes while a required amount remains missing.

| Reading | Question it answers | Additional evidence needed |
| --- | --- | --- |
| Two of four commands completed | How many work items have the recorded status? | The time and resource cost of the remainder. |
| Two of four requested months available | How much of the requested population is covered? | The identities, comparable basis and usability of those months. |
| Two of four files acknowledged | How many transfers have a matching acknowledgement? | What each receipt establishes and which edition reached each recipient. |

Even the middle count can mislead. Two months may suffice for a comparison of specified endpoints and fail to support a four-month average. One command can supply many months. Another can check an input without producing any observation.

## 2. A half-full bar

Assume four commands run one after another with no waiting, retries or final work. Each takes exactly 1, 2, 3 or 4 minutes. Allow every ordered combination. Observe the instant the second command finishes.

Write p for the minutes already spent and r for the minutes still needed. The completed share of the command count is 2/4. The elapsed share of the eventual duration is p / (p + r).

- Durations 1, 1, 4, 4 give 2 / (2 + 8) = 20%.
- Durations 4, 4, 1, 1 give 8 / (8 + 2) = 80%.
- Equal costs give 50%. Unequal costs can do so too. Durations 1, 4, 2, 3 have equal sums on the two sides.

The first pair can take 2 to 8 minutes, as can the last pair. The extremes above are therefore attainable bounds. To see how often the count and elapsed shares agree in this finite collection, count the ordered pairs that produce each sum.

| Minutes for a pair | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Ordered pairs | 1 | 2 | 3 | 4 | 3 | 2 | 1 |
| Equal sums on both sides | 1 | 4 | 9 | 16 | 9 | 4 | 1 |

For five minutes the pairs are (1,4), (2,3), (3,2) and (4,1). Any of the four can precede any of the four, giving 16 equal cases at that sum. Across all sums there are 44 equal cases out of 4⁴ = 256. Exchanging the two halves pairs every shorter first half with a longer one. Each group has (256 − 44) / 2 = 106 cases.

These counts describe the possibilities in the model. A probability of missing a deadline would need evidence about which workloads occur and how their costs are related.

## 3. Five minutes elapsed, five minutes left

Now suppose the clock reads five minutes exactly at the second completion. The deadline is ten minutes from the start, including a finish exactly on time. Four ordered first pairs fit the observation. Each leaves sixteen possible last pairs.

The remaining time still ranges from two to eight minutes. The elapsed share ranges from 5/13 to 5/7. The finish lies between minute 7 and minute 13. A deadline before minute 7 is impossible under the assumptions. A deadline at minute 13 is sufficient for execution.

For minute 10, the remaining pair must total at most five. The table gives 1 + 2 + 3 + 4 = 10 qualifying pairs. Of 64 compatible histories, 40 meet this deadline and 24 miss it. The same observed count and elapsed time allow both conclusions.

**One scheduling fact can settle the question.** If the last two commands can start together immediately on separate resources and keep their original durations, the slower one takes at most four minutes. Both finish by minute 9. Add a required two-minute check after both finish and the latest finish moves to minute 11. A shared resource, a late observation or a retry changes the calculation again.

## 4. A rising count and a falling fraction

Suppose an estimate of four commands becomes eight when the next stage is inspected. At the same time the completed count rises from two to three. The two displayed fractions fall from 50% to 37.5%. On the revised list, if the original two also count, the earlier share would have been 25%. A rule that never lets the displayed fraction fall would hide this change of basis.

An unchanged denominator can hide a replacement too. Replace one completed item with a newly required item. Four slots still exist. The old completion does not cover the replacement. Conversely a total of zero provides no ordinary fraction. A statement that the task requires no commands needs its own support.

Consider an animation between one and two completions out of four. It may pass through 37%. With indivisible commands and this fixed list only 0%, 25%, 50%, 75% and 100% can be observed as exact count fractions. A drawn intermediate value can stay below the latest observation and still have no corresponding measurement.

The same trap occurs in the result. In a first edition, cumulative March and June values are 100 and 260 for A, 90 and 240 for B. On compatible bases the second-quarter amounts are 160 and 150. A exceeds B by 10. Change March A to 130. If June includes that revised first quarter on the same basis, the new difference is (260 − 130) − 150 = −20. A smooth transition crosses zero. Neither edition reports equality or a date when it occurred. Without support for the revised basis, even the second endpoint is unestablished.

## 5. What can be said after the bar disappears?

A static report might read *Attempt 18 · two of four commands complete · observed at minute five · execution outcome pending*. That wording still works when movement is disabled. A stale copy can describe an earlier observation accurately. A cancellation request adds a fact about the request. Confirmation of cancellation requires a result.

For a stronger test, imagine a display that always shows *queued* and then *running* on a fixed schedule after a press. Reject the parameters, finish before the scheduled start, or lose contact after sending. The same animation makes an unsupported running claim in each case. An immediate indication that the control was pressed can coexist with uncertainty about submission. If twenty updates are grouped into one visual change, check whether a warning among them is still recoverable. The final count can be right even when that warning has disappeared.

Try three histories that can remove an indicator. The job finished before the first progress observation. The observer lost contact. The reader switched to attempt 17. To distinguish them, first recover the original attempt and last observation, then seek an authorized outcome for that attempt. A later notice about another attempt cannot settle it.

Even a confirmed finish by minute nine leaves the quarter, coverage, publication and receipt to check separately. A reviewer who can see only a qualified outcome may lack access to the underlying counts. Keep that limit with the conclusion. Repeating the work would create another history.

## Related reading

- [Reading position after a refresh](07-Reading-position-after-a-refresh.md) explains why the same coordinate can lead to another attempt.
- [Quarterly flows from cumulative amounts](../../01-Stratbox/01-Economic-measurement/01-Quarterly-flows-from-cumulative-amounts.md) tests the two endpoints.
- [What a reduced chart preserves](../01-Analytical-interaction/07-What-a-reduced-chart-preserves.md) distinguishes visible points from possible histories.
- [Acceptance and work lifetime](../../03-Engine/01-Authority-and-work-lifetime/01-Acceptance-and-work-lifetime.md) separates a local action from accepted work.
- [Delivery by a deadline](../../03-Engine/01-Authority-and-work-lifetime/05-Delivery-by-a-deadline.md) follows the evidence from jobs to their recipients.
- [What was known about five requests at a deadline?](../../01-Stratbox/05-Reproducibility-and-cost/10-Comparing-time-to-a-usable-result.md#3-what-did-the-deadline-establish)
