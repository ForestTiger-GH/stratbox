# Separating rate and composition effects

**Calculate the two intermediate means before explaining the total movement.** The same combined rate can support opposite conclusions about the contribution of group rates.

**Target Stratbox procedure.** For an analyst attributing a change in a portfolio mean. Keep the question about old exposures distinct from an average over orders.

## Contents

1. Confirm the endpoints.
2. Hold one factor fixed at a time.
3. Reconcile interaction and order.
4. Isolate entry and handle an unknown earlier rate.

## 1. Which groups produced the mean?

**A1 · Under [YG-01](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#1-can-i-recover-the-group-movements) verify [each weighted rate](36-Weighting-rates-and-active-time.md) from its own balances and convention.** In billions the earlier balances for A and B are 90 and 10. The later ones are 12 and 108. Divide by the respective totals of 100 and 120. At earlier rates of 4% and 10% the mean is 4.6%. At later rates of 3% and 9% it is 8.4%. Both rates fell while the mean rose.

Apply [YG-02](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#1-can-i-recover-the-group-movements) by keeping the same later balances. Rates of 12% and 8% give the same 8.4%. A rose in that case. Obtain the actual group readings or other identifying evidence before attributing the result.

## 2. What would one substitution give?

**A2 · For [YG-03](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#2-which-factor-changed-first-in-the-calculation) apply the new rates to original exposure fractions, after confirming the combination is meaningful.** With 3% and 9% obtain 3.6%. Subtract 4.6% for a rate effect of −1 percentage point. Moving from 3.6% to 8.4% assigns +4.8 points to weights.

For [YG-04](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#2-which-factor-changed-first-in-the-calculation) apply the original rates to the new weights. The intermediate mean is 9.4%. Weights contribute +4.8 points and rates −1. Both orders happen to agree because the rate changes are equal. Keep the actual substitutions with the explanation.

## 3. Does order matter?

**A3 · Under [YG-05](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#3-how-should-the-interaction-be-treated) change the final rate of B to 8% while A ends at 3%.** The new mean is 7.5%. Calculate the two orders independently, displaying the effects by the same factor names.

| First substitution | Intermediate mean | Rate effect in points | Weight effect in points |
| --- | ---: | ---: | ---: |
| Rates | 3.5% | −1.1 | +4.0 |
| Weights | 9.4% | −1.9 | +4.8 |

Under [YG-06](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#3-how-should-the-interaction-be-treated) average by factor only if both paths qualify and the question gives them equal weight. Obtain −1.5 and +4.4, summing to +2.9. The interaction of −0.8 is already allocated. For the original 8.4% case the symmetric rate effect is −1. For the alternative 12% and 8% use 11.6% and 9.4% as intermediates. The symmetric rate effect becomes +3. Even its sign could disclose the chosen pair. Check [combined disclosure](../../03-Engine/02-Web-access-and-sessions/03-Releasing-results-and-failure-evidence.md) before sharing.

## 4. What if one group is new?

**A4 · Under [YG-07](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#4-what-if-the-groups-changed) move from the earlier total to the continuing population at earlier rates.** Attribute that step to exits. Normalise continuing groups by their own positive total on each date, compare them, then include entrants at actual final rates. Without overlap hold the continuing comparison. An entrant at 6% with one fifth of final exposure changes the original continuing mean of 8.4% to 7.92%. Entry contributes −0.48 points.

For [YG-08](../../../02-What/01-Stratbox/01-Statistical-objects/31-Changes-in-a-weighted-mean.md#4-what-if-the-groups-changed) a zero earlier exposure supplies no earlier entrant rate. If z percent is explicitly assumed, old rates at final weights give 0.8 × 9.4 + 0.2z. New rates at original weights give 3.6. Averaging the rate effects gives −0.3 − 0.1z points. For z from 4 to 10 the rate effect runs from −0.7 to −1.3. Pair each value with 3.32 less that effect for weights. Withhold a unique allocation without justified evidence.

**FIXED.** Verify every combination used and count interaction once.

**BOUNDED_OPEN.** Use a specified order, supported average or separate entry and exit account. Hold the aggregate fixed and challenge the sign of a component.
