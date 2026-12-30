# Regression fit and conditional forecasts

**Adding a factor raises R² from 0.9545 to 0.9773 and increases the next two months' mean absolute error from 3.5 to 4.5 million.** Both statements can be true. One measures how closely a line describes eight known amounts. The other compares two predictions with outcomes excluded from estimation.

An analyst wants to compare models for monthly loan disbursements. The ten months are invented. The calculation illustrates ordinary, equally weighted least squares with a constant. It establishes an arithmetic comparison on these months, with no claim about economic causation or lasting forecast skill.

## Contents

1. Set aside the two outcomes and identify the calendar comparisons.
2. Fit two equations to the same eight amounts.
3. Find the apparent reversal when the available months change.
4. Calculate prediction errors as outcomes become available.
5. Check what the analyst could have known at the forecast date.

## 1. Ten dates and several different samples

Take Y in millions of one currency, X a monthly trend counting from January and Z a dimensionless factor. The historical amounts are comparable monthly flows. For the main example assume all eight historical observations and factor values were available at the end of August. The analyst fixes both equations and supplies the future Z assumptions then. The last column is revealed later.

| Month | X | Z | Y available in August | Y revealed later |
| --- | ---: | ---: | ---: | ---: |
| January | 1 | 1 | 13 | — |
| February | 2 | −1 | 13 | — |
| March | 3 | 0 | 15 | — |
| April | 4 | 0 | 19 | — |
| May | 5 | 0 | 21 | — |
| June | 6 | 0 | 21 | — |
| July | 7 | −1 | 23 | — |
| August | 8 | 1 | 27 | — |
| September | 9 | 1 | — | 26 |
| October | 10 | 1 | — | 25 |

First examine the last monthly change. August exceeds July by 4 million, or 100 × 4 / 23 ≈ 17.39%. Three alternatives expose the selection behind that percentage.

- Remove July's amount. The previous observed amount is June's 21. The increase of 6 spans two months. The five monthly comparisons ending in February through June still have both endpoints. A calculation that failed on the whole request supplies no partial results by itself.
- Replace July with a reported zero. The increase is 27 million. Percentage growth relative to that zero is undefined.
- Remove only July's **factor**. Both monthly amounts still support the 17.39% comparison. A complete-case fit using that factor loses July.

Return to the full table. For this question fit **amounts**. Fitting growth rates would change the target, units and eligible months. Exclude both later outcomes before selecting, transforming or scaling the training data. The eight amounts have mean 19. Including the two later outcomes raises the mean to 20.3. Even a centered August value would then carry later information.

## 2. Two fits on a common history

For a candidate equation let the residual be observed Y less fitted Y. Ordinary least squares minimises the sum of squared residuals, SSE. With a constant, compare SSE with the sum of squared deviations of Y from its sample mean, TSS. Here the eight amounts sum to 152 and their squares sum to 3,064. Thus TSS = 3,064 − 152² / 8 = 176 in squared millions.

| History from January through August | Fitted equation | Residuals in month order | SSE |
| --- | --- | --- | ---: |
| Trend only | Ŷ = 10 + 2X | 1, −1, −1, 1, 1, −1, −1, 1 | 8 |
| Trend and factor | Ŷ = 10 + 2X + Z | 0, 0, −1, 1, 1, −1, 0, 0 | 4 |

Check each row by multiplying its residuals by the corresponding X values and adding. The result is zero. Each row also sums to zero and the second has zero cross-product with Z. Any change to the fitted vector is a linear combination of the included columns and so has zero cross-product with these residuals. The new SSE is the old SSE plus the squared length of that change. This proves minimality. The columns are independent here, so the coefficients are unique.

The fraction of sample variation explained is R² = 1 − SSE / TSS. The two values are 21/22 and 43/44. The second model could always copy the first by setting the extra slope to zero. On the **same rows**, with the same target, weights and constant, adding the term cannot worsen the minimum SSE. If Y were constant, the denominator would be zero.

