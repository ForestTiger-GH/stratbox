# Building quarterly and annual loan disbursements

**For this measure qualify each calendar month and add the monthly amounts.** A difference between two cumulative amounts can establish a quarterly increment while leaving two of the required months unknown.

**Target Stratbox procedure.** Use for gross disbursements under LD-1, directly or through an application. Keep a separately reported period and the [direct quarterly increment](02-Selected-quarter-calculation.md) identifiable on their own terms.

## Contents

1. Set the calendar and measure.
2. Select or reconstruct each month.
3. Judge an incomplete sequence.
4. Calculate the exact sum and precision bounds.
5. Explain what changed after a revision.

## 1. Which months belong?

**A1 · Define the requested flow.** Under [LD-01](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#1-amount-and-calendar) choose the year, optional quarter, population, loan class, territory, activity, denomination, measurement currency, definition and evidence selection. Require an additive nonnegative gross amount. A debt balance or its change, a net flow, [loan or borrower counts](../03-Interpretation-and-alignment/07-Identifying-the-lending-measure.md) and a December amount in isolation cannot supply the annual flow.

For [LD-02](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#1-amount-and-calendar) require each full Gregorian month once. The quarters are January–March, April–June, July–September and October–December. Require all twelve for the year. November through January is a separate interval. Include leap days.

For C08 dated 1 March 2024 assign 1–29 February. For C08 dated 1 January 2025 assign December 2024. C07 on that January date is a January stock. Preserve issue date, actual coverage, comparison label and [availability](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) separately. A year calculation made later can depend on an issue unavailable at year-end.

## 2. What supports each amount?

**A2 · Choose one eligible contribution per month.** Under [LD-03](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#2-monthly-evidence) check full monthly coverage, population, exclusions, classification, accounting basis, rights treatment and exact units. Issues may differ. Prove a common perimeter across reorganizations and classification changes. Resolve competing candidates by an accepted choice. If an observation claims absence or withholding and also supplies a number, reject the contradiction without disclosing the number.

For [LD-04](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#2-monthly-evidence) permit a calculated month only under that order. Verify cumulative gross disbursements beginning at an established 1 January zero reset.

1. For January use its full close less the reset. December 110 followed by January 6 gives 6 for January.
2. For every other month subtract the preceding full close in the same year from the current full close. Verify inclusion of that exact earlier subtotal on the later basis, including any restatement.
3. Retain both source occurrences and the justification. Hold the affected route for an unknown start, missing interior boundary, incomparable basis or negative result. Review any contradiction that also affects nominally independent inputs.

Identify the chosen method for each month when alternatives are allowed. A reported-only request keeps that restriction.

## 3. What can still be answered?

**A3 · Check every expected month.** For [LD-05](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#3-completeness-and-precision) take fourth-quarter amounts in millions of rubles. Assume comparable bases except where challenged. For cumulative entries read September through December in order.

| Evidence | Monthly construction |
| --- | --- |
| Direct months 12, 0, 8 | 20 |
| Direct months 12, absent, 8 | Hold the sum |
| Cumulative 90, 102, absent, 110 | October 12. November and December unresolved |
| Cumulative 90, 102, 102, 110 | 12 + 0 + 8 = 20 if calculated months are allowed |
| Cumulative 90, 103, 102, 110 | November would be −1. Reject the monthly chain |

The two outer closes in the third row can independently support an increment of 20. The last row requires review of any shared premise before relying on even that use. Distinguish unavailable, withheld, unproved, inapplicable, unreadable and contradictory monthly evidence. State what could resolve each gap. Limit partial answers, diagnostics and comparisons with a published period to avoid revealing protected amounts by subtraction.

## 4. How precise is the result?

**A4 · Work in the measurement currency.** For [LD-06](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#3-completeness-and-precision) accept finite decimal amounts with up to 36 integral and 12 fractional digits per reported amount at unit, thousand, million or billion scale. Preserve scale and convert exactly to base units. No exchange of currencies is part of this step. Carry differences and sums without intermediate rounding or narrowing to the input width. State unsupported representations. Retain the exact reported-basis result alongside any rounded display with its unit, step and rule.

For [LD-07](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#3-completeness-and-precision) assign each reported observation its signed coefficient across all contributing months. Combine coefficients only for the very same observation. For each surviving term take the absolute net coefficient times its reporting half-width. Add these contributions and give the nominal sum plus and minus that bound, inclusively.

| Evidence | Half-width in the common unit |
| --- | --- |
| Exact | Zero |
| Nearest rounding at a known positive step and value on its grid | Half the step |
| Unknown precision with nonzero net coefficient | Overall bound unknown |

Check the claimed grid before using it. Three separately reported months rounded to the nearest million give a conservative half-width of 1.5 million. Three adjacent differences reusing the same two interior closes cancel their coefficients. With both outer closes rounded to the nearest million the half-width is one million. Equal printed values from different observations cannot establish cancellation. These are reporting bounds only. Every month still requires qualification.

## 5. What changed after a correction?

**A5 · Reopen dependencies as well as the sum.** Under [LD-08](../../../02-What/01-Stratbox/01-Statistical-objects/03-Loan-disbursements-across-periods.md#4-a-changed-month) restate the complete example's October close to 101 on a confirmed common basis. The sequence becomes 11, 1, 8. The sum is still 20. Review both affected months and [dependent uses](../07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md). Return the LD-1 basis, selected months and occurrences, reported or derived amounts, controls, unit, qualification, reproducible calculation and limits. Retain the earlier answer on its own selection. Repeating an interrupted calculation grants no authority to replace a released figure.

**FIXED.** The quarter or year requires every month. Exact common evidence may cancel in the reporting bound only after the monthly checks.

**BOUNDED_OPEN.** Use reported months or permitted adjacent differences. Remove an interior close, revise another and replace one shared observation by a separate equal reading.
