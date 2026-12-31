# Replay evidence under a shared limit

An analyst asks why a correction produced no alert. Two providers have processed the same events, agree on the latest position of every subscription and have nothing waiting to send. Each keeps five past decisions. **They can agree on just two of those five, and the penultimate decision can already be missing from one history.**

Before changing providers, distinguish three questions. Can the reader continue from the same point? How many earlier decisions could both providers check? Can both check the particular exclusion the analyst is asking about?

## Contents

1. Follow five decisions through two histories.
2. Determine how many positions must survive in both.
3. Construct the worst cases.
4. Test for an uninterrupted history.
5. Change what counts as an update.

## 1. Which decision is missing?

Three subscriptions A, B and C inspect a stream of events. Each has its own selection rule. A decision records what the subscription examined and whether the event qualified for an alert. Even an exclusion counts. B1 and C1 are separate decisions about event 1. Use the subscription, the stream and the position in that stream together to identify a decision.

Each provider has room for five decisions in total. Both insert a new decision and then, if necessary, remove one.

- **By insertion.** Remove the decision inserted earliest across all subscriptions.
- **By subscription.** Mark the receiving subscription as the most recently updated. Find the least recently updated subscription that still has decisions, then remove its earliest decision. If only one subscription has decisions, remove its earliest one.

Suppose both start with A1 through A5. All new decisions below are exclusions. Follow the removals from top to bottom.

| New decision | Removed by insertion | Removed by subscription | Reason for the second removal |
| --- | --- | --- | --- |
| B1 | A1 | A1 | A last changed before B. |
| B2 | A2 | A2 | A is still older by last update. |
| A6 | A3 | B1 | Updating A makes B the older subscription. |
| C1 | A4 | B2 | B last changed before A and C. |
| A7 | A5 | C1 | B is empty. C last changed before the new update of A. |

The first provider retains B1, B2, A6, C1 and A7. The second retains A3 through A7. Both have reached A7, B2 and C1. Only **A6 and A7** survive in both histories.

For the analyst asking about C1, the first provider can still produce its decision. The second knows how far C progressed but has discarded that decision. For a question about A4, the advantage reverses. Neither the empty queue nor the missing decision tells the analyst whether an alert was due.

## 2. How many decisions must overlap?

Each history has **H** places, where H is a positive integer. Consider the last H additions, following any earlier activity under the same rules. Both providers receive the additions in the same order. Each adds one fresh decision, with increasing positions within each subscription. Its identity and contents agree on both sides. Only an addition updates a subscription. No other change, expiry or removal intervenes.

The table gives the **smallest possible number of common decisions**. The number of available subscriptions includes any with old decisions. Some can stay idle.

| Available subscriptions | Minimum for a limit H | H = 5 | H = 10,000 |
| --- | --- | --- | --- |
| One | H | 5 | 10,000 |
| Two | Half of H rounded up | 3 | 5,000 |
| Three or more | Smallest positive integer q with q(q + 3)/2 ≥ H | 2 | 140 |

For the last entry, 139 × 142 / 2 gives 9,869 and 140 × 143 / 2 gives 10,010. Starting with two empty providers and stopping at H additions gives complete agreement in every row. The minimum allows earlier activity.

**Why there is a lower bound.** The first provider holds exactly the last H additions. Call those decisions new. Count how many new decisions the second provider keeps. The count can stay level or rise, since every addition brings in one and removes at most one. Call its final value m. This is the overlap.

If no old decision remains, m equals H. Otherwise pick a subscription A with an old decision still present at the end. That decision survived the whole block. Every new A must also survive, since A loses its earliest decision first.

With one subscription both rules remove in the same order. With two subscriptions every lost new decision must belong to B. It can only be lost when A receives an addition. When B receives one, A is older and still has a decision. Each loss of a new B therefore requires a distinct new A that survives. At most m of the H new decisions could have been lost. At least half survive.

