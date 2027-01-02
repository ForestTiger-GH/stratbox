# Reserving dates for prediction assessment

**Reserve the economic dates before filtering missing values.** A missing October outcome leaves a gap in a September–October assessment. Pulling August into the assessment would change the question.

**Target Stratbox procedure.** For evaluating a fixed prediction or a repeatable rule. A descriptive reconstruction remains possible even when past inspection precludes a fresh test.

## Contents

1. Set the decision calendar.
2. Trace the last information used.
3. Fix the predictions before revealing results.
4. Qualify an assessment after inspection.

## 1. Which choices are fixed?

**A1 · Under [VK-01](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#1-which-dates-are-reserved) choose the origin, target periods, leads, eligible outcome edition, release cutoff, baseline, loss and weights before reviewing outcomes.** For example, reserve September and October from the end of August. Keep both positions even when neither has been reported.

For [VK-02](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#1-which-dates-are-reserved) fix the training end, [earlier inputs](../03-Interpretation-and-alignment/30-Establishing-dates-for-fitting-and-scoring.md), any rolling updates, separation for overlapping windows and the role of each block. Distinguish dates for choosing a model from dates for assessing the chosen procedure. Preserve changes to the plan with what was visible then.

## 2. Did any later information enter?

**A2 · For [VK-03](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#2-which-information-may-reach-the-fit) reconstruct [actual availability at the origin](../../02-Forecast/02-Calculation-and-revision/05-Checking-a-forecast-input-at-origin.md) for observations, revisions, filters, calendars, adjustment, transformations and model choice.** An August figure published in September cannot be an observed input to the August decision.

Under [VK-04](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#2-which-information-may-reach-the-fit) check even the centring constants. The eight [training amounts](../04-Integration-and-calculation/51-Fitting-a-line-and-reconstructing-R-squared.md) average 152/8 = 19. Including later observations of 26 and 25 would give 203/10 = 20.3. The centred August amount of 27 would fall from 8 to 6.7. Removing two rows after this step leaves their influence on the preparation. Recompute the preparation on eligible evidence and record any earlier inspection.

## 3. What can change at reveal?

**A3 · For [VK-05](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#3-when-are-predictions-fixed) hold the fit, [factor assumptions](../03-Interpretation-and-alignment/31-Entering-a-future-factor-path.md), contributions, predictions by target date, baseline, cutoff and scope before matching outcomes.** Distinguish no prediction from an existing prediction awaiting its outcome. If the original cannot be recovered, identify the unavailable historical comparison.

Under [VK-06](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#3-when-are-predictions-fixed) add the newly eligible observation to the [assessment](../04-Integration-and-calculation/54-Scoring-predictions-on-reserved-dates.md). Preserve the prediction. A revised outcome may justify a restated score under the chosen policy. A revised equation or assumption instead creates a separate prediction with its own information date.

## 4. What if the analyst saw October first?

**A4 · For [VK-07](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#4-which-evaluation-remains-possible) reconstruct a fit excluding the reserved period and its later influences.** If the inspection shaped the model, horizon or display order, identify the exercise as retrospective. Obtain [fresh evidence](../08-Recipient-verification/20-Confirming-a-selected-relationship.md) for an untouched challenge. Retain the answer about how the frozen rule would have behaved if that is supportable.

Under [VK-08](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#4-which-evaluation-remains-possible) with no outcomes retain the fit and eligible estimates and mark measured loss unavailable. With one outcome identify its date and denominator. Require [repeated feasible decisions](../04-Integration-and-calculation/50-Comparing-predictions-with-a-feasible-baseline.md) against the actual alternative before asserting continuing predictive benefit.

**FIXED.** The original plan, available evidence and times of use determine the status of the comparison.

**BOUNDED_OPEN.** Use a fixed or declared rolling origin. Check a late August release, earlier inspection, a changed centre and an absent October.
