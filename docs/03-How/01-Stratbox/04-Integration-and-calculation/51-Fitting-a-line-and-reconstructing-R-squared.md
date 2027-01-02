# Fitting a line and reconstructing R squared

**Start with the dated residuals.** They establish what was fitted, allow another analyst to check the minimum and show which part of the observed variation remains.

**Target Stratbox procedure.** For estimating an ordinary linear equation with equal weights and a constant and checking its descriptive statistics.

## Contents

1. Set up two fits on the same months.
2. Recover the coefficients and check the minimum.
3. Reconcile observed and fitted amounts.
4. Calculate the two R² measures.
5. Handle an undefined or misleading score.

## 1. Which rows and terms enter?

**A1 · Under [VC-01](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#1-what-do-the-symbols-mean) write the fitted value as a constant plus the sum of factor times slope for each term.** Subtract the fitted amount from the observed response to obtain the residual. Choose coefficients minimising the sum of squared residuals, SSE. Keep errors on later observations separate.

For [VC-02](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#1-what-do-the-symbols-mean) take monthly disbursements Y in millions, an activity index X in points and a survey balance Z in units. Use [eight eligible months](../03-Interpretation-and-alignment/30-Establishing-dates-for-fitting-and-scoring.md) known at the end of August. Compare X alone with X and Z. Neither September nor October contributes to preparation or estimation.

## 2. How can I verify the coefficients?

**A2 · For [VC-05](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#3-why-are-these-the-fitted-equations) check that the residuals sum to zero and that their product sums with each included factor vanish.** A change d to the fitted vector is a linear combination of those columns and the constant. Expanding the sum of (residual − d)² leaves the original SSE plus the sum of d² because the cross-term vanishes. No alternative line can reduce the total.

For [VC-06](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#3-why-are-these-the-fitted-equations) subtract training means 4.5, 0 and 19 from X, Z and Y. The centred X and Z product sum is zero. Divide each product sum with centred Y by its own sum of squares. This gives 84/42 = 2 for X and 4/4 = 1 for Z. The constant is 19 − 2 × 4.5 = 10. Omitting Z leaves the X slope and constant unchanged here. With correlated factors solve the terms jointly. Check [identification and numerical accuracy](../08-Recipient-verification/21-Checking-coefficients-under-changes-of-scale.md) before interpreting a solution.

## 3. Where did the fit improve?

**A3 · For [VC-03](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#2-which-values-did-the-equations-fit) recover the following amounts and signed residuals e on the original dates.** Retain omitted positions separately.

| Month | X | Z | Y | 10 + 2X | e | 10 + 2X + Z | e |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| January | 1 | 1 | 13 | 12 | 1 | 13 | 0 |
| February | 2 | −1 | 13 | 14 | −1 | 13 | 0 |
| March | 3 | 0 | 15 | 16 | −1 | 16 | −1 |
| April | 4 | 0 | 19 | 18 | 1 | 18 | 1 |
| May | 5 | 0 | 21 | 20 | 1 | 20 | 1 |
| June | 6 | 0 | 21 | 22 | −1 | 22 | −1 |
| July | 7 | −1 | 23 | 24 | −1 | 23 | 0 |
| August | 8 | 1 | 27 | 26 | 1 | 27 | 0 |

For [VC-04](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#2-which-values-did-the-equations-fit) check both fitted means of 19. SSE falls from eight to four squared millions, entirely through January, February, July and August.

Under [VC-07](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#4-what-do-the-coefficients-permit) at fixed Z another X point raises the fitted amount by two million. At fixed X another survey unit adds one million. The constant concerns zero on both factors, outside the observed range of X. For [VC-08](../../../02-What/01-Stratbox/01-Statistical-objects/51-Linear-equations-and-fitted-values.md#4-what-do-the-coefficients-permit) flag unsupported combinations and [shared construction](../03-Interpretation-and-alignment/28-Tracing-shared-inputs-before-comparison.md). Reversing the response changes the minimisation. A conditional slope alone supplies no causal interpretation.

## 4. What is the reference?

**A4 · For [VD-01](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#1-which-denominator-applies) calculate TSS by squaring deviations of the response from its fitted-sample mean on the identical dates and scale.** Check against 3,064 − 152²/8 = 176 squared millions. Under [VD-02](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#1-which-denominator-applies) divide SSE by positive TSS and subtract from one. The two R² values are 21/22 and 43/44. The mean alone is feasible in each model. Investigate SSE above TSS before rounding or clipping.

For [VD-03](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#2-what-changes-after-the-penalty) count n used rows and p identified coefficients including the constant. Here n = 8, p = 2 or 3 and the residual degrees of freedom are six or five. Under [VD-04](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#2-what-changes-after-the-penalty) for full rank, positive TSS and n greater than p compute adjusted R² as one minus the ratio of SSE/(n − p) to TSS/(n − 1). The results are 125/132 and 213/220. A second factor would need to bring SSE below 8 × 5/6 to improve the adjusted measure here. Any reduction below eight improves ordinary R².

## 5. Which fields survive?

**A5 · Under [VD-05](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#3-when-is-a-score-unavailable) if all eight observations genuinely equal 12, retain the supported flat line and leave both ratios undefined.** First rule out lost precision. Under [VD-06](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#3-when-is-a-score-unavailable) a nonconstant interpolation with n = p may give ordinary R² of one and no adjusted value. An exact identity with more rows and full rank may give two ones. Neither case warrants an automatic [test](../08-Recipient-verification/22-Assessing-uncertainty-in-a-fitted-slope.md).

Under [VD-07](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#4-what-does-the-reader-see) retain dates, n, terms, response transformation, units, intercept and [comparison basis](52-Comparing-equations-on-common-dates.md). Keep negative adjusted scores. For n = 8, p = 3 and ordinary R² of 0.10 the adjusted result is −0.26. For [VD-08](../../../02-What/01-Stratbox/01-Statistical-objects/52-R-squared-and-the-reference-mean.md#4-what-does-the-reader-see) use full precision before displaying a fraction, percentage or percentage-point difference. The gain of 1/44 is about 2.27 percentage points. R² near 0.9773 supplies neither a probability of truth nor a prediction error.

**FIXED.** The equation, observed amounts, residuals and mean reference agree on one sample.

**BOUNDED_OPEN.** Use a qualified numerical method with declared error bounds. Reconstruct the products and scores and challenge zero variation and zero residual degrees separately.
