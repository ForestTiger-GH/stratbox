# Rankings with missing forecasts

**A method can beat a second method on every case they both forecast, apart from ties, yet belong to a cycle of such comparisons.** Each comparison can be sound on its own cases. Putting the wins in one league table can imply an ordering that the evidence cannot support.

A forecast editor wants to compare three methods that sometimes decline to issue a value. Assume exact outturns and one agreed way of scoring each prediction. The question is what a reader can infer when the observed predictions cover different cases. The examples below are finite comparisons. They establish no advantage for a particular forecasting technique.

## Contents

1. Identify the cases and the information available at issue.
2. Recover three conflicting wins from four exact outcomes.
3. Compare conclusions based on shared cases and on each method's own cases.
4. Bound a hypothetical complete comparison.
5. Evaluate a decision to abstain without inventing a prediction.

## 1. The unit of comparison

A case identifies the quantity, population, unit, reference period, forecast horizon, scenario and the information available when the forecast was due. Identify the version actually issued by the cutoff. An improved forecast sent after the first release of the outturn is a different observation. If a method gave two versions, establish the version rule before looking at which one scored better.

For each case use a common definition and vintage of the outturn. Take the loss in the same units as the reported quantity, equal to the absolute difference between the prediction and that outturn. Lower is better. Weight each included case equally.

Distinguish three gaps. A method may have abstained. It may have issued a prediction whose record is missing. Or the outturn may still be unknown. In the first two situations an analyst cannot compute the observed prediction error from the available material. Only the second may be repairable by finding the original submission. In the third the submission exists and the outcome evidence needs attention. The example uses only gaps on the submission side.

## 2. Four cases and three wins

Let the outturn be 100 in each case. The four cases can be different periods. All three methods forecast the first. Each of the remaining cases has two forecasts. A dash means there is no admissible prediction in the comparison.

| Case | Prediction A | Prediction B | Prediction C |
| --- | ---: | ---: | ---: |
| Common | 102 | 102 | 102 |
| East | 100 | 101 | — |
| South | — | 100 | 101 |
| West | 101 | — | 100 |

For each pair keep exactly the cases with both submissions. Each time the common case contributes two units of loss to both methods. In the other shared case one method is exact and the other misses by one.

| Pair in comparison order | Cases | First mean loss | Second mean loss | Better on this pair |
| --- | --- | ---: | ---: | --- |
| A and B | Common, East | 1 | 1.5 | A |
| B and C | Common, South | 1 | 1.5 | B |
| C and A | Common, West | 1 | 1.5 | C |

There is no way to assign one numerical score per method that respects all three strict preferences. It would require the score of A to be smaller than itself. The case entering the comparison changes at each step. Equal numbers of observations, the same horizon and a common benchmark case do not remove that difference.

## 3. What changing the population buys

On the common case alone all three methods lose two units. Using each method's own three cases, each has mean loss (2 + 0 + 1)/3 = 1. The first comparison discards three quarters of the requested cases. The second keeps all observed forecasts while letting each method contribute a different population. Either calculation is legitimate for its stated scope. Neither resolves the missing performance on four identical cases.

A cycle is possible even without a tie in these separate averages. Keep the common losses at two. Give A and B losses of 0 and 1 in East, B and C losses of 0 and 2 in South, and C and A losses of 1 and 2 in West. The same three paired wins remain. The own-case totals for A, B and C are now 4, 3 and 5. B leads by this criterion despite losing its head-to-head comparison with A.

To see the range of the phenomenon, restrict each extra case to two different losses from 0, 1 and 2. Each case then has six ordered choices, three favoring either method. There are 216 triples of choices. The two orientations of a cycle account for 2 × 3³ = 54. The other 162 admit a strict ordering. In the 54 cyclic cases the own-case totals are all equal 12 times, take two distinct values 36 times and are all different six times. These counts can be reproduced by choosing the three ordered pairs independently, retaining the two cycles and adding two plus the two losses belonging to each method. The construction provides no frequency estimate for a real set of submissions.

## 4. A sensitivity test on four cases

Return to the first table. Suppose, purely for a sensitivity analysis, that each absent forecast could have had a loss of 0, 1 or 2. There are no restrictions connecting these missing losses. A method with missing loss x would have a four-case mean of (3 + x)/4. Its possible means are 0.75, 1 and 1.25.

The 27 possible completions break down as follows.

| Result | Count | Derivation |
| --- | ---: | --- |
| All tied | 3 | Choose one loss for all three. |
| Two tied for best | 9 | Choose two loss levels and the one method at the higher loss. |
| One best, two tied for second | 9 | Choose two loss levels and the one method at the lower loss. |
| Strict ranking | 6 | Assign the three loss levels in any order. |

Each method can be the sole winner. In particular A wins outright with a missing loss of zero if the other two losses are one and two. Exchange A's missing loss with the larger one and A becomes last. The visible table is unchanged.

More generally, on the same target count of cases, add the lowest and highest admissible missing losses to each observed total. If the upper total for A is strictly below the lower total for B, A leads throughout that range. With independent attainable endpoints this condition is also necessary for a guaranteed strict lead. Otherwise choose A's highest and B's lowest together. With shared restrictions this last combination may be impossible. Compare jointly feasible completions instead. Bounds require a basis. An unbounded missing error cannot be assigned a finite upper limit from the observed maximum alone.

## 5. The cost of declining to forecast

A decision maker may need a usable number for every case and pay for a fallback whenever a method abstains. That gives another well-defined comparison if the fallback cost can be expressed in the same loss units. In the first table a fixed cost of two per abstention gives all three methods an average cost of (3 + 2)/4 = 1.25. It says nothing about the error of an unissued forecast.

Now let fallback cost three in East and one elsewhere. A misses South, B misses West and C misses East. Their costs per case are 1, 1 and 1.5. The new comparison answers a question about the service including fallback. A zero cost would reward a missing forecast as much as an exact one. A missing archival record need not indicate that anyone used a fallback.

Report the eligible case list, the submitted versions, the reason for each gap, the scoring rule and the population behind each comparison. If a late archival recovery adds an eligible prediction, revisit every affected pair and the common set. If the decision maker changes the cost of abstention, revisit the service comparison. Neither event changes the historical predictions already issued.

## Related reading

[Scoring forecasts with partial outcome evidence](02-Scoring-forecasts-with-partial-outcome-evidence.md) treats the complementary problem of a known prediction and an uncertain outturn.
