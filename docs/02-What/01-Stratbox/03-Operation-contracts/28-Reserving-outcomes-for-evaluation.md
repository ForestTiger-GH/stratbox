# Reserving outcomes for evaluation

An analyst fits ten months, hides the last two and calls them a test. **The estimates have already used those outcomes.** A shorter displayed line cannot restore an earlier information set.

**Target definition VK-1.** Proposed separation between estimation and evaluation of a fixed prediction or selection rule. The analyst may inspect a descriptive fit first, with an explicit account of the information already consumed.

## Contents

1. Which dates are reserved?
2. Which information may reach the fit?
3. When are predictions fixed?
4. Which evaluation remains possible?

## 1. Which dates are reserved?

**VK-01 · Calendar.** Choose target periods, forecast origin, lead, outcome rule, release cutoff, comparison baseline, loss and weights before examining the reserved results. Reserve calendar positions before applying missing-value exclusions. A missing October cannot silently turn September and October into August and September.

**VK-02 · Plan.** Identify the intended training end, any permitted rolling updates, [support before the start](../04-Data-identity-and-reuse/27-Observations-for-fit-prediction-and-score.md), separation for overlapping windows and the role of each later block. Distinguish an interval used to choose the equation from one used to assess the chosen procedure. Retain the original plan, edits and the information then visible.

## 2. Which information may reach the fit?

**VK-03 · Availability.** Require the actual issues and [usable inputs at the origin](../../02-Forecast/02-Facts-and-calculations/15-Information-at-the-forecast-origin.md), including late corrections, eligibility decisions, transformed values, calendars, adjustment choices and model selection. An August amount released in September cannot be used as observed in an August prediction even when the chart's label says August.

**VK-04 · Preprocessing.** In the [eight-month example](../01-Statistical-objects/51-Linear-equations-and-fitted-values.md) the target mean is 19. Including later amounts 26 and 25 gives 203/10 = 20.3. The centred August value changes from 8 to 6.7. Trace preprocessing as well as factor selection to eligible history. A later adjustment or full-history mean can breach the boundary without inserting a later row into the displayed fit.

## 3. When are predictions fixed?

**VK-05 · Record.** Preserve the actual fit, [factor assumptions](29-Entering-a-future-factor-path.md), contributions, prediction by date, eligible baseline, scope and information cutoff before matching reserved outcomes. Distinguish an unresolved prediction from a prediction with an outcome still pending. If the record is unavailable, state which historical claim cannot be reconstructed.

**VK-06 · Reveal.** A newly available outcome can update the observation and [evaluation](../01-Statistical-objects/58-Prediction-errors-and-loss.md) on its own evidence. It cannot change the prediction being evaluated. A revised outcome can create a restated score under a named outcome policy. Updating the model or the path creates another calculation with its own information date.

## 4. Which evaluation remains possible?

**VK-07 · Prior inspection.** If the earlier fit included a reserved outcome, re-estimate on permitted evidence before reporting an excluded-sample comparison. Account for the analyst's prior knowledge as well. If it influenced the choice, label the exercise retrospective and require [new evidence](26-Confirming-a-selected-relationship.md) for an untouched challenge. A fresh run cannot make revealed information unknown.

**VK-08 · Limits.** With no eligible later observations preserve the fit and possible projections, withhold measured error and identify the missing outcome. Report partial evidence by date and denominator. For claims of sustained usefulness require [repeated eligible decisions](../01-Statistical-objects/50-Predictive-value-against-a-baseline.md) and a comparison with the actual alternative at those dates.
