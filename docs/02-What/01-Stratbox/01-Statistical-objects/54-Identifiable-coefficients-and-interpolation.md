# Identifiable coefficients and interpolation

Two factors are identical in the historical sample. A forecast assumes they will differ next month. **The history can determine a fitted line while leaving the forecast unresolved.** A particular numerical solution cannot supply the missing evidence.

**Target definition VH-1.** Proposed limits on coefficient reporting, interpolation and routine prediction for an ordinary linear fit with a constant.

## Contents

1. What can the columns distinguish?
2. Which predictions agree across the alternatives?
3. What can an exact fit establish?
4. What can the analyst still use?

## 1. What can the columns distinguish?

**VH-01 · Rank.** Identify the proposed columns including the intercept, their effective number of independent directions and the [precision basis](55-Scale-and-sensitive-coefficients.md) of that judgement. Two rows cannot identify three independent coefficients. More rows still leave a constant factor indistinguishable from an intercept if it never varies.

**VH-02 · Duplication.** If X and Z coincide on every training date and the identified line is 10 + 2X, any two slopes with sum two and the same intercept reproduce it. The allocations (2,0), (1,1) and (0,2) all fit equally well. Report the dependency and withhold individual slope interpretations.

## 2. Which predictions agree across the alternatives?

**VH-03 · Supported combination.** At X = Z = 9 every such equation gives 28. Identify this as a consequence of the reduced relation. It still requires a separate check of extrapolation and [available inputs](57-Conditional-predictions-and-lagged-inputs.md). A numerically unique value need not be an authorised forecast.

**VH-04 · Off the relation.** At X = 9 and Z = 10 the same allocations give 28, 29 and 30. More generally the result is 28 plus the unrestricted slope on Z. The three illustrations do not bound it. Withhold a unique projection from the deficient model. A domain restriction or removal of one term creates a new question.

## 3. What can an exact fit establish?

**VH-05 · Interpolation.** Use the [first three training rows](51-Linear-equations-and-fitted-values.md) with (X,Z,Y) equal to (1,1,13), (2,−1,13) and (3,0,15). The two successive differences imply b − 2c = 0 and b + c = 2 for slopes b and c. The unique solution is an intercept of 11 with slopes 4/3 and 2/3. The fit has ordinary R² of one and zero residual degrees of freedom.

**VH-06 · Identity.** If Y equals 10 + 2X on eight dates with distinct X values, the two-coefficient fit also leaves zero residuals. There are now six residual degrees of freedom. Investigate formula reuse, shared input, rounding or an exact relationship. A zero residual estimate cannot by itself justify a routine [significance test](56-Uncertainty-in-a-fitted-slope.md).

## 4. What can the analyst still use?

**VH-07 · Response.** Distinguish an unidentified model, a perfectly determined interpolation, a numerically unstable estimate and a well-supported exact accounting equality. Keep observable values and supported descriptive findings. Withhold routine prediction and inferential claims from interpolation alone. Identify the missing evidence for each requested use.

**VH-08 · Revision.** Let the analyst request a longer history, a different factor or an explicitly reduced model. Preserve the original attempt and show which sample or meaning changed. Introducing a penalty, constraint or preferred allocation requires its own rationale and result. It cannot retrospectively make the original coefficients unique.
