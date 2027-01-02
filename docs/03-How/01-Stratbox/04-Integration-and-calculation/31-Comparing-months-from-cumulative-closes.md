# Comparing months from cumulative closes

**A change to the middle close enters two monthly flows with opposite signs.** Recalculate both before deciding even the direction of growth.

**Target Stratbox procedure.** For comparison of two consecutive monthly amounts recovered from cumulative flows. The trial uses exact millions of one currency and a January reset.

## Contents

1. Obtain the right boundaries.
2. Recover the flows and growth.
3. Reassess both months after a correction.
4. Check whether a decline changes rank.

## 1. Does one cycle contain both months?

**A1 · For [ZF-01](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#1-which-observations-are-required) locate three actual closes.** Let a precede the first month, b end it and c end the second. Require compatible cumulative observations, full months, consistent definitions, coherent embedded prefixes and [the same reset](30-Measuring-activity-since-reset.md). Keep separately any further history required by the named method.

Under [ZF-02](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#1-which-observations-are-required) use the verified reset for a when comparing February with January. For January against December split at reset. With November 900, December 960 and January 66, the older cycle gives 960 − 900 = 60. The new one gives 66 − 0 = 66. Growth is +10%. Subtracting 960 from 66 would cross the reset.

## 2. Which growth did the user request?

**A2 · Recover the two monthly amounts under [ZF-03](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#2-which-two-changes-can-be-reported).** Within one cycle calculate d = b − a and m = c − b. Check each amount against the economic domain. A signed budget balance can be negative. Gross disbursements may exclude that case. Preserve the [budget breakdown rules](23-Calculating-budget-increments-and-ratios.md) where applicable.

Apply [ZF-04](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#2-which-two-changes-can-be-reported) by reporting m − d and, for [eligible growth](29-Calculating-movement-and-growth.md) with d positive, 100 × (a + c − 2b) / (b − a) percent. Keep a valid difference when the percentage is undefined. With September 100, October 140 and November 178 the amounts are 40 and 38. Monthly activity falls by 2 or 5%. The increase of 38 on the cumulative base of 140 gives about +27.14% for another question.

## 3. Which answers depend on October?

**A3 · For [ZF-05](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#3-what-can-one-correction-do) replace October by 138.** Verify that the November evidence supports the corrected October prefix. The unchanged printed November total alone cannot establish that. If confirmed, recover 38 and 40, a rise of 2 or 100/19 percent. A two-unit fall in b increased the difference of the two flows by four. Reconsider [every dependent comparison](../07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md).

For [ZF-06](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#3-what-can-one-correction-do) vary a alone. The newer flow stays fixed while its growth base changes. Then add one to all three closes. Both flows survive unchanged. Retain the changed evidence and check earlier cumulative quotations and any full-history condition separately.

## 4. Does the ranking follow?

**A4 · Define feasible changes under [ZF-07](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#4-is-the-direction-established).** Vary each of 100, 140 and 178 independently by −1, 0 or +1. For each triple compare m with d using the same middle value twice. Allowing only a common shift instead leaves three cases, all at −5%.

For [ZF-08](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#4-is-the-direction-established) compare against a fixed eligible peer at −5%. Before [rounding](../08-Recipient-verification/13-Verifying-precision-and-rounding.md), compare 20m with 19d. Classify each triple once.

| First line | Below peer | Equal | Above peer |
| --- | ---: | ---: | ---: |
| Fall | 12 | 3 | 5 |
| Flat | 0 | 0 | 4 |
| Rise | 0 | 0 | 3 |

Five of twenty falling cases still beat the peer. These counts carry no probabilities. An assertion about all peers requires the full relevant membership and controls.

**FIXED.** Share one middle observation only within a coherent cycle. Test direction and rank separately.

**BOUNDED_OPEN.** Request the flows, difference, percentage or peer comparison within its support. Test a revised prefix and a common shift.
