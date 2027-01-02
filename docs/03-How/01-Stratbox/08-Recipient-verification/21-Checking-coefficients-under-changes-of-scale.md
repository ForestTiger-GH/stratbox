# Checking coefficients under changes of scale

**First ask whether the observations can distinguish the factors. Then ask how much of that distinction survived conversion.** These checks can clear a historical fit while leaving a new prediction unusable.

**Target Stratbox procedure.** For reviewing effective rank, exact fits and sensitive coefficients before interpretation or reuse.

## Contents

1. Recover the numerical basis.
2. Vary coefficients without moving the fitted points.
3. Check an exact fit.
4. Distinguish rescaling from a new coordinate.
5. Bound the consequence and release supported fields.

## 1. What reached the fit?

**A1 · Under [VI-01](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#1-what-precision-reached-the-calculation) recover the original signs, units, scale, precision, transformations, representation and [training dates](../03-Interpretation-and-alignment/30-Establishing-dates-for-fitting-and-scoring.md).** Trace where distinctions disappeared. If values differ in the source but round to one recorded amount, recover eligible originals or retain a limitation on variation.

For [VI-02](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#1-what-precision-reached-the-calculation) require the effective centring, scaling, conditioning measure and its scale, rank criterion, tolerance and the accuracy required of each result. Compare methods on the same economic rows and precision terms. A single threshold cannot certify every use.

Under [VH-01](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#1-what-can-the-columns-distinguish) check how many independent column directions can be resolved, including the constant. Two rows cannot identify three independent coefficients. Even a long history cannot separate a constant factor from the intercept.

## 2. Can equally good equations disagree?

**A2 · For [VH-02](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#1-what-can-the-columns-distinguish) suppose X and Z coincide on every training date and the reduced fit is 10 + 2X.** Write every compatible equation as 10 + 2X + c(Z − X). Every c gives the same history. Withhold separate slopes.

For [VH-03](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#2-which-predictions-agree-across-the-alternatives) at X = Z = 9 every equation gives 28. Name the reduced relation and check extrapolation, availability and authority separately. Under [VH-04](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#2-which-predictions-agree-across-the-alternatives) at X = 9 and Z = 10 the answer becomes 28 + c. The values 28, 29 and 30 for c of zero, one and two illustrate the ambiguity. They set no bounds. Withhold the unique projection.

## 3. What did zero residuals cost?

**A3 · For [VH-05](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#3-what-can-an-exact-fit-establish) take only January to March in the [activity and survey fit](../04-Integration-and-calculation/51-Fitting-a-line-and-reconstructing-R-squared.md).** The successive differences imply b − 2c = 0 and b + c = 2. The slopes are 4/3 and 2/3 and the constant is 11. All three observations fit. Rank three on three dates leaves zero residual degrees and no adjusted R².

For [VH-06](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#3-what-can-an-exact-fit-establish) instead let Y equal 10 + 2X exactly over eight distinct X values. Six residual degrees remain. Inspect formula reuse, common construction, rounding and exact economic identities before interpreting the zero residuals. Neither example suffices for a routine [significance test](22-Assessing-uncertainty-in-a-fitted-slope.md).

## 4. Did the information change?

**A4 · For [VI-03](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#2-which-changes-merely-rescale-a-term) replace activity by 10¹²X and the survey by 10⁻⁹Z in the full example.** Slopes become 2 × 10⁻¹² and 10⁹. Recover the original constant, fitted amounts, residuals and meaningful projections within justified limits. Investigate any change of rank. Under [VI-04](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#2-which-changes-merely-rescale-a-term) retain the training centres and scales for application. Return coefficients in original units or provide the complete conversion. Using reserved observations to recalculate the centre changes the information basis.

For [VI-05](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#3-when-are-two-columns-almost-the-same) use W = X + Z/10¹⁰ in fixed numerical units. The same equation becomes 10 − 9,999,999,998X + 10,000,000,000W. Recover Z as 10¹⁰(W − X). Under [VI-06](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#3-when-are-two-columns-almost-the-same) with X fixed at nine, W of 9.0000000001 means Z of one and a fitted amount of 29. At W of 9.000001 the implied Z is 10,000 and the amount is 10,028. This large movement survives exact arithmetic. Rounding W to X throughout training would instead erase a direction.

## 5. What can be trusted?

**A5 · Under [VI-07](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#4-which-results-are-usable) at fixed X and coefficients propagate ±0.00000000005 in W to ±0.5 million.** Where X and W move together through construction, impose their joint restrictions. If both increase by one while Z stays fixed, the amount changes by two million. Combining independent extremes could imply impossible survey values. Distinguish input limits from coefficient uncertainty and a new disturbance.

Under [VH-07](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#4-what-can-the-analyst-still-use) and [VI-08](../../../02-What/01-Stratbox/01-Statistical-objects/55-Scale-and-sensitive-coefficients.md#4-which-results-are-usable) report supported observations and history, distinguishing unresolved slopes, interpolation, sensitivity and a substantiated identity. Withhold individual fields and routine predictions lacking support. Preserve the underlying estimates even when the display is rounded.

For [VH-08](../../../02-What/01-Stratbox/01-Statistical-objects/54-Identifiable-coefficients-and-interpolation.md#4-what-can-the-analyst-still-use) retain the attempt and identify a remedy by purpose. Longer history, another factor, a reduced equation, a constraint or a penalty each needs a new request and rationale. Record changes to sample and interpretation.

**FIXED.** Release each quantity only at a precision and scope its evidence supports.

**BOUNDED_OPEN.** Use qualified rank and sensitivity methods. Check equivalent units, duplicate columns, interpolation and the two very close W inputs.
