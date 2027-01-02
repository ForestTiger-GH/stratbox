# Assessing uncertainty in a fitted slope

**A small residual sum can coincide with a highly variable slope.** In one four-date experiment the conventional variance estimate averages 0.01 while the actual variance is 0.08.

**Target Stratbox procedure.** For deciding whether a descriptive fit supports a standard error, test or interval under a specified model.

## Contents

1. Identify the uncertainty and the proposed model.
2. Reconstruct three exact experiments.
3. Review a proposed test.
4. Return a qualified result.

## 1. What is random in the question?

**A1 · Under [VJ-01](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#1-which-uncertainty-is-being-requested) name the quantity, units, information, coverage convention and whether the factors are fixed.** Separate variation of a fitted slope over repeated samples, uncertainty about a conditional mean, a new outcome with its disturbance and changes across supplied assumptions.

For [VJ-02](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#1-which-uncertainty-is-being-requested) establish the design, [independent directions and conditioning](21-Checking-coefficients-under-changes-of-scale.md), missingness, serial dependence, common shocks, changing spread, error behaviour and selection. For a single factor and constant the conventional slope variance estimate divides residual mean square by the centred factor square sum. Check the assumptions authorising its use.

## 2. What changes if two dates share a shock?

**A2 · For [VJ-03](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#2-what-can-repeated-samples-show) fix X at −3, −1, 1, 3 with true intercept and slope zero.** For each assignment of four independent, equally likely signs u, v, w and t use the disturbances below as Y. The X values sum to zero and their squares to 20. Fit a constant equal to the Y mean and slope equal to the sum of XY divided by 20. Compute the four residuals and divide SSE by 40 for the conventional variance estimate.

For [VJ-04](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#2-what-can-repeated-samples-show) average over all sixteen assignments, retaining repetitions. Each slope has mean zero by sign symmetry. Compare the average squared slope to the average estimate.

| Y in order | Slope variance | Average conventional estimate |
| --- | ---: | ---: |
| u, v, w, t | 1/20 | 1/20 |
| u, u, v, v | 2/25 | 1/100 |
| 2u, v, w, 2t | 37/200 | 19/200 |

In the middle experiment equal signs produce a constant and zero slope. Opposite signs give slopes of magnitude 2/5 and SSE of 4/5. Each event takes half the assignments. Much of the common movement has entered the line. In the last experiment observations at the extremes have larger disturbances. These comparisons concern moments under the given populations.

## 3. Can the ratio be used?

**A3 · Under [VJ-05](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#3-which-assumptions-govern-a-test) require a qualified variance estimator, its scale, degrees of freedom and any correction or dependence treatment.** An unidentified slope, zero residual degrees or unsupported covariance rule prevents a routine standard error.

Under [VJ-06](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#3-which-assumptions-govern-a-test) subtract the hypothesised value from the coefficient and divide by its supported positive standard error for a t statistic. Require the reference law, tails, applicable degrees of freedom and [selection history](19-Checking-uncertainty-after-a-search.md) before assigning a probability. Even exact agreement of the two variances in the first experiment cannot establish the reference law for that statistic.

## 4. What accompanies the line?

**A4 · For [VJ-07](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#4-what-may-the-analyst-report) qualify the method separately for [common trends](../04-Integration-and-calculation/48-Checking-common-patterns-and-controls.md), model comparisons, sensitive coefficients and breaks.** A small probability under the stated null establishes neither cause nor a useful forecast. State the unresolved assumptions.

For [VJ-08](../../../02-What/01-Stratbox/01-Statistical-objects/56-Uncertainty-in-a-fitted-slope.md#4-what-may-the-analyst-report) keep [dated amounts, fit and residuals](../04-Integration-and-calculation/51-Fitting-a-line-and-reconstructing-R-squared.md) where justified. Mark each unavailable test, bound or interval with its reason in the delivered copy. Keep a scenario range distinct from an interval with stated coverage. An absent standard error cannot be exported as zero.

**FIXED.** Each uncertainty claim requires its own estimand, assumptions and supporting calculation.

**BOUNDED_OPEN.** Offer a separately justified method or a descriptive answer. Test dependence, nonconstant spread and a missing field on export.
