# Recovering monthly amounts after a partial conversion

**The second quarter is recoverable at 120 million. The first half could be 200, 250 or 270 million.** Both conclusions follow from the same six cells. A calculation stopped while replacing cumulative loan disbursements with monthly amounts. The reader has the working row and knows the order of the replacements. The stopping point is missing.

This is a hypothetical calculation on a working copy. It shows when another analyst can recover a figure without knowing exactly how far the first calculation got. The argument depends on how each cell was written.

## Contents

1. Read the six surviving cells.
2. Recover every possible monthly series.
3. Check one interval without recovering the whole year.
4. Use an independent total to settle the monthly amounts.
5. Test a plausible retry, signed flows and changes of order.
6. Decide what to retain and what to claim.

## 1. Six cells after a stop

A publication gives gross loan disbursements since the beginning of the year. Assume exact, nonnegative monthly flows on a common basis. There are no gaps, changes of perimeter or revisions within the row. All amounts are in millions.

| January | February | March | April | May | June |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 20 | 50 | 80 | 40 | 30 | 50 |

Before the interruption, the calculation started at the right. To convert June it replaced the June total with June less May. For May it used May less April, continuing toward February. In that order the preceding cell still holds a cumulative total when needed. January already equals its monthly flow.

Suppose each replacement leaves one whole value. There was one pass with no skips, other writers or repeated steps. The row we see was taken after writing ceased. A stop before the first replacement and a completed pass are both possible in principle.

Under those rules a row can contain cumulative totals on the left and monthly flows on the right. **The fall from 80 in March to 40 in April rules out a cumulative April.** Cumulative gross disbursements cannot fall. By the order of work, May and June must also have been converted. The three monthly amounts sum to 40 + 30 + 50 = 120.

The rise from 50 to 80 tells us less. It could compare two cumulative totals, two monthly amounts or one of each.

## 2. Every possible monthly series

Call the last cell still treated as cumulative the **boundary**. January counts as a boundary even after a complete pass. Up to the boundary, take differences between successive cells to recover the monthly amounts. After it, copy the surviving values.

| Last cumulative cell | January | February | March | April | May | June | First quarter | First half |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| January | 20 | 50 | 80 | 40 | 30 | 50 | 150 | 270 |
| February | 20 | 30 | 80 | 40 | 30 | 50 | 130 | 250 |
| March | 20 | 30 | 30 | 40 | 30 | 50 | 80 | 200 |

Each row describes a possible original. For the middle row, accumulate the monthly amounts to obtain 20, 50, 130, 170, 200, 250. Work backwards through March. The changes are 250 − 200 = 50, 200 − 170 = 30, 170 − 130 = 40 and 130 − 50 = 80. The surviving row is exactly the one above.

This construction gives a complete test under the assumptions. All visible cells must be nonnegative. Every candidate cumulative part must start in January and never decrease. Conversely, every such part gives a possible history. Its differences are nonnegative, the remaining cells are already admissible monthly amounts and accumulating the resulting series restores an original on which the stated pass gives the observed cells.

A separate record of completed replacements can narrow this list. For example, reliable evidence that March was converted removes the last row. Evidence that February was still cumulative removes the first. Together they select the middle row.

## 3. One interval without the whole year

Suppose the analyst wants February through April. Adding those three months in each candidate gives **170, 150 or 100**. An answer of 120 lies between the extremes but occurs in none of the histories. Even individual possibilities need to fit together. February can be 50 and March can be 30, but they cannot both take those values in the same row. Adding them to April's 40 would give the impossible 120.

For a quick check, move the boundary right by one cell. Going from a January to a February boundary reduces February by the visible January value of 20. No other monthly amount changes. Moving on to March reduces March by the visible February value of 50. The calculation uses the original surviving cells in both comparisons.

That gives a shortcut for any interval of these nonnegative flows.

1. Find the earliest and latest possible boundaries, after applying any other reliable evidence.
2. Calculate the interval at each of those two boundaries. The earlier gives the maximum and the later the minimum. Moving right can only subtract a nonnegative amount from a month inside the interval or leave the interval unchanged.
3. Equal answers settle the amount if at least one history remains. For unequal answers, keep the possible histories if a reader needs the exact alternatives.

This explains why the second quarter is settled. Neither move changes any month from April through June. The range for the first half tells us nothing about the frequency of the three histories.

## 4. An independent total

