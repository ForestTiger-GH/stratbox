# Scale and sensitive coefficients

An equation gives 29 million at one proposed pair of inputs and 10,028 million at another. The second input changed by less than a millionth. **Two nearly coincident columns can encode a much larger change in the underlying quantity.**

**Target definition VI-1.** Proposed numerical evidence for a linear fit, interpretation of coefficients and projection. Distinguish units, loss of recorded variation and sensitivity to actual changes.

## Contents

1. What precision reached the calculation?
2. Which changes merely rescale a term?
3. When are two columns almost the same?
4. Which results are usable?

## 1. What precision reached the calculation?

**VI-01 · Evidence.** Preserve original units, signs, source precision, scale, transformations, actual numerical representation and training sample. Identify losses in conversion. Distinct source amounts printed to the same whole unit may become indistinguishable as inputs. Recover the supported values or report the limitation before estimating variation.

**VI-02 · Numerical decision.** Require the effective centring, scaling, rank criterion, tolerance and evidence for any loss of independent directions. Identify the scale on which conditioning was assessed and its consequence at the required accuracy. No single numerical threshold establishes fitness for all uses. A comparison of implementations requires the same economic rows and precision terms.

## 2. Which changes merely rescale a term?

**VI-03 · Independent units.** In [the activity example](51-Linear-equations-and-fitted-values.md) replace X by 10¹²X and Z by 10⁻⁹Z. For unchanged input information the corresponding slopes are 2 × 10⁻¹² and 10⁹. After conversion back, the constant, fitted values, residuals and meaningful predictions should agree within a justified tolerance. A changed rank under a change of units requires investigation.

**VI-04 · Training basis.** Retain centring and scaling determined on eligible training rows. Use that basis for future values. Return coefficients in the stated input units or supply the complete transformation needed to interpret them. Recomputing a mean with [reserved outcomes](../03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md) changes the information basis even if the historical raw values remain untouched.

## 3. When are two columns almost the same?

**VI-05 · New coordinate.** In fixed numerical units set W = X + Z/10¹⁰. The original prediction 10 + 2X + Z becomes 10 − 9,999,999,998X + 10,000,000,000W. Exact history can reproduce the full fit. The enormous slopes now describe changing one nearly identical coordinate while holding the other fixed.

**VI-06 · Sensitivity.** For X = 9 and W = 9.0000000001 the implied Z is one and the prediction is 29. At W = 9.000001 the implied Z is 10,000 and the prediction is 10,028. The change follows in exact arithmetic. A representation that rounds W to X throughout training can instead make the columns [indistinguishable](54-Identifiable-coefficients-and-interpolation.md).

## 4. Which results are usable?

**VI-07 · Bounds.** For fixed X and coefficients in this example, an uncertainty of ±0.00000000005 in W alone implies ±0.5 million in the prediction. Show relevant input and joint uncertainty, including dependence if W was derived from X. Distinguish this sensitivity from uncertainty about parameters or a future disturbance. Do not combine impossible independent extremes.

**VI-08 · Release.** Preserve supportable historical fit evidence even if coefficient interpretation or routine projection is unsafe. Withhold an unstable claim at unsupported precision. Identify the affected fields, alternative scale or factor choice and evidence needed to reconsider them. Never use a rounded display equation in place of the underlying estimates for [evaluation](58-Prediction-errors-and-loss.md).
