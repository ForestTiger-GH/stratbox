# R squared and the reference mean

The two-factor equation leaves four units of squared residual variation out of 176 around the mean. **R² is 43/44, about 0.9773.** This score describes the observed training sample.

**Target definition VD-1.** Proposed centred R² and adjusted R² for ordinary unweighted least squares with a constant. Other fit statistics require their own definition and comparison basis.

## Contents

1. Which denominator applies?
2. What changes after the penalty?
3. When is a score unavailable?
4. What does the reader see?

## 1. Which denominator applies?

**VD-01 · Reference.** Compute the sum of squared deviations of the response from its mean on the actual fitted dates, TSS. Use the same response, observations, weights and units for SSE and TSS. For [eight monthly amounts](51-Linear-equations-and-fitted-values.md) the sum is 152 and the sum of squares is 3,064. TSS equals 3,064 − 152²/8 = 176 in squared millions.

**VD-02 · R².** When TSS is positive, report 1 − SSE/TSS. The equations with residual sums of squares eight and four give 21/22 and 43/44. In exact arithmetic the fit can use the mean alone, so the minimum SSE cannot exceed TSS. Investigate an apparent violation before rounding or clipping the display.

## 2. What changes after the penalty?

**VD-03 · Degrees of freedom.** In a fit with uniquely determined coefficients let n count used observations and p count estimated coefficients including the constant. Show both and the residual degrees of freedom n − p. With eight dates the two equations use p = 2 and p = 3, leaving six and five respectively.

**VD-04 · Adjusted R².** For positive TSS, full rank and n greater than p use 1 − (1 − R²) × (n − 1)/(n − p). The examples give 125/132 and 213/220, approximately 0.9470 and 0.9682. A new term can increase ordinary R² and decrease adjusted R². Neither quantity measures errors on unseen dates.

## 3. When is a score unavailable?

**VD-05 · Constant response.** With Y equal to 12 in every month the flat fit may have zero residuals and TSS is zero. Leave both ratios undefined. Keep the amounts, fitted line where supported and the reason. A loss of apparent variation through rounding needs a [precision check](55-Scale-and-sensitive-coefficients.md) before classifying a series as constant.

**VD-06 · Exact fit.** With a nonconstant response and a [full-rank interpolation](54-Identifiable-coefficients-and-interpolation.md), ordinary R² can equal one while adjusted R² is unavailable. An exact identity with more rows than coefficients can give both ratios equal to one. The two cases have different residual information and neither provides automatic evidence for a test or a forecast.

## 4. What does the reader see?

**VD-07 · Scope.** Keep the sample count, actual dates, response and transformation, intercept convention, terms, units and [comparison scope](53-Comparing-models-on-common-dates.md) with the statistic. Show a negative adjusted value when supported. With eight observations, three coefficients and ordinary R² of 0.10 the adjusted value is −0.26.

**VD-08 · Reading.** Distinguish the raw fraction, any display as a percent and differences in percentage points. Use the supported unrounded numbers for comparisons. R² of 0.9773 implies neither a 97.73% probability that a relationship holds nor a 2.27% [prediction error](58-Prediction-errors-and-loss.md).
