# Account counts across a change of definition

**The same table can give growth of 14.3%, no change or a fall of 5.9% depending on the month chosen to join two series.** Each calculation can be reproduced exactly. To establish how the number of funded accounts actually changed, the analyst needs evidence about the share funded at the start.

This example uses invented monthly counts of open escrow accounts and of those open accounts with a positive balance. It shows what an overlap can establish, when a missing observation leaves the direction of change clear and how a correction of a single account can change that conclusion.

## Contents

1. Identify the two populations and the question about growth.
2. Calculate what a choice of link month does to the index.
3. Recover the possible earlier counts under a stated restriction.
4. Test the conclusion against a correction and a weaker restriction.
5. Check longer histories when some counts are impossible.
6. Choose what to report and what to revisit.

## 1. Which accounts are counted?

Each column below describes one close of the same territory. Count each account once. A funded account is open with a strictly positive balance at that close. The remaining open accounts have zero balances. All reported counts are exact. A question mark means the count is unavailable.

| Count | January | February | March | April | May | June | July |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| All open | 120 | 119 | 100 | 100 | 100 | 100 | ? |
| Funded | ? | ? | 70 | 75 | 80 | 85 | 96 |
| Funded share of open | ? | ? | 70% | 75% | 80% | 85% | ? |

A direct comparison of March and July gives 26 more funded accounts, an increase of about 37.14%. We do not need the July open count for that comparison. We would need it to calculate the July share.

An analyst wants **growth in the funded count from January to July**. Putting 96 next to 120 gives a fall of 20% across two different definitions. Suppose an earlier statement supplies a January funded count of 90. Then the answer is a rise of 6, or 6⅔%. A count of 100 would give a fall of 4%. A count of 96 would give no change. All three possibilities fit the table. At zero in January there would be a gain of 96 accounts with no defined percentage growth.

The two stocks alone cannot tell us exactly how many accounts first received funds during the period. Some accounts may have lost their entire balances, closed or received funds again. A claim about events requires additional evidence.

## 2. A continuous index with four possible links

One way to build a single index is to follow growth in open accounts from January to a month with both counts, then growth in funded accounts from that month to July. Set January to 100. Write O for the open count, F for the funded count and p for their ratio F/O. With a positive funded count in the link month k, the July index is

**100 × (Oₖ / 120) × (96 / Fₖ) = 80 / pₖ.**

Use p as a fraction. The same calculation estimates the January funded count as 120 × pₖ if we apply the share in that month to January.

| Link month | Share used | Implied January funded count | July index | Change in index |
| --- | ---: | ---: | ---: | ---: |
| March | 0.70 | 84 | 114.286 | +14.286% |
| April | 0.75 | 90 | 106.667 | +6.667% |
| May | 0.80 | 96 | 100.000 | 0% |
| June | 0.85 | 102 | 94.118 | −5.882% |

The sign changes where the link share crosses 96/120, or 80%. A linked index can describe the chosen convention. For it to reproduce the actual percentage change in funded accounts, the chosen share must equal the January share. When both funded endpoints are positive that condition is necessary and sufficient. The same requirement applies to every reconstructed early level if the whole early path is to represent funded accounts.

If the share were 75% in every overlap month, all four links would agree. January could still have had 100 funded accounts and growth could still have been negative. Conversely, an independently verified January count of 90 would establish the endpoint growth even with four different link estimates. Agreement between links tests the overlap alone.

The overlap need not bracket the earlier share either. With 60 funded accounts in January, actual growth would be 60%, above every linked result. A fractional estimate such as 119 × 0.75 = 89.25 in February may be useful for an index. It cannot be the exact number of accounts.

## 3. Can the direction be established without the first count?

Assume, for this calculation only, that the share funded could move by **at most five percentage points in either direction** from January to February and from February to March. The later observed changes illustrate the size of that restriction. They provide no proof it held earlier. No assumption about which individual accounts persisted is needed.

March gives a share of 70%. Going back two months seems to allow anything from 60% to 80% in January. That would permit 72 through 96 funded accounts. Check whether each can actually lead to March.

1. February must lie between 65% and 75% inclusive. With 119 open accounts, 0.65 × 119 = 77.35 and 0.75 × 119 = 89.25. So 78 through 89 funded accounts are possible.
2. For each such count b, January must have a count between 120 × (b/119 − 0.05) and 120 × (b/119 + 0.05), including the boundaries. Round the lower limit up and the upper limit down.
3. Since 120b/119 = b + b/119, the possible January counts run from **b − 5 through b + 6**. Each of the twelve February choices admits twelve January choices. Their ranges overlap and together cover 73 through 95.

There are 144 possible pairs. Every pair can occur under the stated assumptions. Assign each period the indicated number of positive balances and leave the other open accounts at zero. There are no other restrictions on transitions in this example. The smallest January count is reached with 78 funded in February, the largest with 89.

