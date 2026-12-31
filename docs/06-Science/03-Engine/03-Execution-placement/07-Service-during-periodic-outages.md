# Service during periodic outages

**A lending series can go unread forever while the monitoring service completes one successful read in every period.** Giving lending and funding equal numbers of attempts still allows this outcome. The timing of each attempt matters.

In the example below, changing which check goes first can guarantee a successful read of each series in every twelve ticks. With timely evidence of a failure the best guarantee improves to seven ticks, at the same cost in attempts. These are bounds for a particular model. The duration of a tick, the nature of the interruption and the ability to act on a reply all need evidence before applying them to a real service.

## Contents

1. Identify where progress stopped for one series.
2. Compare two plans with identical activity totals.
3. Find the shortest window a fixed plan can guarantee.
4. Calculate the cost in ordinary operation.
5. Use a confirmed failure to change the next block.
6. Determine which conclusions survive a change of conditions.

## 1. The last confirmed step

Suppose the funding table changed again this morning. The lending table still shows last week's figures. Start with one question about lending. When did a check last retrieve the table then visible at the source?

| Evidence for lending | What could still explain the unchanged figures? |
| --- | --- |
| The request was accepted. | A grant could have expired, or an earlier input could still be missing. |
| The check remained eligible. | A worker might always take the first request in name order. If that request returns to the same place after every uncertain result, the second may never get a turn. |
| A worker offered a turn. | Another task might have taken the required connection. A free worker and a free connection at different times can leave no time when both are available. |
| The worker attempted a read. | This source could be down whenever lending gets its turn. |
| The source returned the current table. | The table might genuinely be unchanged. A new one could also fail validation or cover another period. |
| A new checked result was issued. | The reader might have received an earlier edition or might lack access to this one. |

To isolate the timing question, grant both checks continuing permission, all necessary resources when their turns come and an actual attempt on every turn. They need different tables. A read of one cannot answer the other.

## 2. Two plans with the same activity

Divide time into equally spaced ticks numbered from one. The first block covers ticks 1–6, the next 7–12 and so on. In each block schedule exactly one lending attempt **A** and one funding attempt **B**. Each takes one tick, including a failed attempt. They cannot share a tick. The other four ticks are unavailable for extra attempts under this allowance.

One position from 1 through 6 is bad in every block. The position is unknown but stays fixed. At that position the common source is unavailable. At all others an attempt returns the table visible at that tick, even if its contents have stayed the same. Both checks remain due in the next block regardless of these outcomes.

Compare two plans that both use positions one and two. The first always starts with A. The second swaps the order after every block. Suppose position one is bad.

| Block | Occupied ticks | Fixed order | Alternating order |
| ---: | --- | --- | --- |
| 1 | 1, 2 | A fails, B succeeds | A fails, B succeeds |
| 2 | 7, 8 | A fails, B succeeds | B fails, A succeeds |
| 3 | 13, 14 | A fails, B succeeds | A fails, B succeeds |
| 4 | 19, 20 | A fails, B succeeds | B fails, A succeeds |

Every tick has exactly the same activity and success count in both histories. The fixed order leaves A unread. With alternation the first lending read succeeds at tick 8 and the next at 20. The eleven ticks from 9 through 19 contain no successful lending read.

The useful measure for this question is the smallest window length **G** such that **every G consecutive ticks contain a successful read of each table**. Include the first window at startup. Equivalently, both first successes must come by tick G and all gaps between successive successes of either name must be at most G. Successes for each name must continue indefinitely.

## 3. The best bound for a plan chosen in advance

Fix all assignments before learning which position will fail. Alternation repeats every twelve ticks. Each name uses both positions in that cycle, so at least one of its two reads succeeds. Every twelve consecutive ticks include a complete set of positions in the cycle, even across a cycle boundary. This covers a failure at position two as well as a failure outside the occupied pair. Thus G = 12 works.

Could a longer cycle, different positions or a plan that never repeats guarantee eleven? Look just at A. Write **p(j)** for its position in block j, an integer from one through six.

1. Find three consecutive blocks in which the position in the third is at least the position in the first. Such a triple must exist. Otherwise the positions in blocks 1, 3, 5, 7, 9, 11 and 13 would strictly decrease. There are only six possible values.
2. Call the middle block j. Choose the single bad position for the whole run to be p(j). The middle attempt now fails.
3. The attempts on either side are **12 + p(j+1) − p(j−1)** ticks apart. That is at least twelve. At least eleven ticks lie strictly between them. The only A attempt inside that interval failed.

