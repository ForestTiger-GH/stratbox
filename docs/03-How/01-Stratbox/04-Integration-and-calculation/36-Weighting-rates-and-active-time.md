# Weighting rates and active time

**Choose what each rate represents before computing the mean.** The rate in effect for the most days may have applied to very little new business.

**Target Stratbox procedure.** For computing a mean across groups or time, a flow per active period or a rate for a larger population.

## Contents

1. Bind weights to rates.
2. Check missing and zero exposures.
3. Count eligible time.
4. Combine estimates and audit the result.

## 1. Which weight belongs to each rate?

**A1 · Under [YF-01](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#1-what-does-the-average-represent) name quantity, population, rate convention and period or reference date.** Distinguish balances at close, amounts advanced, time at risk, contracts and equal groups. A rate observed at the final close gives no duration on its own.

For [YF-02](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#1-what-does-the-average-represent) retain each original nonnegative exposure and its fraction of the positive total. Multiply each compatible rate by its own exposure, sum the products and divide by the total exposure. Multiply every exposure by the same positive factor to check invariance. Use equal weights only for an explicit equal-group question.

## 2. Which gaps matter?

**A2 · For [YF-03](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#2-which-groups-count) establish the expected disjoint exposures and [match them to rates](../03-Interpretation-and-alignment/04-Matching-statistical-operands.md).** Compare their sum to the eligible population and locate omissions and overlaps. A positive exposure without a rate defeats the unqualified full result. Leave unknown exposure unresolved. Signed weights require another method.

Under [YF-04](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#2-which-groups-count) a verified zero exposure contributes nothing to this mean. If its rate is missing, test separately whether [reweighting](37-Separating-rate-and-composition-effects.md) needs it. A known zero rate at positive exposure adds zero to the numerator and its full weight to the denominator. At zero total exposure the mean is undefined.

## 3. What time was active?

**A3 · Under [YF-05](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#3-how-much-time-was-active) mark the calendar, effective boundaries and time unit.** Count each eligible day once. Identify closures and missing sessions. At 10% for ten days and 13% for twenty, divide 100 + 260 percent-days by 30 to obtain 12%. The equal-rate average is 11.5%. A volume-weighted rate needs business volumes. Accrued interest requires additional terms.

For [YF-06](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#3-how-much-time-was-active) divide a complete flow by its matching positive exposure time. Both 200 over 20 active days and 210 over 21 give 10 per active day. Distinguish a closure from an unreported day and from a day open with zero flow. Identify the treatment of partial days. Normalisation by open time alone establishes no model-based seasonal adjustment.

## 4. Can two books be combined?

**A4 · Under [YF-07](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#4-can-the-rate-be-aggregated-again) recover the compatible groups, effective total weights and [sufficient numerical evidence](../08-Recipient-verification/13-Verifying-precision-and-rounding.md).** Means of 4% and 10% with exposures 90 and 10 give 4.6%. Reverse the exposures to get 9.4%. Without the total weights keep the combined rate open unless other evidence determines it.

Apply [YF-08](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#4-can-the-rate-be-aggregated-again) by checking independent totals and the range among positive-weight rates. An outside result requires investigation. Both 4.6% and 9.4% pass the range check, so require evidence of the weights as well. Identify changed membership, unknown exposures and limits on an explanation about pricing.

**FIXED.** Rate and exposure must address the same economic population. Keep evidence for both on any second aggregation.

**BOUNDED_OPEN.** Use stated time, balance, volume or equal weights for their respective questions. Exchange the weights and then remove them.