All 144 pairs show **growth of at least one account** by July. The percentage increase ranges from 100 × (96/95 − 1) ≈ 1.05% to 100 × (96/73 − 1) ≈ 31.51%. Only the values corresponding to integer counts are attainable. No probability distribution over the pairs follows from the count of possibilities.

The May link in section 2 suggests no net change and the June link a decline. Both conflict with actual funded-count growth under this restriction. They remain valid calculations of their respective indices.

## 4. How much evidence does a strict increase need?

**Change a count.** Suppose a correction raises the February open count from 119 to 120. Keep the five-point limit. A path of 96, 90 and 70 funded accounts in January, February and March now gives shares of 80%, 75% and 70%. A tie between January and July is now possible. A decline is still impossible because a January share above 80% cannot reach 70% in two steps. None of the four linked indices changed.

**Change the limit.** Restore 119 open accounts in February. To have no growth in the funded count, the January share must be 80%. How much must we allow it to move each month to reach 70% in March?

The best intermediate share without a count restriction would be 75%. Moving it away from 75% increases the larger of the two steps by exactly that distance. The closest possible share with 119 accounts is 89/119. Compare the two neighbors of the ideal 89.25 accounts.

| February funded | Larger of the two required moves | In percentage points |
| --- | --- | ---: |
| 89 | 0.80 − 89/119 = 31/595 | 5.2101 |
| 90 | 90/119 − 0.70 = 67/1190 | 5.6303 |

At the exact limit **31/595 of the share**, a tie first becomes possible. A strict increase remains necessary at 5.2 percentage points and ceases to be necessary at 5.3. To begin above 96 funded accounts would require a January share of at least 97/120. Even half the distance from that share to 70% is over 5.4 points, so the first violation of strict growth here is a tie.

These are inclusive tests. Rounding the boundary to a displayed percentage before making the comparison can change the answer.

## 5. A missing possibility between two feasible counts

For longer histories, begin with the first known funded count after the missing stretch. Work back one month at a time, retaining a **set of counts**. For any possible next share q and an allowed change d, the preceding share must be in the interval from max(0, q − d) to min(1, q + d). Multiply by that month's positive open count and keep the integers in the interval. Combine the results over all possible next shares. Apply any further observed restriction for that month.

Every admissible history must pass these checks. Conversely each retained count has a next count with an admissible continuation. Choose one such continuation to recover a whole history. This argument requires that all restrictions on transitions concern adjacent shares. A separate limit on total openings or on the turnover of named accounts could rule out a combination. With multiple gaps and observations, check the entire chain including both ends of each gap.

Here is a small example with a deliberately large allowance of 35 percentage points per step.

| Close | First | Second | Third | Fourth |
| --- | ---: | ---: | ---: | ---: |
| Open | 2 | 1 | 3 | 2 |
| Funded | ? | ? | ? | 1 |

The final share is 1/2. The third share can be 1/3 or 2/3. The second can only be zero or one, leading respectively to 1/3 or 2/3. Thus the first count can be **zero or two**. It cannot be one. A share of one half at the first close is too far from both possible shares at the second. Keeping only a minimum and a maximum and filling the gap would invent a feasible count.

For a contradiction, keep one open account at the second close and require the third share to be exactly 1/2 by changing that close to one funded account out of two. Neither possible second share can reach it. An empty set calls for checking the figures, definitions and assumed limit. It supports no growth claim.

## 6. What travels with the reported change?

For the original table, the choice depends on what the reader is trying to learn.

| Reader's question | Defensible result | Evidence to keep |
| --- | --- | --- |
| What was the observed change on a common basis? | A rise of 26 funded accounts from March to July | The two funded counts, their dates, scope and definitions |
| What does the April-linked index show? | An increase of about 6.67% from January to July | Both series, the link month and the multiplication rule |
| Did the number of funded accounts rise from January to July? | Unresolved from the table alone. Yes under the five-point restriction with 119 open in February. | The gap in the series, exact intermediate denominators and grounds for any restriction |
| Which single observation settles the endpoint change? | The January funded count on the July definition | The original or restated issue and evidence of the matching basis |

If no restriction is justified, the two observed series can be shown separately with their overlap visible. Where an estimated history is useful, label the assumed relation and show the effect of using a different link. Keep a reported count separate from its estimate even if a later release makes them equal.

A zero open count makes its share undefined. A zero funded count in the link month prevents using that month as the base for funded growth. A rounded share can admit several counts. Work from the applicable rounding interval in that case. When the population, measurement date or treatment of balances changes, first establish what the revised observations count. Recheck any claim that used the earlier definition or relied on an intermediate denominator.

## Related reading

[Identify the observation](../01-Economic-measurement/02-Observation-identity-and-use.md) · [Distinguish changes in membership from events](02-Bounds-on-membership-and-change.md) · [Compare changes in weighted rates](04-Changes-in-weighted-rates.md) · [Check a rounded share](../04-Inference-and-reconstruction/01-Identification-from-rounded-values.md)
