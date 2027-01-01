# Rolling totals and moving averages

Twelve months total 130 million. One month of 20 leaves the window and one of 30 enters. **The next total is 140 if the eleven shared months are unchanged.** A revision inside those months can also move the answer.

**Target definition RW-1.** Proposed calculations over successive windows of economic observations. They cover complete trailing totals and means, separately defined smoothing and comparisons of two windows.

## Contents

1. Which observations belong to the window?
2. What can be aggregated?
3. What does the comparison require?
4. Which results are still possible?

## 1. Which observations belong to the window?

**RW-01 · Anchor.** Identify the calendar, length, position of the anchor and required observation at each place. A trailing twelve-month amount through November includes December of the previous year through November inclusive. Support explicit positive lengths in the stated frequency within the accepted work limits. Distinguish twelve monthly amounts from the last twelve available reports.

**RW-02 · Completeness.** Require every member of an ordinary complete window once, with compatible coverage, units, issue and [treatment](../04-Data-identity-and-reuse/17-Which-treatment-applied.md). A known zero counts. Missing, withheld or contested entries cannot be skipped to lengthen the window backward. Show which positions are outside the definition, lack support or await work.

## 2. What can be aggregated?

**RW-03 · Totals.** Sum additive amounts covering disjoint intervals. Convert qualifying cumulative evidence to the required increments or use a separately permitted equivalent total. Preserve the difference between evidence for the amount and evidence for each monthly term. A sum of closing stocks or overlapping cumulative amounts cannot give monthly turnover.

**RW-04 · Means.** Give the arithmetic mean for equally weighted eligible observations. For an explicitly weighted mean use the defined exposures and a positive total weight. Identify each weight, its period and any exclusion. With two monthly closing levels of 10 and 30, the mean of closes is 20. It says nothing decisive about the average level over all days between those closes.

## 3. What does the comparison require?

**RW-05 · Support.** Comparing two adjacent trailing twelve-month totals formed from monthly flows requires thirteen distinct months. Comparing two such totals a year apart needs twenty-four. More generally, windows of n consecutive positions displaced by h nonnegative whole periods cover n + min(n, h) distinct positions. Where h exceeds n, intervening positions outside both windows may still matter to a separate control.

**RW-06 · Overlap.** With eleven common months at 10 and the entering and leaving amounts above, the difference is +10 and growth is 100/13 percent. A change of +3 in a retained month in the later issue alone gives +13 between those issues. Name the two issues. Recomputing both windows on the revised basis instead gives 133 and 143, with movement +10 and a different growth base.

## 4. Which results are still possible?

**RW-07 · Cancellation.** A narrowly requested difference can be established from the entering and leaving terms alone if the common amounts are proved identical, the operation is additive and the use permits cancellation. Unknown common values can leave both full levels and growth unresolved. Preserve any stricter requirement for [complete supporting history](../03-Operation-contracts/19-Required-history-and-shared-checks.md).

**RW-08 · Smoothing.** Name any minimum-coverage average separately, giving the threshold, actual observations and denominator. For a centred window show how the reported date relates to both ends, including even lengths. Identify use of future observations and exclude them from a claim of availability before they were known. An asymmetric endpoint estimate requires its own [revision treatment](../04-Data-identity-and-reuse/20-Revisiting-a-comparison.md).