A separate release record gives exact disbursements through June of **250 million** for this same edition. It selects the February boundary. The monthly amounts are 20, 30, 80, 40, 30 and 50. A reliable total of 240 would exclude all three possibilities. Check the edition, units, integrity of the row and assumptions about the pass before proceeding. Choosing the nearest figure would conceal the conflict.

There is a simple way to calculate each candidate total. The cumulative part contributes its last visible value. Everything after it contributes its visible monthly amount. **Sum from the boundary itself to the end of the row.** For the February boundary that is 50 + 80 + 40 + 30 + 50 = 250.

### Can two stops give the same total?

Yes. Consider the surviving row 0, 0, 50, 90. The first three boundaries all give a total of 140. Each yields the same monthly series, 0, 0, 50, 90. The fourth gives a total of 90 and monthly amounts of 0, 0, 50, 40.

In general, moving the boundary right changes just one monthly amount and can only reduce it or leave it unchanged. If two admissible boundaries give the same total, all the reductions between them must be zero. Every monthly amount therefore agrees. **One compatible exact final total identifies the monthly series under these rules. It can leave the last replacement unknown.**

An approximate control requires a different comparison. For the six-month row, a reliable interval from 240 through 270 leaves two totals, 250 and 270. February remains uncertain. A control calculated by adding the disputed cells under one assumed interpretation simply repeats that assumption.

## 5. Three ways to get a misleading answer

### A second subtraction can look reasonable

The four visible cells are 20, 50, 80, 90. An analyst treats all four as cumulative and obtains monthly amounts of 20, 30, 30, 10. Every amount is positive and the sum agrees with the last visible cell.

An independent total of 170 changes the conclusion. The original cumulative values were 20, 50, 80, 170. April had already been converted to 90. The second subtraction removes March's cumulative 80 again. Comparing the new sum with that same last cell provides no independent check.

### A signed flow can reverse the argument

For **net** flows, allow negative monthly amounts and negative cumulative totals. The visible row is 10, −10, 30. The independent total is 30.

| Last cumulative cell | January | February | March | Total |
| --- | ---: | ---: | ---: | ---: |
| January | 10 | −10 | 30 | 30 |
| February | 10 | −20 | 30 | 20 |
| March | 10 | −20 | 40 | 30 |

Moving the boundary can now increase an amount. The two outer rows agree on the total and disagree on both February and March. Even a comparison of the two outer totals alone would miss the middle possibility before applying the control.

### A skipped cell defeats the proof

Return to gross disbursements and the original six visible cells. Suppose each replacement can read its operands from an untouched copy while the calculation runs. The copy is now unavailable. Replacements can occur out of order. An independent total of 200 fits both histories below.

| Original cumulative row | Months replaced before the stop | Monthly amounts |
| --- | --- | --- |
| 20, 50, 80, 120, 150, 200 | April, May, June | 20, 30, 30, 40, 30, 50 |
| 20, 70, 80, 120, 150, 200 | February, April, May, June | 20, 50, 10, 40, 30, 50 |

In the second history February becomes 70 − 20 = 50 while March still contains 80. The visible row, the first quarter, the second quarter and the half-year control agree across both histories. To settle February, seek its original cumulative value or evidence that establishes whether it was replaced. A second copy of either quarter total would add no distinction.

## 6. What remains usable?

Recover the exact original when possible and check the period, measure, edition and unit before calculating again. When only a working row survives, preserve it unchanged for comparison. Establish which replacements were possible and whether each cell survived intact. A procedure that can revisit a cell, mix vintages or leave a partial value needs its own analysis.

For the requested figure, report the common answer if every remaining history agrees. If the histories differ, give the supported alternatives or seek the observation that separates them. If none fits, report the conflict. These are three different findings.

An exact reconstruction of the amounts cannot establish which workbook was sent, whether an earlier write finished or who saw the result. Those questions need evidence of the original actions. Before a replacement calculation is used for another purpose, check that it meets that purpose's requirements for inputs, precision and method.

## Related reading

- [Quarterly flows from cumulative amounts](../01-Economic-measurement/01-Quarterly-flows-from-cumulative-amounts.md) covers corrections to the periods on either side of a difference.
- [Reopening selected tables](04-Reopening-selected-tables.md) examines which representation a reader can use after an interruption.
- [Overlapping monthly corrections](../../05-Mobile/01-Intermittent-connectivity/04-Overlapping-monthly-corrections.md) treats the different problem of replacing values with corrected amounts.
