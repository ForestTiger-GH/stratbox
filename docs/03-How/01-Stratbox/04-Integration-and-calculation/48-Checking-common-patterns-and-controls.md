# Checking common patterns and controls

**Hold the dates fixed when asking how much association survives removal of a shared pattern.** A correlation above 0.98 can fall to zero with every original pair still present.

**Target Stratbox procedure.** For analysts challenging a measured association with common trends, seasons, shocks or fitted controls.

## Contents

1. Decide which movements to keep.
2. Remove known terms on the same dates.
3. Examine an estimated control.
4. Check stability and the scope of the conclusion.

## 1. Which common movement matters?

**A1 · Under [XE-01](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#1-what-do-the-series-share) inspect the histories for trend, changing spread, repeated seasonal movement, [shared inputs](../03-Interpretation-and-alignment/28-Tracing-shared-inputs-before-comparison.md), breaks, isolated episodes and missing intervals.** Identify channels the question should retain. Removing common price changes can help compare real activity while obscuring exposure to nominal amounts.

For [XE-02](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#1-what-do-the-series-share) build a trial over eight quarters with the following known components. Take A = 100 + 3t + 4s + 2u and B = 100 + 3t + 4s + 2v.

| Term | Eight successive values |
| --- | --- |
| t | −7, −5, −3, −1, 1, 3, 5, 7 |
| s | 1, −1, −1, 1, 1, −1, −1, 1 |
| u | 1, 1, −1, −1, −1, −1, 1, 1 |
| v | 1, −1, 1, −1, −1, 1, −1, 1 |

## 2. What accounts for the cross-product?

**A2 · Under [XE-03](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#2-which-movements-survive-removal) check that every term sums to zero and that every pair of distinct terms has zero cross-product.** Their squared lengths are 168, 8, 8 and 8. The common trend contributes 9 × 168 = 1,512. The common season contributes 16 × 8 = 128. Each distinct term contributes 4 × 8 = 32 only to its own squared variation.

For [XE-04](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#2-which-movements-survive-removal) subtract the specified common term from each series and repeat the [linear comparison](47-Calculating-linear-and-rank-correlations.md).

| Comparison | Cross-product | Each sum of squares | Coefficient |
| --- | ---: | ---: | ---: |
| Levels | 1,640 | 1,672 | 1,640/1,672 |
| Trend removed | 128 | 160 | 0.8 |
| Season removed | 1,512 | 1,544 | 1,512/1,544 |
| Both removed | 0 | 32 | 0 |

Zero in the last row settles a linear comparison on those dates. Neither independence nor a causal direction follows.

## 3. What if the controls were fitted?

**A3 · For [XE-05](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#3-which-controls-were-estimated) identify controls, rationale, transformations, intercept convention, estimation sample and common support.** For a linear partial correlation fit each variable on those controls on the same support and correlate the two sets of residuals. Reassess variation, rank of the fitted terms, information lost and uncertainty. If one side fits perfectly, its residual correlation is undefined.

Under [XE-06](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#3-which-controls-were-estimated) recover [seasonal adjustment](../07-Monitoring-and-recovery/20-Refitting-and-reusing-seasonal-estimates.md), parameters, calendar, breaks and choices learned on any wider history. Dividing a full-history adjustment into early and late parts yields retrospective comparisons. For a historical decision use only then-available fits. An estimated residual needs more evidence to be treated as a known innovation.

## 4. How much independent history supports stability?

**A4 · Under [XE-07](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#4-is-the-finding-stable) compare supported regimes and rolling windows.** Retain width, step, coverage and gaps. From 81 changes form 81 − 36 + 1 = 46 windows of length 36 at step one. Adjacent windows share 35 changes. Report the overlap before treating similar findings as corroboration.

For [XE-08](../../../02-What/01-Stratbox/01-Statistical-objects/47-Common-trends-seasons-and-shocks.md#4-is-the-finding-stable) distinguish short-term changes from a proposed long-run relationship. Require the economic basis, persistence evidence, stability and separate review for equilibrium claims. With unresolved trend, breaks or serial dependence restrict the finding to the measured comparison. Preserve uncertainty over [timing](49-Checking-lags-against-release-time.md) and cause.

**FIXED.** The controls, information date and remaining variation govern the conditional comparison.

**BOUNDED_OPEN.** Compare known terms or justified fitted controls on like dates. Test perfect fit and full-history selection.
