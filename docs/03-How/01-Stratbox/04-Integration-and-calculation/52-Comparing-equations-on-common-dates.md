# Comparing equations on common dates

**A fall in R² can turn into a gain when the two equations use the same months.** Preserve both original estimates, then request the matched comparison explicitly.

**Target Stratbox procedure.** For isolating a factor's contribution to a historical fit when its history starts late.

## Contents

1. Establish whether the smaller fit is feasible.
2. Recover the equations on common dates.
3. Separate the sample change from the model change.
4. Distinguish cropping, refitting and evaluating.

## 1. Could the larger equation reproduce the smaller?

**A1 · Under [VG-01](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#1-which-comparisons-are-nested) match the response, transformation, dates, weights, intercept, common terms and criterion.** Check that every smaller-model fit remains feasible in the larger model. Setting the additional slope to zero suffices here. Then the minimum SSE cannot rise and ordinary R² at positive common TSS cannot fall.

For [VG-02](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#1-which-comparisons-are-nested) use the [monthly activity example](51-Fitting-a-line-and-reconstructing-R-squared.md) with survey Z now unavailable in January and February. Keep the X-only fit on eight dates and the X and Z fit on six. For a common comparison obtain a second X-only fit from March to August with activity values 3 through 8. Renumbering them 1 through 6 changes the reported intercept and the meaning of the index.

## 2. How do I verify the shorter fits?

**A2 · For [VG-03](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#2-what-changes-when-the-first-two-months-disappear) sum X, Y, X² and XY over the six retained rows.** The sums are 33, 126, 199 and 729. The Y mean is 21 and TSS is 80. The centred product sum is 729 − 33 × 126/6 = 36. The centred X square sum is 199 − 33²/6 = 35/2. Their ratio gives slope 72/35 and the constant is 21 − 5.5 × 72/35 = 339/35.

For [VG-04](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#2-what-changes-when-the-first-two-months-disappear) in the full two-factor example the two removed residuals were zero. Removing them leaves the residual sum and products with both factors zero. The remaining columns have independent directions. The fit remains 10 + 2X + Z with SSE of four. Record the new support despite equality of the coefficients.

## 3. Which difference measures the extra term?

**A3 · For [VG-05](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#3-which-result-answers-the-question) compare the last two rows below.** Use the new residual sum 80 − 36 × 72/35 = 208/35.

| Dates | Terms beyond constant | SSE | TSS | R² |
| --- | --- | ---: | ---: | ---: |
| January to August | X | 8 | 176 | 21/22 |
| March to August | X | 208/35 | 80 | 162/175 |
| March to August | X and Z | 4 | 80 | 19/20 |

The six-month gain is 17/700. The eight-month gain of 1/44 requires Z throughout. For [VG-06](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#3-which-result-answers-the-question) the last row less the first gives −1/220 and changes model and sample together. If no common fit is possible, report each available result with its separate scope.

## 4. Did the screen change or the equation?

**A4 · For [VG-07](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#4-which-shortcuts-change-the-interpretation) crop the original chart to six months.** The equation remains 10 + 2X. Its six residuals have SSE of six. Refitting decreases that by 2/35. Preserve all three actions distinctly, including any decision to measure the old line on the short interval.

Under [VG-08](../../../02-What/01-Stratbox/01-Statistical-objects/53-Comparing-models-on-common-dates.md#4-which-shortcuts-change-the-interpretation) compare [feasible predictions](50-Comparing-predictions-with-a-feasible-baseline.md) on paired reserved outcomes with their information sets, omissions and coverage. If the outcomes informed selection, record that use and obtain separate evidence before claiming untouched evaluation.

**FIXED.** The isolated training comparison holds the sample and common specification fixed.

**BOUNDED_OPEN.** Start from the separate fits or request matched fits together. Reconcile the original and common-date contrasts without changing the saved equations.
