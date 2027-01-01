# Correlation of levels, changes and ranks

Four successive pairs lie on a falling line. A new point reverses the sign of the linear association and brings rank correlation to zero. **All three statements can be true of one evolving release history.**

**Target definition XD-1.** Proposed descriptive association on a fixed, equally weighted sample. A minimum for useful evidence and an uncertainty statement require additional support beyond the existence of the number.

## Contents

1. Which two quantities move?
2. How is linear association measured?
3. How does ranking change the question?
4. How much does one point matter?

## 1. Which two quantities move?

**XD-01 · Variables.** Name the two [resolved series](44-Economic-links-between-indicators.md), transformations, frequency, [paired observations](../04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md), lag convention, interval and origin of the comparison. Distinguish a question chosen in advance from the output of a [search](../03-Operation-contracts/25-Searching-for-related-indicators.md). Preserve a level comparison when specifically asked about levels.

**XD-02 · Change.** For usual short-term comparisons offer comparable period changes, point changes of rates or positive-base log changes with the measure and convention identified. A log ratio requires the intended domain and two valid levels. A missing input on one side excludes the corresponding pair on both. Recompute the support and any [seasonal qualification](42-X-11-and-SEATS-estimates.md) when treatment changes.

## 2. How is linear association measured?

**XD-03 · Pearson.** Centre each side on its own mean within the same used pairs. Let Sxy be the sum of products of centred values and Sxx and Syy their respective sums of squares. Report Sxy / √(Sxx × Syy) with its sign, count and supported precision. Positive changes of unit preserve the coefficient. Reversing the sign on one side reverses it.

**XD-04 · Limits.** With fewer than two pairs or zero variation on either side leave the coefficient undefined. Two distinct points with both sides varying give magnitude one by construction. Require the declared minimum and adequate variation for the intended use even when a number exists. A numerically unresolved spread must not become a zero coefficient.

## 3. How does ranking change the question?

**XD-05 · Spearman.** For monotonic association use Pearson correlation of the ranks within the paired sample, with equal observations taking the mean of their occupied ranks. Values 8, 8, 12, 14 receive 1.5, 1.5, 3, 4. Keep this rule distinct from [competition ranks](36-Peer-ranks-and-historical-context.md). Recompute ranks after exclusions from the sample.

**XD-06 · Same support.** Report the statistic actually requested and label any comparator. The rank coefficient can equal one for a strictly increasing nonlinear relation while the linear coefficient is smaller. A smaller rank value is not a reason to suppress it when the two statistics were requested to challenge sensitivity.

## 4. How much does one point matter?

**XD-07 · Example.** Pair x = (1, 2, 3, 4, 5) with y = (4, 3, 2, 1, 11). The first four pairs give −1 for both coefficients. For all five, Sxx = 10, Syy = 62.8 and Sxy = 12. Pearson gives 12/√628, about +0.479. The y ranks become (4, 3, 2, 1, 5). The rank cross-product after centring is zero.

**XD-08 · Influence.** Show the change of period, support and method behind each answer. Flag sensitivity to a single episode, a [common pattern](47-Common-trends-seasons-and-shocks.md) or narrow regime. Retain an influential valid point in the full result. A comparison excluding it requires a named reason and separate label. Neither version alone establishes a [predictive effect](50-Predictive-value-against-a-baseline.md).
