# Coefficient stability and uncertainty

**A least-squares line can describe the historical observations precisely while a small change in a future input moves its prediction from 29 to 10,028.** Even with perfectly stable arithmetic, a small residual sum can understate the variation of the slope across repeated samples.

Three questions help separate the causes. Can the data distinguish the coefficients? Can the recorded precision distinguish the inputs the formula needs? Does the model of errors describe the way observations vary together? The examples use exact numbers and invented disturbances. No test threshold or economic conclusion follows from them.

## Contents

1. Check when a slope can be identified.
2. Re-express a stable equation in sensitive coordinates.
3. Compare the usual variance estimate with repeated sampling.
4. Explain why persistence and unequal spread change the answer.
5. Decide which interpretation the available evidence permits.

## 1. Distinct coefficients and residual information

Take a fit with a constant and two factors X and Z. If Z always equals X, every pair of slopes with the same sum gives the same fitted values. The observed directions can still determine a unique line in X. A prediction at a future pair where X and Z differ would depend on the unresolved division between slopes. A constant predictor duplicates the intercept in the same way.

Now give the analyst three distinct rows.

| X | Z | Observed amount in millions |
| ---: | ---: | ---: |
| 1 | 1 | 13 |
| 2 | −1 | 13 |
| 3 | 0 | 15 |

Subtract consecutive equations. For slopes b and c the conditions are b − 2c = 0 and b + c = 2. Thus b = 4/3, c = 2/3 and the intercept is 11. All observations fit exactly. Three independent coefficients consumed all three rows. There is no residual degree of freedom for estimating the error variance from this fit. More rows help only if they supply the information needed for the particular question.

## 2. Two nearly parallel columns

Consider a different, already fitted relation in millions, Ŷ = 10 + 2X + Z. Assume X and Z can vary independently and the original observations distinguish the slopes. Replace the second coordinate by W = X + Z / 10,000,000,000. In exact arithmetic the substitution is reversible. Recover Z by multiplying W − X by ten billion. It follows that

**Ŷ = 10 − 9,999,999,998 X + 10,000,000,000 W.**

Every fitted value, residual and R² on the exactly converted data survives. But holding W fixed while increasing X now moves the implied Z in the opposite direction by ten billion times the increment. The large negative coefficient answers a different question from the original positive slope.

| X | W supplied | Implied Z | Prediction in millions |
| ---: | ---: | ---: | ---: |
| 9 | 9.0000000001 | 1 | 29 |
| 9 | 9.0000000000 | 0 | 28 |
| 9 | 9.0000010000 | 10,000 | 10,028 |

The third input differs from the first by 0.0000009999. The predicted change of 9,999 follows directly from that difference. Rounding the first W to six decimal places instead produces the **second** row. It does not itself produce the third. Rounding every training W to X can even destroy the distinction needed to estimate two slopes.

Suppose X is exact but W is known only within 0.0000005. The resulting uncertainty in this prediction alone can reach 5,000 million either way, provided the corresponding Z values are possible. A credible narrower range for Z constrains that conclusion. No extra digits in the solver repair a lost input distinction.

Simply changing units is a different operation. Replacing Z by 1,000Z divides its slope by 1,000 and leaves the other coefficient fixed. A sound comparison transforms future inputs and their precision as well. A numerical procedure may treat two nearly parallel columns as indistinguishable at a declared tolerance. The algebra alone supplies no universal tolerance.

## 3. A four-date error experiment

Fix X at −3, −1, 1, 3. Let the true mean of Y be zero at each date. Fit an intercept and slope to four disturbances e₁ through e₄. The mean of X is zero and its squared length is 20. The estimated slope is

**b = (−3e₁ − e₂ + e₃ + 3e₄) / 20.**

Across repeated draws, b has mean zero. Its variance is the mean of b². The usual calculation for independent errors of common variance estimates the variance of b by dividing the residual sum of squares by the two residual degrees of freedom and then by 20. Call this estimate SSE/40. Compare those two quantities under three different ways of generating the disturbances.

Take u, v, w and t independently equal to −1 or 1 with equal probability. Each of the 16 sign choices has weight 1/16. In the middle row only u and v matter, so each distinct disturbance sequence occurs four times.

| Disturbances in date order | Mean b² | Mean SSE/40 |
| --- | ---: | ---: |
| u, v, w, t | 1/20 | 1/20 |
| u, u, v, v | 2/25 | 1/100 |
| 2u, v, w, 2t | 37/200 | 19/200 |

## 4. Where the missing variation went

The fitted constant is the average disturbance. The fitted slope absorbs a squared length of 20b². The constant and slope directions are perpendicular, so

**SSE = Σeᵢ² − (Σeᵢ)² / 4 − 20b².**

For independent signs the average of a squared weighted sum is the sum of the squared weights. Every cross term cancels against an opposite sign. Combine coefficients on a repeated sign **before** squaring them.

- **Independent, common spread.** The weighted numerator of b has mean square 20. Dividing by 400 gives 1/20. The average SSE is 4 − 4/4 − 1 = 2.
- **Two shared shocks.** The numerator becomes −4u + 4v. Its mean square is 32. The intercept absorbs an average of 8/4 and the slope absorbs 20 × 32/400. This leaves 0.4 for mean SSE. The usual estimate averages just one eighth of the actual slope variance.
- **Larger endpoint disturbances.** The numerator becomes −6u − v + w + 6t. Its mean square is 74. Total squared length is 10 and the intercept absorbs 10/4 on average. Subtract another 20 × 74/400 to obtain mean SSE of 3.8.

The second row concentrates movement in two time blocks that can resemble a trend. The third puts larger shocks where the slope gives them more weight. A larger historical sample may still have very few distinct shocks. The table measures a discrepancy in average variances for the specified disturbances. It supplies neither a probability of a false alarm under another distribution nor a correction that works for every series.

## 5. The interpretation that survives

Check how predictors are defined, the independent variation actually present, the precision of future values and the range over which a comparison has support. Examine residuals in date order and against fitted values. A run of like signs or a widening spread can motivate a different error model. A tidy plot alone cannot establish independence. A structural break can change the underlying relation itself.

A coefficient describes a change holding specified other coordinates fixed. Whether such a movement is feasible, whether the same relation applies beyond the fitted range and whether intervening on one factor would cause that change require separate evidence. A stable numerical solution, an adequate uncertainty calculation and a useful forecast can fail separately.

## Related reading

- [Fit on a common history and errors on later months](03-Regression-fit-and-conditional-forecasts.md)
- [The effect of selecting among several peers](02-Common-movements-and-selected-correlations.md)
