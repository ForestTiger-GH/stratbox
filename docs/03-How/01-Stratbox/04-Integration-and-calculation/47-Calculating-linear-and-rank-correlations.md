# Calculating linear and rank correlations

**First fix the paired observations.** Adding one valid point can change a perfectly negative linear correlation to a positive one while rank correlation becomes zero.

**Target Stratbox procedure.** For a descriptive comparison with equal weight on every eligible pair. A claim about stability, prediction or statistical uncertainty needs further evidence.

## Contents

1. Select the variables and paired sample.
2. Calculate Pearson's coefficient.
3. Compare rank association.
4. Test the influence of a new point.

## 1. What was compared?

**A1 · For [XD-01](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#1-which-two-quantities-move) identify the [series](../01-Discovery-and-preparation/32-Finding-an-economic-connection.md), transformations, frequency, [pairs](../03-Interpretation-and-alignment/29-Pairing-dates-and-return-intervals.md), [lag convention](49-Checking-lags-against-release-time.md), interval and origin of the question.** Mark a pair chosen before inspection separately from one found by search. Preserve a requested level comparison.

Under [XD-02](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#1-which-two-quantities-move) for short-run movement consider comparable period changes, point changes of rates or log changes of eligible positive levels. Check the domain and both levels before a log ratio. If one input is missing, exclude the whole affected pair. Rebuild support and any [seasonal qualification](../08-Recipient-verification/18-Reviewing-a-seasonal-fit.md) when treatment changes.

## 2. How is linear association measured?

**A2 · Under [XD-03](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#2-how-is-linear-association-measured) compute both means on the same used pairs.** Subtract each mean from its series. Sum the products of centred values for Sxy and the respective squares for Sxx and Syy. Report Sxy / √(Sxx × Syy) with sign, count and [supported precision](../08-Recipient-verification/13-Verifying-precision-and-rounding.md). Multiply either side by a positive scale and check that the coefficient survives. Negating one side reverses its sign.

For [XD-04](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#2-how-is-linear-association-measured) leave the coefficient undefined with fewer than two pairs or zero variation on either side. Report unresolved spread separately from a zero coefficient. With two pairs varying on both sides the magnitude is one by construction. Check the declared minimum and adequate variation for the intended use even when the arithmetic succeeds.

## 3. What does ordering reveal?

**A3 · For [XD-05](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#3-how-does-ranking-change-the-question) rank each variable within the actual paired sample.** Give ties the mean of occupied ranks. For 8, 8, 12, 14 use 1.5, 1.5, 3, 4. Recompute after exclusions. Calculate Pearson's coefficient on those ranks for Spearman's coefficient. Keep [competition ranking](41-Checking-rank-and-historical-context.md) for the separately defined peer question.

Under [XD-06](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#3-how-does-ranking-change-the-question) label requested and comparison statistics and retain both when required. For x = (1, 2, 3) and y = (1, 4, 9) the orders coincide exactly. The points do not lie on one line. The rank coefficient reaches one while the linear one falls short.

## 4. What changed at the last observation?

**A4 · For [XD-07](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#4-how-much-does-one-point-matter) pair x = (1, 2, 3, 4, 5) with y = (4, 3, 2, 1, 11).** The first four give −1 for both coefficients. For all five the means are 3 and 4.2. Recover Sxx = 10, Syy = 62.8 and Sxy = 12. Pearson gives 12/√628, about +0.479. The y ranks become (4, 3, 2, 1, 5). Against ranks 1 through 5 their centred cross-product is zero.

For [XD-08](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#4-how-much-does-one-point-matter) identify the period, support and method behind each answer. Flag single-episode, [common-pattern](48-Checking-common-patterns-and-controls.md) and regime sensitivity. Retain an influential valid point in the full result. Give an exclusion its own justification and label. Neither version establishes predictive value.

**FIXED.** Compute each statistic on the declared pairs with its own variation and tie rules.

**BOUNDED_OPEN.** Offer levels or comparable movements and separately named statistics. Challenge a flat series, two pairs and one influential new point.
