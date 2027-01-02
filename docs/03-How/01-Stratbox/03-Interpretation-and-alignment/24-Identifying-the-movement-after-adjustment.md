# Identifying the movement after adjustment

**Decide which effects the reader wants to keep.** Sales of 100 then 103 rose by 3%. The same movement can be weaker than an ordinary October and can differ again from the change in a fitted trend.

**Target Stratbox procedure.** For choosing a reported or estimated movement before analysis and for interpreting a returned figure.

## Contents

1. Recover the reported treatment.
2. Select the quantity and effects.
3. Compare adjacent levels or a reference transition.
4. Hold the information boundary.

## 1. Which observation is available?

**A1 · Under [ZA-01](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#1-what-do-the-amounts-measure) recover the period, economic definition, unit, published amount, adjustment status, source and issue.** Allow an explicit request for the unadjusted observation. If only an adjusted series is supplied, say which input is absent. Leave unspecified treatment unknown.

For [ZA-02](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#1-what-do-the-amounts-measure) separate the publisher's adjustment from an estimate for the analyst. Compare named issues under compatible measurements, periods and treatment. If the calendar treatment is unknown, restrict any numerical comparison accordingly. The difference cannot then be assigned solely to the seasonal method. Check effects already removed before requesting another adjustment.

## 2. What should the answer retain?

**A2 · For [ZA-03](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#2-which-effects-remain) identify each [calendar effect](26-Testing-calendar-exposure.md) to remove.** A calendar-only reading retains ordinary seasonality. For a seasonally adjusted reading name the seasonal removal and decide separately which calendar and [exceptional effects](27-Handling-breaks-and-exceptional-events.md) remain. Resolve an ambiguous request for “adjusted” before choosing between materially different outputs.

For [ZA-04](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#2-which-effects-remain) identify level, trend-cycle, irregular movement, seasonal factor and intervention estimates by scale and [decomposition convention](../04-Integration-and-calculation/44-Comparing-X-11-and-SEATS-estimates.md). A factor of 1.06 cannot be quoted as 106 units. A smooth trend can conceal an actual strike loss.

## 3. Which two numbers belong in the comparison?

**A3 · Under [ZA-05](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#3-what-enters-a-growth-rate) take [calendar neighbours](23-Matching-the-bounds-of-a-comparison.md) from one coherent adjustment edition.** Apply [the ordinary growth conditions](../04-Integration-and-calculation/29-Calculating-movement-and-growth.md). Pair the estimate with comparable reported growth where available. A first fit of 100 then 101 gives +1%. A later fit of 104 then 103 gives about −0.96%. Mixing the first September with the later October fabricates +3% as an adjusted change.

Under [ZA-06](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#3-what-enters-a-growth-rate) for a different question let r denote actual October activity per 100 in September. Compare it to a positive reference b with 100 × (r / b − 1) percent. Suppose the four earlier transitions were 98, 98, 106 and 106, with common exposure and zero underlying growth assumed. Exclude the target transition from the reference.

| Premise fixed before seeing r | Expected b | Relative excess for r = 103 |
| --- | ---: | ---: |
| Stable process across four years | 102 | +100/102 percent |
| Documented break before the final two years | 106 | −300/106 percent |

For the second reference the difference between the observed and expected growth rates is −3 percentage points. Neither reading supplies a series of adjusted levels. Show sensitivity if the break is unsettled. These short transition examples alone cannot qualify a [seasonal fit](25-Qualifying-history-for-seasonal-adjustment.md).

## 4. What was known then?

**A4 · Under [ZA-07](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#4-which-dates-describe-actual-activity) mark observed inputs, estimated gaps, adjusted history, backcasts and forward extensions separately.** An observation arriving later does not turn a prior extension into actual history. Keep auxiliary estimates outside observed coverage and authored forecasts.

For [ZA-08](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#4-which-dates-describe-actual-activity) choose the historical issue, a reconstruction possible at a [named cutoff](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) or a later reassessment. Keep the actual evidence time and review decision. Inspect the full support for the October point even on a chart cropped to October. It may depend on November.

**FIXED.** The figure identifies its maker, effects, scale, support and information date.

**BOUNDED_OPEN.** Use a reported treatment, qualified local estimate or named reference comparison. Hold r fixed while varying the reference.