An adjustment for the number of fitted coefficients uses 1 − (1 − R²)(n − 1)/(n − p), where n is the sample size and p includes the constant. With n = 8 and p equal to 2 or 3 this gives 125/132 and 213/220. The adjustment can penalise additional terms. Both quantities still describe the estimation data.

## 3. A change of months that leaves the equation intact

Suppose Z is unavailable before March. Keep the original numbering of X. For the six remaining months the target mean is 21 and TSS is 80. The two-factor residuals lose two zeros, so their sums and all required cross-products stay zero. The **same** equation remains optimal. Its R² changes to 19/20.

Refit the trend alone on those six months. The sums of X, Y, X² and XY are 33, 126, 199 and 729. The slope is (729 − 33 × 126 / 6) / (199 − 33² / 6) = 72/35. The intercept is 339/35. The residual sum of squares is 208/35.

| Comparison of R² | Difference | Reading |
| --- | ---: | --- |
| Both fits on March through August | 19/20 − 162/175 = +17/700 | The extra term improves fit on these months |
| Two factors on six months against trend on eight | 19/20 − 21/22 = −1/220 | The comparison also changes the observations |

Cropping a picture to six months leaves the eight-month fit intact. Re-estimating on that window changes what the statistic describes. Record the months actually used, including interior exclusions. Even equal first and last dates and sample sizes can hide different omissions.

## 4. The two reserved outcomes

Return to the eight-month fits. Substitute (9, 1) and (10, 1) for (X, Z). Both trend values are outside the estimation range. Compare the resulting predictions with a rule that holds August's 27 for both future months.

Define error as outcome less fixed prediction. Mean absolute error (MAE) averages the magnitudes. Root mean squared error (RMSE) takes the square root after averaging the squares. Both have the original unit, millions here.

| August rule | September, October predictions | Errors after reveal | MAE | RMSE |
| --- | --- | --- | ---: | ---: |
| Trend | 28, 30 | −2, −5 | 3.5 | √14.5 ≈ 3.8079 |
| Trend and factor | 29, 31 | −3, −6 | 4.5 | √22.5 ≈ 4.7434 |
| August amount | 27, 27 | −1, −2 | 1.5 | √2.5 ≈ 1.5811 |

With only September revealed, the second equation has one absolute error of 3. Its October error is still unknown. Scoring only the revealed month gives an assessment of one month. Before either reveal there is no measured error. If competing methods cover different dates, first compare them on the same eligible dates and report omissions separately.

An alternative assumption of Z = 3 in October gives 33 instead of 31. Its October error is −8, making the two-month MAE 5.5 and RMSE √36.5. This changes neither the original equation nor its fit. Keep the original assumptions if the question concerns what was predicted in August.

## 5. The information available in August

The same numbers can support different accounts. If the factor values were learned only in October, the calculation using them describes a retrospective relation. If August's target was released in September, the eight-row fit itself lacks support at the stated origin. A held-out score also loses its value as an independent test when the analyst uses it to select among many equations and then presents the winner on those same months.

A preceding value of Y as a predictor creates a further choice. Suppose the rule is simply to repeat the previous amount. In August, using the fixed 27 for both months is feasible. A September update could use the newly observed 26 to predict October. The latter is a different forecast origin. More generally, an October calculation needing September's outcome must use a declared substitute, wait for the outcome or remain unresolved.

A useful description accompanies the comparison with the quantity, units, fitting months, estimation rule, assumption date, actual matched outcomes and reference rule. The higher R² and higher MAE here answer different questions. Two observations settle the displayed arithmetic. Repeated evaluation on future dates under the same information rules would be needed to judge a persistent advantage.

## Related reading

- [Coefficient stability and residual uncertainty](04-Coefficient-stability-and-uncertainty.md)
- [A common trend and a search for peers](02-Common-movements-and-selected-correlations.md)
- [The claim behind a forecast](../../02-Forecast/01-Assumptions-and-information-sets/01-Forecast-claims-and-revisions.md)
- [Which past errors were available](../../02-Forecast/01-Assumptions-and-information-sets/04-Availability-of-past-forecast-errors.md)
