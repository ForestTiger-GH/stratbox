# Linear equations and fitted values

For August the observed amount is 27 million. The line using the activity index gives 26. The equation adding the survey gives 27. **The second equation fits August exactly and still misses other months.**

**Target definition VC-1.** Proposed ordinary least squares with an intercept and equally weighted observations. The invented amounts and factors below provide one common calculation for fitting, revision and conditional evaluation.

## Contents

1. What do the symbols mean?
2. Which values did the equations fit?
3. Why are these the fitted equations?
4. What do the coefficients permit?

## 1. What do the symbols mean?

**VC-01 · Equation.** For each [training row](../04-Data-identity-and-reuse/27-Observations-for-fit-prediction-and-score.md), the fitted value is the constant plus the sum of each slope times its factor. Define its residual as the observed response less the fitted value. Estimate the coefficients by minimising the sum of squared residuals, SSE. Keep the dated residuals separate from [errors on later estimates](58-Prediction-errors-and-loss.md).

**VC-02 · Inputs.** Let Y be monthly loan disbursements in millions of currency units, X an activity index in points and Z a survey balance in units. Assume the three series are comparable and available at the end of August. The first equation uses X alone and the second uses X and Z. Neither uses a September or October outcome.

## 2. Which values did the equations fit?

**VC-03 · Evidence.** Make each used row, fitted value and residual available at the supported precision. Preserve any omitted dates and reasons for omission separately. These values are exact in the example.

| Month | X | Z | Y | Fit with X | Residual | Fit with X and Z | Residual |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| January | 1 | 1 | 13 | 12 | 1 | 13 | 0 |
| February | 2 | −1 | 13 | 14 | −1 | 13 | 0 |
| March | 3 | 0 | 15 | 16 | −1 | 16 | −1 |
| April | 4 | 0 | 19 | 18 | 1 | 18 | 1 |
| May | 5 | 0 | 21 | 20 | 1 | 20 | 1 |
| June | 6 | 0 | 21 | 22 | −1 | 22 | −1 |
| July | 7 | −1 | 23 | 24 | −1 | 23 | 0 |
| August | 8 | 1 | 27 | 26 | 1 | 27 | 0 |

**VC-04 · Result.** The equations give 10 + 2X and 10 + 2X + Z respectively. Their squared residuals sum to eight and four in squared millions. Retain the units of the original values and of each diagnostic. Each fitted mean equals the observed mean of 19 on these eight rows.

## 3. Why are these the fitted equations?

**VC-05 · Check.** For each equation the residuals sum to zero. Their products with each included factor sum to zero as well. A change of fitted values is a combination of the included columns and constant. Its product sum with the residuals is therefore zero. The new SSE is the old SSE plus the squared length of that change.

**VC-06 · Uniqueness.** Verify that the constant, centred X and Z give distinct directions for the two-factor fit. The centred factors have zero cross-product and sums of squares 42 and four. Their products with centred Y sum to 84 and four. The slopes are two and one. The constant is 19 − 2 × 4.5 = 10. For other data check [identifiability](54-Identifiable-coefficients-and-interpolation.md) and [numerical precision](55-Scale-and-sensitive-coefficients.md).

## 4. What do the coefficients permit?

**VC-07 · Units.** In the second equation one additional index point at fixed Z raises the fitted amount by two million. One additional survey unit at fixed X raises it by one million. The constant ten million concerns both factors at zero, outside the observed range of X. These are conditional statements about the equation.

**VC-08 · Limits.** Identify unsupported combinations and possible [shared construction](45-Shared-inputs-and-mechanical-association.md). A slope cannot on its own establish a causal effect. Reversing the response and a factor changes the quantity being minimised. Retain the fit evidence and [its quality of description](52-R-squared-and-the-reference-mean.md) independently of a later predictive comparison.
