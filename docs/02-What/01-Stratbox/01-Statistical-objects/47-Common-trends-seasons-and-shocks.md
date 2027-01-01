# Common trends, seasons and shocks

Two series can have a correlation above 0.98 because they share a trend and a seasonal pattern. **The remaining movements can have zero linear correlation on the very same dates.** Removing those components changes the question.

**Target definition XE-1.** Proposed comparison of original, transformed and conditional associations. The distinction between known effects and estimated controls governs what the reader may conclude.

## Contents

1. What do the series share?
2. Which movements survive removal?
3. Which controls were estimated?
4. Is the finding stable?

## 1. What do the series share?

**XE-01 · Rival explanations.** Inspect the two histories for a common trend, changing spread, repeated seasonal movement, [shared inputs](45-Shared-inputs-and-mechanical-association.md), breaks, isolated episodes and missing intervals. Identify plausible economic channels worth retaining. Removing common inflation can be useful for real activity and misleading for an exposure to nominal amounts.

**XE-02 · Controlled example.** Use eight quarters. Let t run from −7 to 7 by twos. Repeat (1, −1, −1, 1) twice for s. Let u be (1, 1, −1, −1, −1, −1, 1, 1) and v be (1, −1, 1, −1, −1, 1, −1, 1). Define A = 100 + 3t + 4s + 2u and B = 100 + 3t + 4s + 2v. Treat these components as known for this example only.

## 2. Which movements survive removal?

**XE-03 · Accounting.** Preserve the [paired sample and statistic](46-Correlation-of-levels-changes-and-ranks.md). The four vectors are centred and mutually orthogonal. Their squared lengths are 168, 8, 8 and 8. The shared trend contributes 1,512 to the cross-product. The shared seasonal pattern contributes 128. Each distinct movement contributes 32 to its own sum of squares.

**XE-04 · Interpretation.** Make the following comparisons available on identical dates. Zero in the last row concerns a linear relationship. It establishes neither statistical independence nor the causal effect of either series on the other.

| Quantity compared | Cross-product | Sum of squares on each side | Correlation |
| --- | ---: | ---: | ---: |
| Levels | 1,640 | 1,672 | 1,640/1,672 |
| Trend removed | 128 | 160 | 0.8 |
| Season removed | 1,512 | 1,544 | 1,512/1,544 |
| Both removed | 0 | 32 | 0 |

## 3. Which controls were estimated?

**XE-05 · Partial association.** Name the controls, rationale, transformations, intercept convention, estimation sample and common support. For a linear partial correlation compare the two sets of residuals from fitting each variable on the stated controls on that support. Reassess variation, rank, loss of information and uncertainty. A perfect fit on one side leaves no residual correlation to report.

**XE-06 · Timing.** Identify the [seasonal estimate](../04-Data-identity-and-reuse/24-Refitting-and-reusing-seasonal-estimates.md), parameters, breaks, calendar and any control selected on a wider span. Splitting a series adjusted with its whole history yields retrospective subsamples. A historical decision requires the then-available fits. An estimated residual is not automatically a known innovation.

## 4. Is the finding stable?

**XE-07 · Stability.** Show like-for-like estimates by justified regime and rolling window, preserving width, step, coverage and consecutive gaps. With 81 changes there are 46 complete windows of length 36 at step one. Adjacent windows share 35 changes. Report that overlap before interpreting a succession of similar estimates as corroboration.

**XE-08 · Limits.** Keep short-run changes distinct from a long-run relation between persistent levels. A proposed equilibrium needs its own economic basis, evidence on persistence, model stability and separate review. With unresolved trend, breaks or serial dependence, limit the [claim](../05-Product-and-release-obligations/23-Quoting-a-statistical-relationship.md) to the supported comparison. No automatic adjustment, lag or causal interpretation follows.
