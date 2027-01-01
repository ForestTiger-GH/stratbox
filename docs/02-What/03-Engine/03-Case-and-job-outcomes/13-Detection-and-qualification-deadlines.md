# Detection and qualification deadlines

A correction is visible from minute eight until minute eleven. An observer captures it at minute ten and needs two more minutes to qualify it. **That observation can support a historical review while arriving too late for a decision during the correction.**

**Target definition QK-1.** Proposed Engine obligations when time matters to an accepted observation. The following visits are hypothetical and establish no operating interval for any publisher.

## Contents

1. What was promised by the deadline?
2. Can equally frequent checks give different results?
3. Which gaps matter if a check fails?
4. What can the observer report?

## 1. What was promised by the deadline?

**QK-01 · Event.** Distinguish attempting a check, observing a change, retaining the exact material, establishing eligibility and delivering a qualified result by the user's deadline. Identify the latest allowable time at each required stage under [QA-07](../../01-Stratbox/02-Publisher-coverage/26-Release-stages-and-revised-dates.md). Report what can overlap, what must follow and which delays are unknown.

**QK-02 · Detectability.** Establish the representation and audience in which an event is distinguishable, the period it can remain visible, evidence freshness and whether a complete history can be read later. An unchanged date cannot establish detection of a body-only revision. A latest-copy source with arbitrarily short appearances cannot guarantee detection from finitely many separated visits alone.

## 2. Can equally frequent checks give different results?

**QK-03 · Example.** Assume successful instantaneous reads five minutes apart. The changed version is visible from minute 8 inclusive to minute 11 exclusive. Each captured version is retained and takes exactly two minutes to qualify. A user needs the result strictly before minute 11.

| Visit times | First changed reading | Qualified at | Timely |
| --- | --- | --- | --- |
| 0, 5, 10 | 10 | 12 | No |
| 1, 6, 11 | None | Unavailable | No |
| 2, 7, 12 | None | Unavailable | No |
| 3, 8, 13 | 8 | 10 | Yes |
| 4, 9, 14 | 9 | 11 | No |

**QK-04 · Inference.** Three schedules detect the correction. Only one supports the required use. Qualification at minute twelve can still support a history of the captured edition. Without a later observation, the reader at twelve cannot infer from the reading at ten whether the correction is still current.

## 3. Which gaps matter if a check fails?

**QK-05 · Bound.** For fresh instantaneous observations at both ends of a closed window, use the longest gap between successful observations. A distinguishable episode contained in the window, visible from its start up to but excluding its end, cannot escape if its duration is at least that gap. A shorter one can escape in a sufficiently long gap. Apply [MC-03](07-Missed-checks-and-coverage.md) where these assumptions fail.

**QK-06 · Loss.** Visits at 0, 2, 5, 7, 10 have gaps 2, 3, 2, 3. Visits at 0, 2, 5, 8, 10 have gaps 2, 3, 3, 2. Both have a normal maximum of three. Losing minute five gives gaps of five and six respectively around that visit. Identify the actual failed occasions and reassess the promised coverage.

## 4. What can the observer report?

**QK-07 · Timing evidence.** Report due occasions, attempts, adequate observations, known changes, known misses, unresolved intervals and timeliness against the stated purpose. A delay measured only on detected events excludes missed ones. If the total number of changes is unknown, avoid an exhaustive detection rate.

**QK-08 · Recovery.** Identify what later inspection can recover under [QL-03 through QL-05](14-The-duty-after-a-missed-visit.md). A reliable history can establish intervening changes while leaving the earlier decision late. A current status read, archived issue and proved timely delivery answer separate questions.
