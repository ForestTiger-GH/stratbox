# Qualifying history for seasonal adjustment

**Build the expected dates independently.** An estimator can return every submitted value and still omit the final month required by the question.

**Target Stratbox procedure.** For admitting individual series to proposed initial monthly and quarterly flow profiles. The history screen establishes eligibility for review only.

## Contents

1. Identify each series and admissible profile.
2. Match actual and expected dates.
3. Count complete cycles after exclusions.
4. State what remains possible.

## 1. Which observations belong together?

**A1 · Start from the [requested population](../01-Discovery-and-preparation/29-Defining-a-comparison-table.md) under [ZB-01](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#1-which-observations-belong).** Identify one series per fit by economic scope, frequency, basis, unit, valuation, coverage and existing adjustments. A two-currency portfolio and its independently measured headline can require three distinct fits. Keep members without successful estimates in the account.

For [ZB-02](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#1-which-observations-belong) admit regular monthly or quarterly period flows here. Recover [increments from cumulatives](../04-Integration-and-calculation/31-Comparing-months-from-cumulative-closes.md) only after qualification of boundaries and resets. Stocks, rates, shares and indices require distinct qualification. Report annual, weekly, daily or irregular series outside these profiles. Keep their original observations for other supported work.

## 2. Did every date arrive?

**A2 · Establish the inclusive first and last required periods and every position between them under [ZB-03](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#2-what-happens-when-dates-are-absent).** Include support beyond the visible selection. Map original labels to actual closes before checking uniqueness. A month label and the last day of the same month can collide. Sort only while retaining original associations. Require one value at each intended close in unambiguous ascending order.

Under [ZB-04](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#2-what-happens-when-dates-are-absent) compare dates in both directions. From 82 planned months remove position 51. Assigning consecutive dates to the survivors would move positions 52 through 82 back one month. Remove position 82 instead. No earlier label moves but the same 81-value length still fails. Report and stop the complete-history route on an unresolved place. A separate gap treatment needs its own admission, affected positions, reasons, estimates, uncertainty and contributing observations.

## 3. Which years still count?

**A3 · For [ZB-05](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#3-how-much-history-counts) review [breaks and exclusions](27-Handling-breaks-and-exceptional-events.md) within the selected estimation span.** Use the longest admissible uninterrupted history ending at the required close. Identify earlier losses and unsupported dates. Do not silently shorten a request across a break. Qualify any narrower fit separately.

For [ZB-06](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#3-how-much-history-counts) count full consecutive cycles from the eligible span, starting in any season. Use twelve monthly or four quarterly positions per cycle. Disallow padding, projections, duplicated months and rolling quarters masquerading as distinct quarters. Apply stronger requirements where the model or domain needs them.

| Complete cycles | Months | Quarters | Initial route |
| --- | ---: | ---: | --- |
| Fewer than three | 0–35 | 0–11 | Decline |
| Three to six | 36–83 | 12–27 | Short-history review |
| Seven or more | At least 84 | At least 28 | Ordinary review |

## 4. Is there enough evidence for the intended use?

**A4 · At [ZB-07](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#4-which-decisions-survive-a-short-series) examine repetition, shocks, model complexity, estimation loss and endpoint sensitivity explicitly on short histories.** Both 82 months and 27 quarters require short-history review. At 82 months there are at most seven occurrences of any month. A break leaving only 34 comparable months of 96 rules out even that route.

For [ZB-08](../../../02-What/01-Stratbox/01-Statistical-objects/39-History-for-a-seasonal-estimate.md#4-which-decisions-survive-a-short-series) report eligible span, exclusions, governing minimum, actual count, reason and remaining statistical review for every member. Distinguish an ineligible series, unavailable estimator and qualified series with little evidence of seasonality. Preserve any supported [unadjusted movement](24-Identifying-the-movement-after-adjustment.md).

**FIXED.** Verify expected positions, economic continuity and the required end before counting complete cycles.

**BOUNDED_OPEN.** Assess stronger or exceptional profiles on their own terms. Test a lost last month, a duplicate close and a shorter comparable regime.
