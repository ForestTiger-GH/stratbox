# Scoring a path on one history

**Use the same middle balance for the years on either side of it.** Combining the most favorable rate for each year can describe a path that never reaches the known closing balance.

**Target Forecast procedure.** Compare growth predictions issued before the first period. Separate assessment on a coherent history, assessment of individually released rates and performance over the full horizon.

## Contents

1. Recover the shared balance.
2. Reject incompatible rates.
3. Compare losses on the allowed histories.
4. Change the weights or the horizon.
5. Check rounding and preserve the decision.

## 1. What must be common?

**A1 · Align the points.** For [JP-01](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#1-which-observation-is-shared) confirm origin, scenario, economic perimeter, units, definition, closes, forecast timing and release policy. Suppose three positive exact balances in millions are 100, x and 120. The annual rates in percent are x − 100 and 12000/x − 100. Raising x increases the first rate and decreases the second.

Under [JP-02](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#1-which-observation-is-shared) take one report with x = 96 and another with x = 125. The paths in percent are (−4, 25) and (25, −4). Each reaches 120. If evaluating two separately quoted annual releases instead, name the release for each point and retain that different target.

## 2. Can the two rates belong to the same history?

**A2 · Check both ways.** Infer x from the opening balance times one plus the first rate in fractions. Infer it again from the closing balance divided by one plus the second rate. Require agreement, admissibility and a defined denominator. Choosing −4% twice gives middle balances of 96 and 125 by the two checks and a final amount of 92.16 by compounding. Choosing 25% twice gives 156.25. Exclude both combinations from the coherent assessment.

## 3. Which forecast fits better?

**A3 · Score both paths against each feasible history.** Under [JP-03](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#2-which-annual-score-is-supported) let A predict 9% each year and B 11% each year. Sum squared errors in percentage points with equal importance. For x = 96 the errors for A are 13 and −16. For B they are 15 and −14.

| Middle balance | A sum | B sum | Smaller loss |
| ---: | ---: | ---: | --- |
| 96 or 125 | 425 | 421 | B |
| 100 or 120 | 202 | 202 | Tie |
| 110 | 122/121 | 562/121 | A |

For [JP-04](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#2-which-annual-score-is-supported) at each actual rate r the squared loss of A less B is 4r − 40. Adding the two terms gives 4(x − 100)(x − 120)/x. With only 96 and 125 admissible, B wins either way. If the [evidence permits](11-Comparing-forecasts-with-partial-outcomes.md) every intermediate value, A wins between 100 and 120, the two tie at 100 and 120 and B wins outside. Two reports alone supply neither the intervening histories nor their probabilities.

## 4. How sensitive is the decision?

**A4 · Recompute from the same cases.** Under [JP-05](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#3-what-changes-if-the-target-changes) at either reported endpoint the sum of absolute annual errors is 29 for both authors. With squared losses weighted 60% on year one and 40% on year two, x = 96 gives 203.8 for A and 213.4 for B. At 125 it gives 221.2 for A and 207.6 for B. Preserve the changed objective.

For [JP-06](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#3-what-changes-if-the-target-changes) compare compounded two-year growth instead. Actual growth is always 20%. A predicts 18.81% and B 23.21%. A wins by absolute error, 1.19 against 3.21 percentage points. Neither annual release can change this comparison while the opening and closing amounts and forecast paths stand.

Under [JP-07](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#4-which-mixtures-need-a-qualification) give the two reported histories equal weight in a separate exercise. Mean growth in each year is 10.5%. Compounding those two means yields 22.1025%. Compounding each complete history first and then averaging gives 20%. Keep the association between years when the question concerns complete paths.

## 5. How much can be verified after recovery?

**A5 · Retain the admissible set.** For [JP-08](../../../02-What/02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md#4-which-mixtures-need-a-qualification) invert each displayed rate under its rounding convention. For exact outer balances transform the first range into possible middle amounts by multiplication and the second by division, reversing the bounds where appropriate. Preserve open endpoints. Intersect both with the selected source constraints. Require positive balances here. Empty intersection rules out the path. A nonempty one establishes only compatibility.

After a revision or a lost selection, [recover the original evidence](05-Checking-a-forecast-input-at-origin.md) before asserting actual use. Identify missing points, changed scope and unsupported ratios. Retain any shorter verified comparison and any independent comparison of the two outer levels. Recalculate affected adjacent losses and [explain a revision](10-Explaining-a-change-in-error.md) before amending a ranking.

**FIXED.** A coherent assessment needs a common admissible history. A matching two-year total alone cannot identify it.

**BOUNDED_OPEN.** The evaluator can use annual errors or full-horizon growth, with declared weights and loss. Verify that changing just the weights can select opposite authors on the two endpoint histories.
