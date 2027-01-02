# Comparing X-11 and SEATS estimates

**Compare the two levels behind each movement.** One adjustment can end at a lower value than another and still be the only one showing growth.

**Target Stratbox procedure.** For comparing X-13ARIMA-SEATS treatments of eligible flows. The comparison establishes what each estimate means and what evidence a reviewer still needs.

## Contents

1. Hold the common basis fixed.
2. Recover the actual decomposition.
3. Reconstruct the historical levels.
4. Compare movements and qualify the choice.

## 1. What is being held fixed?

**A1 · Under [ZE-01](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#1-what-is-shared) match the [economic history](../03-Interpretation-and-alignment/25-Qualifying-history-for-seasonal-adjustment.md), information cutoff, output sought, valuation, units and [calendar](../03-Interpretation-and-alignment/26-Testing-calendar-exposure.md).** Record transformation, preprocessing, regression terms, ARIMA orders and estimation sample. Check effective settings on both sides. A difference in [intervention search](../03-Interpretation-and-alignment/27-Handling-breaks-and-exceptional-events.md) as well as decomposition requires a joint interpretation.

For [ZE-02](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#1-what-is-shared) use X-11 as an inspectable initial reference for eligible monthly flows and obtain a competing SEATS estimate where available. Identify any missing alternative and limits of comparison. Keep the actual method's name. Recurrent use requires a reviewed choice for its purpose.

## 2. Which treatment produced the numbers?

**A2 · For X-11 under [ZE-03](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#2-which-decomposition-produced-the-level) identify the effective moving-average filters and span.** Inspect the seasonal and trend choices, mode, treatment of extreme values and endpoint choices. Use the final estimates for the intended comparison. Keep preliminary iterations distinct. Obtain available M and Q diagnostics and check sensitivity to extensions.

For SEATS under [ZE-04](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#2-which-decomposition-produced-the-level) identify the estimated model actually decomposed. Check whether it admits the proposed component allocation, signal extraction assumptions, approximations, substitutions, component evidence and available uncertainty. Distinguish a failed preliminary fit from failure to decompose a fitted model. Qualify any replacement model separately before using its output.

## 3. What supports the endpoint?

**A3 · Under [ZE-05](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#3-which-values-support-the-endpoint) compare requested and actual history, forward and backward extensions, generating models, future assumptions and affected points.** If the requested twelve forward months become 36, identify the extra 24 and check authority, calendar support and cost. Keep all 36 separate from observed history and issued forecasts.

For [ZE-06](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#3-which-values-support-the-endpoint) recover the identities, units, preadjustment effects, retransformation rules and numerical tolerance appropriate to each fit. Try reconstructing both adjusted and observed levels.

| Simplified mode | Adjusted level | Observed level |
| --- | --- | --- |
| Multiplicative | 100 × 0.96 = 96 | 96 × 1.25 = 120 |
| Additive | 100 − 4 = 96 | 96 + 24 = 120 |

These identities assume no other effects. Values alone cannot identify the mode. In an actual comparison include each removed or restored term on its proper scale.

## 4. Can one estimate be preferred?

**A4 · For [ZE-07](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#4-which-difference-matters) compute [each movement within its own fit](../03-Interpretation-and-alignment/24-Identifying-the-movement-after-adjustment.md).** At 100 then 99 the change is −1%. At 95 then 96 it is +100/95 percent. The lower final level belongs to the rising path. Compare component behaviour, warnings, diagnostic availability and revisions on matched spans as well as the two amounts.

For [ZE-08](../../../02-What/01-Stratbox/01-Statistical-objects/42-X-11-and-SEATS-estimates.md#4-which-difference-matters) weigh the evidence for the declared purpose, including the cost of revising earlier decisions. Explain material disagreement, restrict the conclusion or retain labelled alternatives. Withhold a unique preference if decisive evidence is missing. Averaging the estimates requires review of a new method with its own assumptions and performance evidence.

**FIXED.** The actual decomposition, component identities and common information boundary govern comparison.

**BOUNDED_OPEN.** Use supported alternatives within the reviewed purpose. Examine a substitution, an enlarged extension and a sign reversal.
