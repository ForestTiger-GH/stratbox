# Resolving and scoring a forecast

**A forecast of 115 can miss by one in opposite directions.** If the first outcome is 116 and a correction says 114, the absolute error alone cannot tell an editor which warning to review.

**Target Forecast procedure.** Start with an [authored position](../01-Import-and-comparison/02-Opening-an-independent-forecast.md) and a request to evaluate it. End with a dated assessment, a limited result or an explicit reason why this claim cannot yet be scored.

## Contents

1. Recover the exact claim.
2. Resolve its conditions and select an outcome.
3. Score a number, a path or a warning.
4. Check an uncertainty statement.
5. Declare the scope of the finding.

## 1. Which prediction is being tested?

**A1 · Reconstruct the question.** Under [EO-01](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#1-which-prediction-is-being-judged) recover the document, author or team, scenario, actual occurrence, information date, target, horizon, effective amount and qualifications. Identify whether the user wants the issued forecast, what a recipient received, a trial of a method on matched data or an exploratory revision. A late attachment can answer a different question from the one in a briefing. Keep both.

## 2. Can the case be resolved?

**A2 · Qualify the evidence.** For [EO-02](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#1-which-prediction-is-being-judged) fix entity, coverage, observation interval, event, required conditions and closure rule. Suppose a balance of 115 applies only if a threshold is crossed during June. Check the agreed measure, threshold, treatment of equality and coverage through the close. A confirmed crossing enables the balance check. A complete period with no crossing excludes this conditional case. An open period leaves the trigger possible. A missing day can leave it unknown even after the period ends.

Under [EO-03](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#2-what-resolves-it) record the [independent observation and selection rule](05-Checking-a-forecast-input-at-origin.md), when the rule was chosen and when the evidence became eligible. For a first-release rule use 116 if it qualifies. A latest-by-date rule can use 114 after a verified correction. Retain the former assessment and the [review decision](08-Reviewing-a-revised-outcome.md). A choice made after viewing the scores is a separate retrospective comparison.

For [EO-04](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#2-what-resolves-it) check perimeter, timing, aggregation, scale, precision and method. A group balance cannot settle the value for one member without a valid bridge. Exclude an amount merely copied from the original prediction. Use [the remaining constraints](11-Comparing-forecasts-with-partial-outcomes.md) where appropriate. Record an unavailable amount separately from a confirmed zero.

## 3. What is the error?

**A3 · Apply the declared loss.** For [EO-05](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#3-which-loss-answers-the-question) record direction, unit, weights, threshold and treatment of ties before comparison. For forecast less outcome the two errors are −1 and +1 in millions. Both absolute losses are one million and both squared losses are one squared million. At outcome zero a forecast of 115 still gives an absolute loss of 115. Relative error with that denominator is undefined.

For a [path](12-Scoring-a-path-on-one-history.md) align all required points and apply the declared horizon weights. For a warning such as “above 120 at the close”, identify the close and determine the truth of the strict inequality on the agreed evidence. A value of exactly 120 resolves it as false. A rounded 120 may be inconclusive. A warning with no agreed observable condition remains unscored.

## 4. How should uncertainty be evaluated?

**A4 · Match the forecast form.** Under [EO-06](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#3-which-loss-answers-the-question) preserve the interpretation and resolution rule. Examples use losses where smaller is better.

| Form | Evaluation on the declared target |
| --- | --- |
| Probability 0.7 of exceeding 120 | Square the probability less the event indicator. The loss is 0.09 if true and 0.49 if false. Compare resolved frequency with 0.7 across the declared comparable cases for calibration |
| Predicted 90th percentile of 120 | For an outcome of 125 charge 0.9 times five. For 115 charge 0.1 times five. Retain the level and the amount unit |
| Central 80% interval from 110 to 120 inclusive | Record inclusion and width ten. For an interval score add ten times the distance outside the interval. At 125 this gives 60 |
| Full distribution | Verify common units, cumulative probabilities in increasing threshold order and total mass. One declared evaluation can average binary squared losses for the same fixed list of thresholds. State the weights and limit this result to those thresholds |

An interval justified by reporting precision alone has no coverage probability. A single covered case cannot establish calibration.

## 5. What can another decision use?

**A5 · Limit reliance.** For [EO-07](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#4-what-can-be-concluded) retain date, eligible cases, exclusions, score rule, benchmark and comparable results. Apply a [common population](13-Ranking-forecasters-with-missing-cases.md) before asserting an order. One small error cannot establish skill. If interrupted after selecting the outcome, recover that same selection and the applicable rule before finishing. Reopen changed inputs as another assessment.

For [EO-08](../../../02-What/02-Forecast/02-Facts-and-calculations/18-Which-outcome-resolves-the-forecast.md#4-what-can-be-concluded) keep the prediction, available information, action mandate, decision and realized consequence distinct. Ordering 115 units against demand 116 and 114 gives identical absolute errors. At three per missing unit and one per excess unit the costs are three and one. Include [waiting](15-Selecting-a-forecast-by-a-deadline.md) when it consumes time needed to act. A favorable loss alone cannot establish the choice or the authorization.

**FIXED.** An inapplicable scenario contributes no invented success or failure. The selected outcome and scoring policy remain visible together.

**BOUNDED_OPEN.** The evaluator can choose an appropriate declared score and outcome edition. Change only the selected release and verify that the signed error can reverse at equal absolute loss.
