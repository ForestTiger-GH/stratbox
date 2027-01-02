# Scoring predictions on reserved dates

**State the direction of subtraction before charging a loss.** A prediction three million above the outcome has error −3 here. A comparison reporting the excess of the forecast over the outcome will show +3.

**Target Stratbox procedure.** For evaluating fixed predictions under a declared outcome policy. All amounts in the example are in millions.

## Contents

1. Match the fixed estimate to an outcome.
2. Set the loss and comparison population.
3. Rebuild a two-date comparison.
4. Limit the claim after partial reveal.

## 1. Which number was too high?

**A1 · For [VN-01](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#1-which-prediction-and-outcome-match) keep the [original decision](../01-Discovery-and-preparation/35-Reserving-dates-for-prediction-assessment.md) and prediction p.** Match target, units, horizon, assumptions, release time and [outcome policy](../../02-Forecast/02-Calculation-and-revision/09-Resolving-and-scoring-a-forecast.md) to the eligible observation y. Keep a second projection after an assumption edit separate from a second evaluation after an outcome revision.

For [VN-02](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#1-which-prediction-and-outcome-match) compute e = y − p. To use the forecast-minus-outcome convention in [an error comparison](../../02-Forecast/02-Calculation-and-revision/10-Explaining-a-change-in-error.md), negate e explicitly. If a unit of overprediction costs two and a unit of underprediction costs one, the charge here is twice the positive part of −e plus the positive part of e. With p = 29 and y = 26 the cost is six. With a revised y of 30 the same prediction costs one. Preserve both evaluations on their own terms.

## 2. Which cases contribute?

**A2 · For [VN-03](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#2-how-is-loss-measured) average absolute errors for MAE.** For RMSE average squared errors first and take the square root once. For agreed nonnegative weights multiply each contribution by its weight, divide the sum by the positive total weight and then apply any square root. Preserve units and precision through aggregation.

For [VN-04](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#2-how-is-loss-measured) match eligible cases, report requested, predicted and scored counts, and preserve omissions and each method's own coverage. A zero outcome precludes ordinary percentage error but can enter both measures here. A tiny outcome may dominate a percentage comparison. Keep the denominator visible.

## 3. Which result won?

**A3 · For [VN-05](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#3-which-result-wins-on-the-two-months) reveal September 26 and October 25 after fixing all three [August paths](53-Calculating-conditional-and-lagged-predictions.md).** Each has two requested, predicted and scored amounts with equal weights.

| Method | Predictions | y − p | MAE | RMSE |
| --- | --- | --- | ---: | ---: |
| Activity | 28, 30 | −2, −5 | 3.5 | √14.5 |
| Activity and survey | 29, 31 | −3, −6 | 4.5 | √22.5 |
| August held fixed | 27, 27 | −1, −2 | 1.5 | √2.5 |

For [VN-06](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#3-which-result-wins-on-the-two-months) the fixed reference wins on both losses. Adding the survey improves [training R²](51-Fitting-a-line-and-reconstructing-R-squared.md) but raises both losses here. In a separate variant changing the two-factor October projection to 33 gives errors −3 and −8, MAE of 5.5 and RMSE of √36.5. Keep the first assessment intact.

## 4. What is still unknown?

**A4 · Under [VN-07](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#4-how-much-can-the-evidence-settle) with September alone revealed, both losses for the two-factor path equal three on one of two dates.** With no common outcome preserve coverage and withhold the paired loss. Where only rounded results exist, [test the supported range](../08-Recipient-verification/13-Verifying-precision-and-rounding.md) for possible reversals.

For [VN-08](../../../02-What/01-Stratbox/01-Statistical-objects/58-Prediction-errors-and-loss.md#4-how-much-can-the-evidence-settle) state the eligible dates, outcome issues, comparison and loss. Two decisions cannot establish enduring [predictive value](50-Comparing-predictions-with-a-feasible-baseline.md). A different path, loss, origin or use of these outcomes for selection changes the assessment.

**FIXED.** Preserve error orientation, outcome edition and denominator through every comparison.

**BOUNDED_OPEN.** Use qualified weights and loss under the declared question. Test reversal of sign, revision, absent outcomes and a zero.
