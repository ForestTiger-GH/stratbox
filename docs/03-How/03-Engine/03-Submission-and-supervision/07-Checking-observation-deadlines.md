# Checking observation deadlines

A correction is visible for three minutes. A reading can capture it and still leave too little time for the required decision. **Test the latest time for a useful result against the actual visits and all remaining work.**

**Target Engine procedure.** Apply this to a [watch](06-Establishing-and-moving-a-watch.md) that owes an observation, retained material, qualified result or delivery within a time condition. Times and release behavior below are illustrative. No particular publisher or service interval is assumed.

## Contents

1. Work back from the event the user needs.
2. Check whether a change can be seen.
3. Compare five equally frequent schedules.
4. Recalculate the gap after a failed visit.
5. Give a defensible account of timeliness.

## 1. Which event must occur by the deadline?

**A1 · Name the last required act.** Under [QK-01](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#1-what-was-promised-by-the-deadline) distinguish a visit attempted, change actually observed, exact material retained, eligibility established and qualified result received. For [MC-07](../../../02-What/03-Engine/03-Case-and-job-outcomes/07-Missed-checks-and-coverage.md#4-a-delivery-deadline) state the clock, time zone, endpoint rule, precision, observation cutoff and source of each time judgment. A report generated at 11:58 can still miss a receipt deadline at noon.

Work back from the required event. For each necessary predecessor subtract the allowed maximum delay after it, preserving a strict endpoint if applicable. Count serial delays together. For independent concurrent prerequisites allow enough time for the last required branch and any later combination. Include queueing, capacity conflicts and any necessary human answer. An unbounded mandatory delay prevents an unconditional latest-start guarantee. Check [the joint capacity](02-Dispatching-and-rescheduling-work.md) at the time choices must be made.

## 2. Can the available visits see the change?

**A2 · Qualify the observation.** For [QK-02](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#1-what-was-promised-by-the-deadline) and [MC-02](../../../02-What/03-Engine/03-Case-and-job-outcomes/07-Missed-checks-and-coverage.md#1-the-expected-work) establish the actual source representation and audience, relevant edition, comparison rule, time observed, freshness and any reliable historical access. A successful connection can return an earlier listing. A usable listing need not contain the body or prove its eligibility. An unchanged date can conceal changed contents.

For [MC-03](../../../02-What/03-Engine/03-Case-and-job-outcomes/07-Missed-checks-and-coverage.md#2-an-unseen-correction) identify the last adequate observation before a gap and the next adequate one after it. Include missing evidence at the start and end of the promised window. When a source offers only the current version and a change could appear for an arbitrarily short time, separated visits alone cannot promise detection of every change. Require a supported lower bound on visibility with adequate sampling or a sufficient history. Unknown edge coverage limits the corresponding claim.

## 3. Does an interval of five minutes suffice?

**A3 · Check actual phases.** For [QK-03](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#2-can-equally-frequent-checks-give-different-results) assume fresh instantaneous visits, visibility from minute 8 inclusive to minute 11 exclusive and exactly two minutes to qualify a retained capture. The decision requires qualification strictly before minute 11. A useful reading must occur at or after 8 and strictly before 9. Try every whole-minute phase of a five-minute schedule.

| Visits | First detected | Qualified | Action before 11 |
| --- | ---: | ---: | --- |
| 0, 5, 10 | 10 | 12 | Too late |
| 1, 6, 11 | None | Unavailable | No |
| 2, 7, 12 | None | Unavailable | No |
| 3, 8, 13 | 8 | 10 | Yes |
| 4, 9, 14 | 9 | 11 | Too late |

For [QK-04](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#2-can-equally-frequent-checks-give-different-results) report three detections and one timely result in these five schedules. This enumeration is no estimate of real detection probability. Changing the decision deadline to include 11 would admit the last schedule as well. If the exact capture at 10 survives, qualification at 12 can still support a historical question. The observation at 10 cannot by itself establish the then-current issue at 12.

## 4. Which gap survives a failed check?

**A4 · Inspect actual success times.** Under [QK-05](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#3-which-gaps-matter-if-a-check-fails) take a closed interval with fresh instantaneous observations at both ends. Assume changes are distinguishable, entirely within the interval, visible from their start inclusive to end exclusive. Order the adequate observations and compute every consecutive gap. A change missed throughout must start strictly after one observation and end at or before the next. Its duration must therefore be strictly less than that gap. A duration at least the longest gap cannot escape under these conditions.

For [QK-06](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#3-which-gaps-matter-if-a-check-fails) remove the failed visit itself, then compare the neighboring successes again.

| Planned and initially adequate visits | Largest gap | Actual successes after losing minute 5 | New largest gap |
| --- | ---: | --- | ---: |
| 0, 2, 5, 7, 10 | 3 | 0, 2, 7, 10 | 5 |
| 0, 2, 5, 8, 10 | 3 | 0, 2, 8, 10 | 6 |

A five-minute change visible from 3 to 8 exclusive is seen at 7 in the first case and can escape the second entirely. If time uncertainty allows different visit orders or gap lengths, use the adverse permitted case before promising coverage. A failed visit at a window endpoint can invalidate the boundary assumption itself.

## 5. What can be reported?

**A5 · Keep the populations separate.** Under [QK-07](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#4-what-can-the-observer-report) report expected occasions, attempts, adequate observations, known changes, confirmed misses, unresolved intervals and the actual timeliness of the required stage. Include the scope of any exclusions. Delays among detected changes alone cannot describe undetected ones. If the change population is unknown, withhold an exhaustive rate.

For [QK-08](../../../02-What/03-Engine/03-Case-and-job-outcomes/13-Detection-and-qualification-deadlines.md#4-what-can-the-observer-report) use [the missed-visit account](08-Accounting-for-missed-visits.md) to distinguish the following findings.

- An authorized current check establishes a present observation within its scope.
- A verified retained issue can establish an earlier change and its contents.
- A later receipt can show that a handoff happened before a deadline even when the recipient had yet to supply that evidence at the earlier cutoff.
- A late calculation or handoff remains late even when a full history is restored.

**Design limits.** Required event, timing basis, edge coverage, evidence strength and distinction between detection and use are FIXED. The observation maintainer has a BOUNDED_OPEN choice of visit phase and use of authorized historical retrieval when both meet the actual promise. Test the five phases, a failed endpoint, a stale page and a correction without a date change. Reassess coverage after changes in visibility or delay. Keep earlier gaps visible.
