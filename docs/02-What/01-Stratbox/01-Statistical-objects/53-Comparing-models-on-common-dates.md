# Comparing models on common dates

A second factor becomes available only in March. The larger model appears to have a lower R². **On the same six months the second factor improves the fit.** The conclusion changes with the dates of the comparison.

**Target definition VG-1.** Proposed comparison of competing equations with different eligible histories. Retain each valid original estimate and distinguish a new estimation on common dates.

## Contents

1. Which comparisons are nested?
2. What changes when the first two months disappear?
3. Which result answers the question?
4. Which shortcuts change the interpretation?

## 1. Which comparisons are nested?

**VG-01 · Same problem.** Establish the same response, transformation, support, weights, fitting criterion, intercept and common terms. The larger model must permit the smaller model's entire fitted space. With ordinary least squares it can then set the extra coefficient to zero. On this basis minimum SSE cannot rise and [ordinary R²](52-R-squared-and-the-reference-mean.md), where defined, cannot fall.

**VG-02 · Actual samples.** In the [eight-month example](51-Linear-equations-and-fitted-values.md) let Z be unavailable for January and February. Keep X available for all eight dates. The X-only result uses eight rows and the X and Z result now uses six. Retain both actual histories, then establish a second X-only fit on the six common dates. Keep the original index values 3 through 8.

## 2. What changes when the first two months disappear?

**VG-03 · Short sample.** For March through August the mean of Y is 21 and TSS is 80. The sums of X, Y, X² and XY are 33, 126, 199 and 729. The new single slope is (729 − 33 × 126/6)/(199 − 33²/6) = 72/35. The constant is 339/35.

**VG-04 · Second factor.** In the complete two-factor example the first two residuals were zero. Removing these dates leaves every required residual cross-product at zero. The remaining columns still identify the equation, so 10 + 2X + Z remains optimal. Retain its changed sample despite unchanged coefficients.

| Used dates | Factors | SSE | TSS | R² |
| --- | --- | ---: | ---: | ---: |
| January–August | X | 8 | 176 | 21/22 |
| March–August | X | 208/35 | 80 | 162/175 |
| March–August | X and Z | 4 | 80 | 19/20 |

## 3. Which result answers the question?

**VG-05 · Increment.** On the six matching dates the increase in R² is 19/20 − 162/175 = 17/700. This isolates the incremental training fit for the stated comparison. On the original unrestricted eight dates with Z present the increase was 1/44. Only the six-month comparison is available if Z starts in March.

**VG-06 · Different scope.** Comparing the last and first rows gives 19/20 − 21/22 = −1/220. Record that result as a contrast of model and sample together. It cannot measure the isolated effect of Z. If no comparable fit can be established, retain each available result with its separate limits.

## 4. Which shortcuts change the interpretation?

**VG-07 · Refit.** Hiding January and February on a chart preserves the original coefficients and fit. Measuring errors of that fixed equation on the last six observations is another question. For the long X-only equation those six residuals have SSE of six. Refitting reduces that to 208/35. Preserve the [choice and consequences](../04-Data-identity-and-reuse/28-Reusing-a-fitted-analysis.md).

**VG-08 · Evaluation.** Training R² cannot settle which equation predicts better. Require [reserved outcomes](../03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md) on the same information basis and compare errors on matched cases with omissions and coverage exposed. A selection made after seeing those outcomes changes their role in any later claim.
