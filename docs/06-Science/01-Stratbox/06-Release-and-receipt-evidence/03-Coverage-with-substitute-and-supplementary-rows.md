# Coverage with substitute and supplementary rows

A delivery contains 941,378 numbers against a request for 947,337 observations. An analyst asks for the list of 5,959 missing observations. **That list can be much longer.** In the example below the delivery leaves 12,245 observations outstanding. The difference comes from numbers that answer other questions.

The calculation depends on which observations can stand for one another. A second geographical breakdown might be a useful alternative, an additional requirement or a supplement. The file alone cannot settle which interpretation applies.

## Contents

1. Define one obligation and its eligible evidence.
2. Recover the deficit from a delivery.
3. Bound the deficit when only the count survives.
4. Allocate evidence that could serve more than one obligation.
5. Test a list derived from the observations themselves.

## 1. One obligation, several possible rows

Suppose a return calls for the closing stock in area A on 31 March, under a fixed definition and revision policy. Two tables give it in different units. If their scopes agree and conversion is exact, either might satisfy the request. Both together still supply one answer. A February close can be valuable context and leave March outstanding.

Change the second row to a larger area containing A. A report that explicitly accepts either perimeter for a comparison can have one obligation with two admissible answers. The chosen perimeter still matters to a reader comparing years. For a report on A alone, the larger area fails the eligibility test. For a report separating the two areas, each has its own obligation.

A number becomes eligible only after the relevant checks. An amount of zero can meet the obligation. A suppressed value may meet a separate duty to explain an omission. It cannot supply the operand for an ordinary numerical sum. If both representations of the same stock are present but disagree after conversion, a rule requiring consistency can suspend the answer altogether. The counting model below assumes these disputes have been resolved first.

## 2. The difference between a balance and a deficit

Take a regional comparison with distinct obligations at three frequencies. Assume a separate reconciliation has established that each eligible position credited below has one distinct use. Additional positions supply information outside those credits.

| Quantity | Monthly | Quarterly | Annual | Total |
| --- | ---: | ---: | ---: | ---: |
| Required observations | 672,635 | 218,995 | 55,707 | 947,337 |
| Numbers delivered | 666,516 | 219,176 | 55,686 | 941,378 |

Of the numbers delivered, suppose 6,286 supplement the required coverage. Then 941,378 − 6,286 = 935,092 obligations are met and 947,337 − 935,092 = **12,245** are open. Equivalently, the deficit equals the net shortfall plus the supplements. Applying this last identity to raw numbers without classifying duplicates and ineligible rows can still understate the deficit.

The quarterly column contains 181 more numbers than required. Even if the other two columns had no supplements, it would be unsafe to declare the quarter complete. If exactly 181 quarterly numbers are supplementary, all quarterly obligations could be met. If 182 are supplementary, one is open. Both allocations fit the aggregate figures. Assign the remaining supplements to monthly positions in each case to see this directly.

## 3. What can be recovered from a count alone?

Consider three obligations A, B and C with two distinct eligible positions each. Either position in a pair suffices. Another two positions are purely supplementary. Each of the eight positions may independently be filled or empty. The table counts all 256 patterns. Its columns report the number of patterns with each deficit.

| Filled | No gaps | One gap | Two gaps | Three gaps |
| --- | ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 | 1 |
| 1 | 0 | 0 | 6 | 2 |
| 2 | 0 | 12 | 15 | 1 |
| 3 | 8 | 36 | 12 | 0 |
| 4 | 28 | 39 | 3 | 0 |
| 5 | 38 | 18 | 0 | 0 |
| 6 | 25 | 3 | 0 | 0 |
| 7 | 8 | 0 | 0 | 0 |
| 8 | 1 | 0 | 0 | 0 |

For a count of n and s satisfied obligations, choose s pairs. Choose k of those pairs to have both entries. Each remaining selected pair has two ways to place its single entry. Choose n − s − k supplements from the two on offer. Add the products over possible k. For example, six filled positions leave one gap in exactly three ways. Both supplements and two entire pairs must be present. Choose the missing pair.

Two quick bounds recover the extremes of every row.

- To minimize gaps, spread entries across distinct obligations first. The minimum is the larger of zero and 3 − n.
- To maximize gaps, fill supplements first, then pack the remaining entries two to a pair. With n above two, subtract the number of pairs needed, rounding up, from three. With n at most two, all three can be missing.

Of 219 patterns with at least three entries, 111 still have a gap. These are counts of possible arrangements. The frequency of missing data in practice depends on the processes that produce or withhold entries.

## 4. A candidate shared by two obligations

Let x be eligible for A or B and y for A alone. Give each candidate at most one use. Assigning x to A first leaves B without evidence. Assign y to A and x to B and both are covered. Conversely, if only x arrives, the two separate statements “A has a candidate” and “B has a candidate” are true together while joint coverage is impossible.

For this use the direct proof is a list of distinct assignments. A proof of shortage can be shorter. Find a group of obligations whose combined eligible set is smaller than the group. Permitting reuse for a repeated presentation of the same fact changes the premise. So does requiring the exact source representation as well as an economically equivalent amount. Rebuild the relation before applying any of the bounds above.

## 5. The disappearing row

A catalogue might list only series with at least one numeric value. Give each of two series three applicable dates. Fill every date of the first series. In the second, keep a single genuine zero and two blanks. A check against the discovered catalogue then reports four of six. Delete that zero and the same check can report three of three, with the sum of all amounts unchanged. Against the original obligation coverage fell to three of six.

Discovery is useful for describing what can be browsed. A standing return needs its own expected membership and applicable dates, including how to handle a period before a series starts. Agreement between two views derived from the same surviving catalogue cannot reveal the lost row. To localize the loss, compare the expected list with the selected positions before formatting and then with the positions the recipient can recover.

For the remaining distinction between a complete calculation and a usable delivered copy, see [Verifying a delivered edition](01-Verifying-a-delivered-edition.md).

For evidence that can disappear during preparation and again in transfer, [test the least supply for each group of checks](07-Coverage-after-successive-omissions.md#3-which-group-of-checks-is-short).