**With more subscriptions**, split the block at each addition to A. Consider the interval after exactly i additions to A and before the next one, including the initial and final intervals. Every subscription receiving an addition in this interval becomes more recent than A. As long as A stays untouched and holds its old decision, none of the interval's additions can be removed.

At the end of the interval the second provider still has the i new A decisions plus every addition in the interval. That total cannot exceed m. The intervals can therefore have lengths at most m, m − 1, m − 2 and so on. There are at most m additions to A. Together these give

**H ≤ m + (m + (m − 1) + … + 1) = m(m + 3)/2.**

For example, if only two decisions remain in common, there can have been at most two new A decisions and at most two plus one other additions. Five is possible. Six would require at least three decisions in common.

## 3. Can the overlap really be that small?

Start with H old A decisions. With two subscriptions, first add decisions to B until their number equals half of H rounded up. Use the remaining additions for A. Each B removes an old A under the second rule. Each new A then removes a B. The number of new decisions still present equals the size of the first group.

With three subscriptions take q from the table. Use the following sequence and stop as soon as H new decisions have arrived.

1. Add q decisions to B, then one to A.
2. Add q − 1 to C, then one to A.
3. Continue alternating B and C. Shorten each group by one until reaching a group of one followed by one A.

The full sequence has q(q + 3)/2 additions, enough to reach H. Under the second rule the first group replaces q old A decisions. Each A following a group removes one member of that group. The remainder now belongs to the least recently updated subscription. The next group is just large enough to remove that remainder. After the first q additions each new decision replaces another new one, so stopping early still leaves q. For H equal to one, stop at the very first B.

For H equal to eight, q is three. Read **B B B A C C A B**. The second provider loses three old A decisions, then B1, B2, B3, C1 and C2. The common decisions are A9, A10 and B4. More subscriptions need never participate.

## 4. How far back can both providers go without a gap?

In the five-place example the last decision A7 survives in both. The one immediately before it, C1, is missing from the second history. The overlap of two provides just **one uninterrupted step** back from the end of the combined sequence.

This can happen for every H of at least two with just two subscriptions. Start with H old A decisions. Add H − 2 new A decisions, then B, then A. The final A causes the second provider to remove B. Both always retain the last addition because the limit is positive and the newest decision cannot be first in line for removal. Thus one is the best universal guarantee for this uninterrupted sequence. The tail for A alone can be much longer.

## 5. What can change the answer?

**An update without a new decision.** Suppose a successful refresh makes A most recent without adding a position. With three subscriptions even the common count can fall to one. Start with five old A decisions. Add B1, C1, B2, C2 and B3, refreshing A between each pair of additions. The second provider removes A1 and then each preceding new decision in turn. Only B3 remains in common. Alternating B and C this way works for any positive limit. With two subscriptions, each fresh addition still makes its receiver more recent than the only possible rival before removal. Extra refreshes between additions then have no effect on which item is lost.

**A group of decisions.** If one successful update adds several fresh positions of one subscription in order, the same comparison works at its end when removal follows the rules above. The receiving subscription stays last in update order throughout. Removing the excess one at a time or together takes the same earliest positions from the same subscriptions. This says nothing about what another reader could see during the update.

**An actual replay.** For a named interval, identify every decision required and check whether both providers still hold matching evidence for each. This requires access to the histories and can establish much more than the minimum. Check separately that the original inputs, selection rules and permission to read them remain available. A decision about selection alone cannot establish that the recipient received a message.

The premises change with a limit in bytes, independent limits per subscription, an edit to a past decision, concurrent updates without a common order or a provider that imports only a cursor. Reconstruct the applicable sequence and removal rules before using the table.

## Related reading

[Provider compatibility for a specific use](../01-Substitutability-and-trust/01-Provider-compatibility-for-a-specific-use.md) · [Consistent snapshots and replay](../../03-Engine/02-Coordination-and-failure-models/04-Consistent-snapshots-and-replay.md) · [Attribution of acknowledgements](05-Attribution-of-acknowledgements.md)
