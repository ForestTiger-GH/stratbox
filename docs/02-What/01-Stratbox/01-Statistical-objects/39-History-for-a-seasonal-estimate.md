# History for a seasonal estimate

A file begins in January and contains 81 consecutive values. It could be complete to September, missing the intended October or missing a March in the middle. **Length and a start date cannot distinguish these cases.**

**Target definition ZB-1.** Proposed admission to the initial monthly and quarterly adjustment profiles. A candidate may pass this screen and still lack grounds for removing a seasonal effect.

## Contents

1. Which observations belong?
2. What happens when dates are absent?
3. How much history counts?
4. Which decisions survive a short series?

## 1. Which observations belong?

**ZB-01 · Population.** Require one identified economic series per fit, including scope, frequency, basis, unit, valuation, coverage and existing adjustments. Determine the [expected members](../03-Operation-contracts/18-One-result-or-a-table.md) before looking at successful fits. A portfolio with two currencies can need three different fits, for the two components and their independently measured total.

**ZB-02 · Profile.** Admit regular monthly and quarterly period flows to the first flow profiles. Recover them from cumulative totals only with the [required boundaries](24-Monthly-change-from-cumulative-totals.md), including valid resets. Require separate qualification for stocks, rates, shares and indices. Return an explicit scope limit for annual, weekly, daily or irregular series here. Retain the original observations for other admissible work.

## 2. What happens when dates are absent?

**ZB-03 · Independent grid.** Establish the expected inclusive first and last period and every position between them from the request and its required history. Preserve original labels and verify an unambiguous ascending sequence with one value per intended close. A month label and the date of its last day can collide. An unordered source may be put in order only with its original associations intact.

**ZB-04 · Gap.** The initial complete-history profiles report and stop at any unresolved position, including an absent final month. An explicit alternative may estimate gaps with a separate admission rule. Keep the mask, reason, estimates, uncertainty and actual contributing positions. Of 82 planned months, deleting position 51 and assigning dates consecutively mislabels 31 later values. Deleting position 82 mislabels none but still fails the request.

## 3. How much history counts?

**ZB-05 · Effective span.** Use the longest admissible uninterrupted history ending at the required close within the selected estimation span, after [breaks and exclusions](41-Scale-breaks-and-exceptional-events.md). Identify any earlier history lost and why. A user asking for an estimate across a break must learn which dates remain unsupported. Any narrower fit has its own scope and qualification.

**ZB-06 · Complete cycles.** Count complete consecutive twelve-month or four-quarter cycles within that span, allowing a start in any season. Use these proposed minimum bands before stronger method or domain restrictions. No padding with projected values, duplication of months or counting of rolling quarters as distinct calendar quarters.

| Admissible history | Monthly positions | Quarterly positions | Route |
| --- | ---: | ---: | --- |
| Under three cycles | 0–35 | 0–11 | Decline these profiles |
| At least three and under seven | 36–83 | 12–27 | Short-history review |
| At least seven | 84 or more | 28 or more | Ordinary review |

## 4. Which decisions survive a short series?

**ZB-07 · Limited evidence.** For short history require explicit judgement about seasonal repetition, shocks, model complexity, estimation loss and endpoint sensitivity before use. At 82 months at most seven occurrences of a given month are present. If a break leaves only the last 34 of 96 months comparable, even the short route is unavailable. A stricter minimum for a particular model still governs.

**ZB-08 · Screening result.** Return the eligible span, exclusions, governing minimum, actual count, reason and remaining [statistical review](../05-Product-and-release-obligations/20-Statistical-review-of-an-adjustment.md) for each member. A series with seven cycles can still show negligible seasonality. Distinguish that finding from an ineligible series and from an unavailable estimator. Keep the [unadjusted comparison](38-Observed-and-adjusted-movements.md) accessible on its own terms.
