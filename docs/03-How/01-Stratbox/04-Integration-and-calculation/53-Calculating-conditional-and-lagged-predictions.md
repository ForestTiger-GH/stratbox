# Calculating conditional and lagged predictions

**A September estimate can be available while October still needs a fact.** Check the dated inputs to each term before substituting any numbers.

**Target Stratbox procedure.** For applying an eligible equation to an explicit path at one information origin. The initial calculation stops at a missing required term.

## Contents

1. Establish what each date requires.
2. Calculate two direct paths and a reference.
3. Rebuild a lagged equation.
4. Distinguish an alternative procedure from a later origin.

## 1. Which date can produce an amount?

**A1 · Under [VM-01](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#1-what-makes-a-date-predictable) bind the equation, [estimation sample](../03-Interpretation-and-alignment/30-Establishing-dates-for-fitting-and-scoring.md), full coefficients, units, future dates, information origin and [factor path](../03-Interpretation-and-alignment/31-Entering-a-future-factor-path.md).** Require the inputs for each term and a justified transformation back to the requested quantity. A missing future response alone leaves the calculation possible.

For [VM-02](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#1-what-makes-a-date-predictable) trace dependencies for each target period. Distinguish unavailable input, unstable combination, unsupported model, absent review, withheld answer and valid extrapolation. Retain an independent September answer if only October lacks a factor.

## 2. What follows from the August assumptions?

**A2 · For [VM-03](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#2-which-values-are-conditional) use the [activity fit](51-Fitting-a-line-and-reconstructing-R-squared.md) and substitute X and Z in that order.** Add each contribution at the precision of the fit. Both assumed X values exceed the training maximum of eight.

| Period | X, Z | Constant plus activity | With survey added | August reference |
| --- | --- | ---: | ---: | ---: |
| September | 9, 1 | 10 + 18 = 28 | 28 + 1 = 29 | 27 |
| October | 10, 1 | 10 + 20 = 30 | 30 + 1 = 31 | 27 |

Under [VM-04](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#2-which-values-are-conditional) keep 27 million as the last known amount for both dates at this origin. Substituting September actual of 26 for October's baseline changes the information set. A later miss can include the effect of unrealised assumptions. Avoid attributing it entirely to the fitted coefficients.

## 3. What happens when a factor is the previous amount?

**A3 · For [VM-05](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#3-where-does-a-lagged-model-stop) take February through August responses and pair each with the preceding Y.** In order, the sums of previous amounts, responses, squared previous amounts and paired products are 125, 139, 2,335 and 2,593. The slope is (7 × 2,593 − 125 × 139)/(7 × 2,335 − 125²) = 97/90. Subtract the slope times 125/7 from 139/7 to obtain the constant 11/18.

At August Y of 27 the September result is 1,337/45 million. For October, September Y is still missing at the August origin. Leave the term unresolved.

For [VM-06](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#3-where-does-a-lagged-model-stop) a one-month lag on external X instead needs September X for October. A September assumption supplied in August may satisfy that term. Show the source period and availability. Separate a later measured X even if equal.

## 4. Can I extend the path?

**A4 · Under [VM-07](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#4-which-alternative-is-being-compared) distinguish two other calculations.** Feeding 1,337/45 forward under an expressly recursive rule gives about 32.6331 for October. That rule needs separate review and propagation of uncertainty. Waiting for an observed September 26 and applying the same equation at a new origin gives about 28.6333. Neither amount completes the original gap on its original terms.

For [VM-08](../../../02-What/01-Stratbox/01-Statistical-objects/57-Conditional-predictions-and-lagged-inputs.md#4-which-alternative-is-being-compared) label the result as a conditional projection, replay, historical fit or extension. It may be [assessed](54-Scoring-predictions-on-reserved-dates.md) without submission. A [forecast proposal](../../02-Forecast/01-Import-and-comparison/05-Importing-a-proposed-projection.md) and its adoption or distribution require separate decisions.

**FIXED.** The equation, information date and actual source of every term survive use.

**BOUNDED_OPEN.** Present one date or a path. Challenge a late fact and an implicit recursive substitution and compare both baselines at a common origin.
