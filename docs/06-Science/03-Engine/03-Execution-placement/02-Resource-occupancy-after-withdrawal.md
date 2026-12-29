# Resource occupancy after withdrawal

An analyst stops waiting for a refresh and immediately requests another one. The work list shows just one active request. **Three operations can still be occupying execution places for that one name.** The count that determines whether a new operation fits is the number of places held at the time of acquisition.

This analysis concerns a shared execution environment. A place can represent a worker, an exclusive connection or a permit for a costly computation. The example uses one interchangeable resource at a time. It needs no assumption about the operating system, the client or the physical location of the worker.

## Contents

1. Identify which demand ended and which resource it held.
2. Model four successive operations.
3. Derive the peak and the total occupancy.
4. Test a change in ordering at the same instant.
5. Compare a repeat, a shared observation and a delayed start.

## 1. Demand, work and release

Suppose two consumers need the same observation. They can share one physical read if the source, edition, timing and permissions allow it. When one withdraws, the other may still need the read. Counting two executions from the two requests overstates use. Charging the remaining consumer for a second read would make the same mistake.

Now suppose the last consumer withdraws. The worker could still be waiting for a response, closing a stream or resolving whether an effect happened. The environment might cease offering that work to new consumers immediately. If a later demand starts a new operation under the same name, the earlier operation can hold a resource until final release. Call each distinct execution a generation.

An accepted stop, loss of a waiting client, removal from the set of available operations and release of the resource answer different questions. Withdrawal while queued can avoid any attempt. A completed answer can also remain available from retained data after its worker has left. A claim about capacity therefore needs the acquisition and release events of the resource in question.

## 2. Four starts with no simultaneous demand

Start four generations at times 0, 2, 4 and 6. Each serves one demand that ends one tick after the start. Give each generation one execution place from its start until release. Let the additional delay from withdrawal to release be independently 0, 1, 2, 3 or 4 ticks. Assume for now that no capacity limit prevents a start.

With start s and delay d the place is held from s inclusive to s + 1 + d exclusive. Release comes first if another acquisition falls exactly at that endpoint. The four delays give 625 ordered schedules. They describe possibilities under the model, with no assumptions about the likelihood of each delay.

For example, let the delays be 4, 2, 0 and 0. The releases occur at 5, 5, 5 and 7. During the interval from 4 to 5 the first two demands have already ended. Both workers are still present alongside the third. Total use is 5 + 3 + 1 + 1 = 10 place-ticks. A place-tick means holding one place for one tick.

## 3. Peak capacity and accumulated cost

The count can rise only at a start. A generation lasts at most five ticks, so the first has left by the fourth start. Four simultaneous holdings are impossible here.

| Peak places | Schedules | Least place-ticks | Most place-ticks |
| --- | ---: | ---: | ---: |
| 1 | 40 | 4 | 11 |
| 2 | 450 | 6 | 18 |
| 3 | 135 | 10 | 20 |

For a peak of one, each of the first three delays must be zero or one. The fourth is free. This gives 2 × 2 × 2 × 5 = 40 schedules.

Three places are held at time 4 if the first delay is four and the second is at least two. The last two delays are free, giving 75 schedules. At time 6 the same condition applies to the second and third delays, also giving 75. For both peaks the first two delays must be four, the third at least two and the last arbitrary. Subtract the 15 shared schedules once. This leaves 135 with a peak of three and 625 − 135 − 40 = 450 with a peak of two.

Total use is four plus the sum of the delays. For any overlap, at least one of the first three delays must be **two ticks or longer**. Such a delay keeps its place beyond the next start. Delays 3, 0, 0, 0 give a peak of two even though no delay equals two. The minimum cost at that peak is six, attained by delays 2, 0, 0, 0. The **maximum of 18** is attained by durations 4, 4, 5 and 5. To reach 19 at least three durations must be five and the remaining one at least four. That forces a triple at 4 or 6.

At a triple, the oldest of three successive generations must hold its place for **five ticks** and the middle one for **at least three ticks**. Durations 5, 4, 1, 1 give three places at time 4 even though no duration equals three. The two remaining durations cost at least one tick each. The minimum total of ten was attained in the example above. Four durations of five give twenty.

Over all schedules each duration has mean three under equal counting, giving 7,500 place-ticks in total. The equal weighting serves as an arithmetic check. An observed mean would require data on actual holding times. Even knowing a total of ten leaves all three peaks possible. Durations 2, 2, 2, 4 give one, 3, 2, 2, 3 give two and 5, 3, 1, 1 give three.

## 4. Two events at the same instant

Suppose acquisition is tested just before a simultaneous release. A duration of two can then overlap the next acquisition, and four can overlap the one after that. There are only five schedules with no overlap, since the first three durations must all be one.

A triple at time 4 now requires a first duration of at least four and a second of at least two. There are 2 × 4 × 5 × 5 = 200 cases, and another 200 at time 6. Both occur in 2 × 2 × 4 × 5 = 80 cases. Thus 320 schedules reach three places at an acquisition and 300 reach exactly two. This change adds no duration. A measurement that samples only after simultaneous events can miss the reason a start was refused.

## 5. What can another request obtain?

With two places and release first, 490 schedules can keep the proposed starts. For the other 135 a later start may fit. In the example with three releases at 5, the third generation could start at 5 instead of 4. A one-tick job due at 5 could then finish only at 6. A deadline comparison also depends on whether it is measured from the original demand or the deferred start.

A retained edition might answer a question about yesterday without another acquisition. A suitable active read might serve a second demand for today. A new generation may be necessary if the desired observation falls outside the earlier read's scope. It then matters which resources actually remain occupied, whether waiting itself consumes a place and whether the earlier operation may still cause an effect. Spare capacity settles none of those permissions.

For the initial decision to pool work and place it in an execution environment, see [Placement and capacity](01-Placement-and-capacity.md).
