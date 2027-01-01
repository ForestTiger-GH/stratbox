# Prediction errors and loss

September's prediction was 29 million and the outcome was 26. The prediction exceeded the outcome by three. **The signed difference can be −3 or +3 depending on which quantity comes first.** A cost for overprediction must follow the actual direction.

**Target definition VN-1.** Proposed evaluation of fixed conditional predictions. Here the displayed error is outcome less prediction. The [Forecast comparison in DE-02](../../02-Forecast/02-Facts-and-calculations/19-Changes-in-forecast-error.md) uses forecast less outcome. Preserve and convert the direction explicitly.

## Contents

1. Which prediction and outcome match?
2. How is loss measured?
3. Which result wins on the two months?
4. How much can the evidence settle?

## 1. Which prediction and outcome match?

**VN-01 · Match.** Keep the [origin and prediction fixed](../03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md). Identify the target, units, forecast horizon, eligible [outcome policy](../../02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md), assumptions and release time. A change to an assumption is a second projection. A revised outcome can create a second evaluation of the same prediction. Neither should overwrite the original.

**VN-02 · Direction.** For a prediction p and outcome y the local error is y − p. To compare it to p − y reverse the sign. In the opening example, charging two units per unit of overprediction and one per unit of underprediction costs six. Treating the local −3 as an underprediction would incorrectly give three. With a revised outcome of 30 the same forecast is one below the outcome and the cost is one.

## 2. How is loss measured?

**VN-03 · Magnitude.** For equal weights, mean absolute error (MAE) averages the magnitudes. Root mean squared error (RMSE) takes the square root after averaging the squares. Both have the original unit. Require positive total weight for a weighted assessment, with the [weights and time coverage](../../02-Forecast/02-Facts-and-calculations/21-Comparing-paths-on-a-common-history.md) identified. Preserve supported precision through aggregation.

**VN-04 · Support.** Use the same eligible cases for a direct comparison. Report requested, predicted and scored counts, losses on matched cases, omissions and each method's own coverage. A zero outcome leaves ordinary percentage error undefined. A tiny outcome can dominate a percentage average. Do not drop these positions from other applicable measures.

## 3. Which result wins on the two months?

**VN-05 · Example.** Reveal September 26 and October 25 after fixing [three August paths](57-Conditional-predictions-and-lagged-inputs.md). All figures except the method labels are in millions, with the square root applied to a mean in squared millions.

| Method | Predictions | Outcome less prediction | MAE | RMSE |
| --- | --- | --- | ---: | ---: |
| X | 28, 30 | −2, −5 | 3.5 | √14.5 |
| X and Z | 29, 31 | −3, −6 | 4.5 | √22.5 |
| August held fixed | 27, 27 | −1, −2 | 1.5 | √2.5 |

**VN-06 · Interpretation.** Adding Z raises the eight-month [training fit](52-R-squared-and-the-reference-mean.md) while increasing both losses on the two reserved dates. The simple baseline has the smallest errors here. Changing only the two-factor October projection to 33 gives errors −3 and −8, MAE 5.5 and RMSE √36.5. Keep this calculation separate from the August assessment.

## 4. How much can the evidence settle?

**VN-07 · Partial reveal.** With just September revealed, the two-factor result has one of two outcomes and both losses are three on that one case. With no common outcome, report coverage without a paired loss. Where only rounded published outcomes are available, identify that basis and assess whether [precision](28-Precision-of-a-comparison.md) can change the ranking.

**VN-08 · Claim.** Report the comparison for the eligible dates, outcome editions and specified loss. A favourable two-month result cannot establish enduring [predictive value](50-Predictive-value-against-a-baseline.md). A new path, changed loss, later forecast origin or use of a test period in selection requires separate evaluation.
