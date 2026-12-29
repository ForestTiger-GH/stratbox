# Eligibility at the time of use

At noon a client finds one ready provider. At one the client receives permission to use it. Did the client ever have a usable route? The provider might have remained ready. It might also have stopped at half past twelve and stayed unavailable. The two observations fit both histories.

The distinction affects a new request, a long operation and the interpretation of a past receipt differently. The models below assume explicit rules for each use. They do not prescribe a clock, a provider technology or a universal duration for permission.

## Contents

1. Identify the exact operation, binding and grant.
2. Find an instant common to three continuous intervals.
3. Test an interrupted service and an uncertain clock.
4. Distinguish eligibility to start, to finish and to continue.
5. Establish what an earlier refusal or success actually tested.

## 1. Three facts about one operation

Take a client that needs to read a specified edition through one approved route. A **binding** selects a provider in a role for a resource scope. Here the client requires three conditions.

| Condition | Question | Example of insufficient evidence |
| --- | --- | --- |
| B. Valid binding | Which provider, implementation and resource are selected for this operation? | A package of the same name is visible in a second location. The session may still use the earlier one. |
| R. Usable capability | Can that provider perform the required operation with the guarantees needed for this use? | A catalog responds. Opening an individual edition or reading it within a size bound can still fail. |
| G. Applicable grant | May this actor perform this operation with these resources for this purpose? | The actor may read a summary. Full retrieval, retention, export or a change to the collection can have different conditions. |

Assume for this example that all three are required and together satisfy the entrance rule. Establish that each concerns the **same proposed use**. Readiness of provider A and permission to use B cannot justify an operation through A even if the two implementations return equal values. A binding can survive temporary unavailability. Conversely a service that is still reachable can cease to be the selected provider.

## 2. Continuous intervals

Suppose authoritative evidence places each condition on a single continuous interval of one common time scale. The left endpoint is included and the right excluded.

| Condition | Interval |
| --- | --- |
| B. Binding | [11:00, 13:00) |
| R. Readiness | [10:00, 14:00) |
| G. Grant | [12:00, 16:00) |

The latest start is noon. The earliest end is 13:00. All three hold together from noon up to, but excluding, 13:00. A request at 12:45 meets the three entrance conditions. One at 13:00 misses the binding, even though readiness and the grant continue. If the grant instead began at 13:00 the intervals would have no common instant.

For any finite collection of such nonempty intervals, **overlap of every pair suffices for common overlap**. Take the interval starting last and the one ending first. Their overlap puts the latest start strictly before the earliest end. If they are the same interval its positive length gives the same conclusion. Every interval therefore contains that latest start.

A small check illustrates how often the length matters within a constructed set. Allow endpoints 0, 1, 2, 3 and 4. Each condition has ten possible nonempty intervals. For three labeled conditions there are 1,000 assignments.

| Length shared by all three | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- |
| Assignments | 558 | 340 | 87 | 14 | 1 |

To reproduce the table, count the assignments with length at least d for d from 1 to 4. Fix the latest start a between 0 and 4 − d. There are (a + 1)³ − a³ ordered triples of starts with that maximum. Each end can independently take any of 5 − a − d values from a + d through 4. Multiply by the cube of that count and sum over a. The results are 442, 102, 15 and 1. Thus 442 allow some shared time but just 102 allow at least two units together. The counts measure logical possibilities under the chosen grid. They say nothing about actual availability.

## 3. Interruptions and uncertain observation

Divide time into three consecutive unit spans, numbered 0, 1 and 2. Suppose the binding holds over 0 and 1, the grant over 1 and 2, and the provider is ready over 0 and 2. Each pair overlaps.

- In span 0 the provider is ready and bound, without the grant.
- In span 1 the binding and grant agree, while service is interrupted.
- In span 2 the grant and readiness coincide after the binding ends.

There is no eligible instant. The readiness set has a gap, removing the premise behind the interval proof. Two successful probes at the ends of the observation period are compatible with exactly this gap. A claim of persistence needs additional evidence about the intervening period.

Small clock differences can matter even for continuous service. Suppose the binding appears to end at 13:00 and permission appears to begin at 12:59. Each recorded boundary may be one minute early or late on a shared reference clock. Assume readiness spans the entire period. The binding could end at 12:59 while the grant starts at 13:00. It could also end at 13:01 with the grant starting at 12:58. The first history gives no overlap, the second gives three minutes. The displayed one-minute margin settles neither. A common authority ordering the relevant acts can resolve some timing questions without establishing elapsed duration.

## 4. At which point must a condition hold?

Return to the first example. A request starts at 12:45, completes at 13:15 and produces a result. What follows depends on the rule for the operation.

| Rule under consideration | Consequence |
| --- | --- |
| Admission selects the exact edition and allows an already admitted read to finish under retained terms. | The three admission conditions hold. Check that the retained right actually applies to this request and that the required material remains available. |
| All three conditions must hold at the final effect. | The old binding no longer qualifies at 13:15. Admission alone cannot justify the effect. |
| All three must hold throughout the operation. | The operation extends beyond the common interval. A break followed by restoration could also violate this rule even if both endpoints passed. |
| The request has a read followed by a separate publication. | A valid read can survive. The publication needs its own binding, permission and evidence at the required point. |

A separate check just before an effect can become stale before the effect occurs. For a promise tied to that instant, establish the order between a change of authority and the effect, or identify a guarantee that preserves eligibility through it. A technical success cannot settle whether the action was permitted. An unauthorized effect can still be real.

A receipt for the earlier operation can remain useful after the grant expires. Permission to inspect that receipt, authority to start a fresh read and the ability to settle a prior interrupted write are three further questions. Selecting a substitute for future work alone resolves none of them.

## 5. The first distinction a check can see

Suppose a client requires a unique binding before checking provider health. With two matching offers it refuses selection. Taking one service offline can leave the same ambiguity. That refusal gives no evidence that the client evaluated health, compared the requested edition or enforced a grant.

For a more precise test begin with one matching selection and an eligible read. Hold the material and operation fixed. Change the grant so it expires just before the point being tested. Compare with expiry just after it. If both attempts instead stop at an invalid request parameter, the intended distinction remains untested. Similarly, a successful listing followed by a failed resource opening gives a narrower result than a missing provider.

Keeping evidence for every instant can be costly or impossible. A short point check can answer a question about a particular observed response. A settled receipt can answer a question about the past. A claim of continuous eligibility needs reliable duration evidence for every required condition, with interruptions, replacements and clock uncertainty accounted for. Reopen the conclusion when the relevant point, scope, continuity guarantee or provider changes.

## Related reading

[Provider compatibility for a specific use](01-Provider-compatibility-for-a-specific-use.md) · [Independent use and required evidence](02-Independent-use-and-required-evidence.md) · [Replacement after an interrupted transfer](../02-Provider-guarantees-and-limits/01-Replacement-after-an-interrupted-transfer.md)