The two outer attempts could fail too. Discarding both endpoints already gives the obstruction. For any proposed plan there is one fixed outage that defeats eleven. The source needs no ability to change its behavior while the plan runs. Combined with the alternating example, this proves that twelve is optimal.

## 4. The cost when the source works

Without an outage, repeating the same positions gives each table a gap of six. Alternating positions one and two gives successive gaps of seven and five for A, and five and seven for B. Is the extra tick in the longer gap avoidable?

For a plan chosen in advance, a gap no greater than six requires the next position for a given name to be at most its present position. After finitely many decreases that name must keep the same position forever. A fixed outage there would silence it. Any such plan that protects both names against every fixed outage must therefore allow a gap of at least seven even on a healthy source. Alternation attains seven.

There are many ways to do this. Limit the comparison to plans that repeat two blocks, keeping the names and the starting block distinct. The first block has 6 × 5 = 30 assignments. In the next block, five of the 30 choices repeat A's position and five repeat B's. One repeats both. Each name must move to survive every fixed loss, so **30 × (30 − 5 − 5 + 1) = 630** of the 900 plans protect both. Every one of those 630 attains the twelve-tick bound.

For an ordinary maximum gap of seven within that set, each name must move exactly one position between the two blocks. A larger move would give a longer gap in one of the two directions around the cycle.

- Each name has ten directed moves between adjacent positions, giving 100 ordered pairs.
- Pairs starting together would collide. Positions one and six each allow one move. The four inner positions each allow two. Exclude 1 + 4 × 4 + 1 = 18 pairs.
- Exclude another 18 that end together. The ten identical moves have now been excluded twice. Restore them once.

This leaves **74 plans**. If lending must always run first, try positions (1, 2) for (A, B) in the first block and (2, 3) in the second. Both names move. Neither has to overtake the other.

## 5. The value of a confirmed failure

Now allow the result of the first block to change the next assignment. Assume the worker can identify a failure at the recurring bad position and act on that knowledge before tick seven.

Start A at position two and B at position three. Leave position one free. If a check fails, move just that check to position one from the next block onward. Its failure at two or three proves that one is safe. If both succeed, keep both positions. The worker need never identify which unused position is bad in that case.

| First block | First successful A | First successful B | Positions from block two, A then B |
| --- | ---: | ---: | --- |
| A fails | 7 | 3 | 1, 3 |
| B fails | 2 | 7 | 2, 1 |
| Both succeed | 2 | 3 | 2, 3 |

Each first successful read occurs by tick seven. Every subsequent gap for that name is six. No policy starting without information about the outage can guarantee both successes in the first six ticks. The very first attempt could fail and that name has no other attempt in the block. **Seven is optimal with this feedback.** If the bad position is known before startup, choose two unaffected positions and keep them. Six then suffices.

## 6. Changes that invalidate a guarantee

**A rolling allowance.** Exactly one attempt for each name in *every* six consecutive ticks is stricter than one in each aligned block. Slide such a window forward by one tick. For the count to stay one, the tick leaving and the tick entering must agree on whether A runs. A must repeat every six ticks. The same holds for B. Under this rule the initial choice can trap a check at the bad position even after the worker knows what happened.

**A different outage.** If the source can fail at a different position in every block, a loss can always coincide with A's chosen attempt. No finite bound follows against all such losses. A missing reply alone also fails to establish that the source was down. A lost response after a good read and an unavailable source call for different investigations.

**A different objective.** A change present from the start of a protected window through its last tick will be observed if the read really returns the current table. A revision that appears and disappears between successful reads can go unseen. Even a captured change needs a suitable period, valid data, an authorized calculation and delivery before it can affect the reader's report.

For a real inquiry, establish the obligations and the allowance first. Then compare the times and outcomes of attempts **for each table** with the actual periods of unavailability. Keep unknown outcomes visible. Recalculate the bound if the checks take unequal time, other jobs can take their turns, an extra attempt is permitted, a delay is compulsory or one read can legitimately serve both requests. Equal attempt counts alone settle none of those conditions.

## Related reading

[Progress with indivisible groups](04-Progress-with-indivisible-groups.md) examines a queue in which each pass has limited capacity.

[Scheduling with separate information](06-Scheduling-with-separate-information.md) asks what two workers can arrange when each knows only its own input.

[Detecting short-lived revisions](../01-Authority-and-work-lifetime/04-Detecting-short-lived-revisions.md) bounds what can disappear between observations.

[Delivery by a deadline](../01-Authority-and-work-lifetime/05-Delivery-by-a-deadline.md) separates an effect from later evidence about its time.
