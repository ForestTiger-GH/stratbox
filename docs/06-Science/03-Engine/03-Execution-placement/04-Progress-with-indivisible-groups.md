# Progress with indivisible groups

**A maintenance queue can grow indefinitely even when the average number of arriving records is below the nominal processing limit.** The useful capacity depends on which records have to move together, which group comes next and how much work becomes durable before the next pass.

Consider a runtime retaining the evidence for completed calculations. A maintenance pass can retire obsolete references or move old material to a separate store. The model applies equally to an unattended process and to a host serving several clients. It concerns a sequence of completed passes. The elapsed time needed for one pass, the memory needed to build an input and the available disk space are separate quantities.

## Contents

1. Determine the minimum unit of safe progress.
2. Bound the number of passes when the order is fixed.
3. Compare different orders with the same total work.
4. Calculate the backlog after a recurring burst.
5. Check what survives an interruption and what space is actually freed.

## 1. The minimum unit of progress

Suppose a retained result has two links to source observations and one reference to another representation. A later reader needs the result with those links, or a valid account of its retirement. In this example no reader may encounter a result whose links have already been removed. Treat the result, its two links and the representation reference as one group costing four logical records. The referenced source data may have other readers and may be protected separately.

A group can be physically copied in pieces if the old complete view remains available until the new one can take over. That requires additional state, capacity and a recovery rule. For this analysis assume a stronger constraint. All the work on a group must fit in one pass. Each pass has a fresh budget of B logical records. Nothing carries over except the remaining work.

First identify eligible groups. Exclude current results, protected evidence, items beyond the agreed history boundary and material still needed by another result unless its use is secured elsewhere. A group can be old enough and still ineligible. The contribution of a protected group to the space occupied continues even while the maintenance queue is empty.

A limit of six may also cover other duties. If retiring two obsolete pointers uses two slots, four remain. A group of five then cannot move in this pass. It may fit next time. If each pass must first retire two new pointers, it may wait forever. With an undivided limit of six a first group of seven can never move. Spending spare slots on unrelated small items may give a positive activity count without advancing this sequence.

## 2. A bound for fixed order

Freeze a finite ordered list of eligible groups. Assume positive integer sizes, each at most B, one pass at a time, no new arrivals, no failures and no competing work. The next group cannot be skipped. End each pass after the longest prefix that fits.

**This procedure uses the fewest passes under those conditions.** At the end of one pass no other procedure respecting the order can have moved further. Suppose this is true after k passes. A competitor that starts the next pass at the same position or earlier must process at least the same intervening groups to get past our next stopping position. Those groups, including the first one that did not fit, cost more than B. The competitor cannot get ahead. Repeating the argument proves the bound.

A lower bound is the total record count divided by B, rounded up. It ignores unusable remainders. An upper bound is one pass per group because the first remaining group fits an empty pass. Neither bound alone supplies the exact count. If a single group exceeds B, even the upper bound ceases to apply.

These conclusions rely on the fixed order. With capacity six and groups 4, 4, 2, 2, keeping order takes three passes, with loads 4, 6 and 2. Moving the first two-record group forward permits loads 6 and 6. Reordering may be unacceptable if progress through a history is recorded as one continuous prefix. A later result moved first can leave a gap that such a record cannot express.

## 3. Eighteen records in twenty arrangements

Place three groups of size two and three of size four in six positions. There are twenty choices of the positions occupied by the larger groups. For each arrangement, start at load zero. Add each size if it fits. Otherwise start another pass with that group. The resulting counts are as follows.

| Limit per pass | Two passes | Three passes | Four passes | Five passes | Six passes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 4 or 5 | 0 | 0 | 0 | 16 | 4 |
| 6 or 7 | 0 | 8 | 12 | 0 | 0 |
| 8 or 9 | 0 | 20 | 0 | 0 | 0 |
| 10 | 20 | 0 | 0 | 0 | 0 |

At four, a six-pass arrangement separates every two from the other twos. The three fours create four gaps, of which three must contain one two each. There are four such arrangements. In every other case one pair of twos can share a pass.

At six, finishing in three passes uses all eighteen slots. The three fours must occupy separate passes, each with a two. In the fixed order, the passes therefore cover positions 1–2, 3–4 and 5–6. Each of these three pairs must contain one four and one two. Conversely, every arrangement with those pairs fills all three passes exactly. The pairs have 2³ = 8 orientations. The other twelve arrangements require a fourth pass.

For example, the order **4, 2, 2, 4, 4, 2** finishes in three passes. The two twos lie on opposite sides of the first boundary, and the two neighboring fours lie on opposite sides of the second. Requiring the sizes to alternate across those boundaries would count only two of the eight successful orders. All sizes are even, so increasing any even limit by one does nothing here.

At ten, the first pass must take at least eight. With a load of six or less, even a four would still fit. That leaves at most ten for the second pass.

## 4. A queue below the nominal limit

Now let every new group cost four. Before four successive passes, two groups arrive, then one, one and one. Repeat that pattern starting with an empty queue. At capacity six the nominal allowance is 24 records per cycle and only 20 arrive. Yet at most one group fits in each pass.

| Pass | Groups before arrivals | Arriving | Completed | Waiting at end |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0 | 2 | 1 | 1 |
| 2 | 1 | 1 | 1 | 1 |
| 3 | 1 | 1 | 1 | 1 |
| 4 | 1 | 1 | 1 | 1 |
| 5 | 1 | 2 | 1 | 2 |

After c complete cycles, c groups wait. The same happens at seven. At eight both groups of the initial burst fit and the queue empties after each pass. This remains a statement about one arrival pattern. Even a system that clears every cycle could overflow a small waiting area if all five groups arrived together.

For a fixed group size g and unused initial budget B per pass, at most the integer part of B/g groups can finish. With q waiting and a arriving before service, the remaining count under full service is the greater of zero and q + a minus that capacity in groups. Variable sizes require keeping the order or a justified bound on it. The average size can hide the location of every unusable remainder.

## 5. Durable progress and actual space

Suppose a pass stages the move of two groups, updates its count and then fails before the transaction commits. If the move and progress record roll back together, the durable count for that pass is zero. If a separate destination has already accepted the groups, the previous work may leave copies there. Restoration from an older checkpoint can also hide a completed move. Establish actual membership on both sides before deducing what remains to repeat.

There are at least four distinct measurements for this workload.

- **Age of the oldest eligible group.** This can expose a persistent obstruction despite high activity elsewhere.
- **Committed records per pass and per elapsed interval.** A larger batch can complete more records per pass yet take longer or need more retries.
- **Occupied space per store.** A move can shrink the active set while growing an archive without limit. A small record can refer to a very large body.
- **Reusable and free bytes.** Removing logical records may leave allocated pages available to the same store. It need not increase free space visible to another process.

Splitting groups can improve utilization if readers can still recover a consistent view after interruption. Allowing reordering can improve packing if gaps can be represented and older work still gets service. Increasing the limit helps only at useful thresholds and can extend the time other writers wait. Compare these choices against the actual protected relationships, arrival bursts, work per pass, durable completion and capacity for recovery. A quiet trial with an empty queue tests only the conditions under which it ran.

## Related reading

[Peak storage in batch processing](03-Peak-storage-in-batch-processing.md) examines overlapping lifetimes of material needed to build a single result.
