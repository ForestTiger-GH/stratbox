# Uncertainty in a fitted slope

The same four observation dates can give a conventional variance estimate of 0.01 on average while the fitted slope has variance 0.08. **Dependence between errors can make the fitted line look much more precise than it is.**

**Target definition VJ-1.** Proposed evidence and refusal conditions for uncertainty in regression. The basic descriptive fit does not confer automatic tests, probabilities or intervals.

## Contents

1. Which uncertainty is being requested?
2. What can repeated samples show?
3. Which assumptions govern a test?
4. What may the analyst report?

## 1. Which uncertainty is being requested?

**VJ-01 · Object.** Distinguish variation of a fitted coefficient across hypothetical samples, uncertainty about a conditional mean, a prediction interval for a new outcome and sensitivity to an assumed [factor path](../03-Operation-contracts/29-Entering-a-future-factor-path.md). Identify the target, units, confidence or coverage convention, information set and whether factors are treated as fixed.

**VJ-02 · Model.** Require a defensible account of the design, independent directions, conditioning, missing observations, serial dependence, changing spread, common shocks, relevant selection and error behaviour. For one regressor with an intercept, the conventional slope variance estimate divides residual mean square by the sum of squared deviations of X. Its use depends on the assumptions.

## 2. What can repeated samples show?

**VJ-03 · Exact example.** Fix X at −3, −1, 1, 3 with true intercept and slope zero. Its sum of squares is 20. Let u, v, w and t vary independently over −1 and +1 with equal probability. Form Y from the indicated disturbances. The fitted slope is the sum of the four XY products divided by 20. The conventional variance estimate is SSE/40 because two residual degrees of freedom remain.

**VJ-04 · Challenge.** For each row average over all 16 sign assignments with their multiplicities. Mean slope is zero. Its variance therefore equals its mean square. Report the comparison under the generating assumptions.

| Disturbances in date order | Variance of fitted slope | Mean conventional estimate |
| --- | ---: | ---: |
| u, v, w, t | 1/20 | 1/20 |
| u, u, v, v | 2/25 | 1/100 |
| 2u, v, w, 2t | 37/200 | 19/200 |

In the middle case the slope depends on the difference between the two shared shocks. The fitted line absorbs much of that variation, leaving small residuals. The last case changes the spread at the extremes.

## 3. Which assumptions govern a test?

**VJ-05 · Standard error.** Require the estimator of coefficient variance, applicable assumptions, scale, degrees of freedom and any correction or dependence treatment. A zero residual degree count, unidentified slope or unsupported covariance rule prevents a routine standard error. An observed small SSE cannot supply the missing justification.

**VJ-06 · Test.** For a t statistic identify the null value and divide the signed coefficient difference by its supported positive standard error. A probability also requires the reference law, tails, degrees of freedom where applicable and [selection history](49-Uncertainty-after-a-search.md). A large ratio alone supplies no reference distribution. The table illustrates a variance discrepancy, without specifying a rejection probability.

## 4. What may the analyst report?

**VJ-07 · Scope.** Require a separately qualified method before showing inferential results. Identify the effect of [common trends](47-Common-trends-seasons-and-shocks.md), repeated model comparisons, [sensitive coefficients](55-Scale-and-sensitive-coefficients.md) and breaks on that use. A small probability under the specified null cannot establish causation, the probability of a useful forecast or the adequacy of the assumptions.

**VJ-08 · Partial result.** Preserve the dated observations, [fit and residuals](51-Linear-equations-and-fitted-values.md) and material reservations where meaningful. Mark unavailable tests, intervals or bounds with their own reasons. Keep a scenario range distinct from an interval with stated coverage. A missing uncertainty measure cannot become zero on export.
