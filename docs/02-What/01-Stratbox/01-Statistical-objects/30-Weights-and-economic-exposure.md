# Weights and economic exposure

A rate applies at 10% for ten days and 13% for the following twenty days. **The time-weighted rate over the thirty days is 12%.** A rate on new loans during that period needs the actual business volumes if the intended weights are amounts advanced.

**Target definition YF-1.** Proposed means, exposure weights and measures per active period. A weight describes how much of the target population, time or business one measured rate represents.

## Contents

1. What does the average represent?
2. Which groups count?
3. How much time was active?
4. Can the rate be aggregated again?

## 1. What does the average represent?

**YF-01 · Weighting basis.** Name the quantity, population, reference date or period, applicable rate convention and economic basis of each weight. Distinguish outstanding balances at a close, amounts newly advanced, exposure over time, contracts and equal groups. A rate observed at the end of a month does not establish how long it applied.

**YF-02 · Mean.** For compatible group rates multiply each by its corresponding nonnegative exposure, sum the products and divide by the positive sum of exposures. Retain both the original weights and their fractions of the total. Rescaling every weight by the same positive factor preserves the mean. Show an unweighted mean only under an explicit equal-weight question.

## 2. Which groups count?

**YF-03 · Coverage.** Establish the expected disjoint exposures and their [relation to the rates](../04-Data-identity-and-reuse/21-Matching-observations-across-sources.md). Check the total against the eligible population and identify omitted or overlapping business. A group with a positive exposure and no rate prevents the unqualified full mean. An unknown weight cannot be presumed zero. A signed exposure model requires a separate method.

**YF-04 · Zero exposure.** An established zero weight contributes nothing to the contemporaneous mean. Its missing rate can still matter to a comparison using another set of weights. A rate of zero with positive weight contributes zero to the numerator and its full exposure to the denominator. A zero total weight leaves the mean undefined.

## 3. How much time was active?

**YF-05 · Time weights.** Identify the calendar, effective boundaries, time unit, closures, missing sessions and applicable periods without double counting. For the opening example, 100 plus 260 percent-days divided by 30 days gives 12%. The average of the two quoted rates is 11.5%. Neither result determines accrued interest without further terms.

**YF-06 · Intensity.** For a flow per active day or hour use the complete eligible flow and its matching positive exposure time. A flow of 200 over 20 active days and 210 over 21 both give 10 per active day. A closure, an unavailable report and a day of zero activity are different. Name any treatment of partial days. This comparison alone establishes no model-based seasonal adjustment.

## 4. Can the rate be aggregated again?

**YF-07 · Second aggregation.** Require compatible groups and effective weights for the larger population. Two books showing means of 4% and 10% can combine to 4.6% with exposures of 90 and 10, or 9.4% with the exposures reversed. If the total weights were discarded, the combined rate generally remains unknown. Preserve enough precision to support the new claim under [GE-01 through GE-06](28-Precision-of-a-comparison.md).

**YF-08 · Use.** Compare the result with available independent totals and with the range of eligible rates. A positive-weight mean outside that range needs review. Being inside it cannot prove the correct weights. Identify known membership changes, unknown weights and limits on a [decomposition of the movement](31-Changes-in-a-weighted-mean.md) before attributing the result to pricing.
