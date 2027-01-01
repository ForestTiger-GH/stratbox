# Loan disbursements across periods

For quarterly or annual loan disbursements, add the amounts issued in **every month of the period**. A December amount can answer the monthly question on its own. A December outstanding balance answers another question. Neither supplies the annual flow.

**Target definition LD-1.** The monthly construction is required for this Strategy Box measure. The proposed terms below define its evidence and result for direct and application use. The [quarterly increment under QI-03](01-Quarterly-increment.md#2-calendar-and-quantity) remains available for a different question about cumulative observations. It can succeed with fewer inputs.

## Contents

1. Decide which months belong to the result.
2. Establish each monthly amount.
3. Judge an incomplete path and the precision of a complete sum.
4. Read the result after a revision.

## 1. Amount and calendar

**LD-01 · Requested flow.** The analyst chooses the calendar year and optionally one of its four quarters, population, loan class, territory, activity, denomination, measurement currency, definition and evidence selection. The result is gross money disbursed over the whole selected interval. Debt outstanding, its change, net flows, counts of loans and numbers of borrowers are outside this measure. Identify the basis for treating each contribution as additive and nonnegative. Preserve the supported [population and table role under LF-03 through LF-07](../02-Publisher-coverage/06-Bank-of-Russia-lending-and-funding.md).

**LD-02 · Expected months.** The first quarter contains January through March, the second April through June, the third July through September and the fourth October through December. A calendar year requires January through December. Account for each full Gregorian month once, including 29 February in a leap year. A three-month window starting in November spans two years and is outside this quarter definition.

For the corporate industry issue C08 dated 1 March 2024, the observation covers 1 through 29 February. An issue dated 1 January 2025 belongs to December 2024. C07 at the same issue date reports a stock on 1 January. Preserve the issuer date, actual coverage, comparison label and evidence of availability separately under [IS-03 and IS-04](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). A January release can be necessary for a prior year and unavailable at its close.

## 2. Monthly evidence

**LD-03 · One selection per month.** A reported monthly amount needs evidence for the entire month. The applicable editions may differ across months. Require consistent population, exclusions, classification, accounting basis, rights treatment and unit after exact scaling. A supported correspondence must account for the whole requested perimeter. A merger, changed scope or classification break with an unresolved effect blocks the combined figure. Two compatible candidates still require a single justified choice. When a supplied observation claims a missing or withheld status, an accompanying number contradicts that status. Reject this combination without echoing the number. A separately published quarter or year can be shown as an independent comparison.

**LD-04 · Recovering a month.** Where the request permits calculated months, distinguish them from reported months. A monthly difference requires a cumulative series of gross disbursements with a confirmed 1 January reset. For January use its full close less that reset of zero. For every other month require its full close and the preceding month's full close in the same year. Both cover from 1 January. The earlier subtotal included in the later amount must be the one selected, including any restatement. Preserve both observations and the evidence of this relationship.

An unknown start, missing interior boundary, unsupported earlier basis or negative monthly result precludes this route. Never carry the previous December cumulative into a new January. A request restricted to reported months cannot silently acquire calculated months. If alternatives are permitted, identify which supplied each month and why. Preserve any conflict that could invalidate the selection.

## 3. Completeness and precision

**LD-05 · A complete sum or an explained gap.** Only a supported amount for every required month permits a period result. A reported zero counts. Distinguish an unavailable observation, withheld value, unproved basis, inapplicable scope, failed reading and a contradiction. Identify the affected period and what would be needed. Expose independently permitted monthly results only within their own scope. Neither an annual figure nor a diagnostic may reveal protected amounts through subtraction.

| Evidence in millions of rubles | What the reader can conclude |
| --- | --- |
| October, November, December monthly amounts 12, 0, 8 | Fourth quarter 20 |
| The same series, November absent | No fourth-quarter sum on that selection |
| Cumulative September 90, October 102, December 110, November unavailable | The eligible outer closes can support a direct increment of 20. November and December lack their separate monthly basis. |
| Cumulative September 90, October 102, November 102, December 110 | With a common basis and calculated months allowed, 12 + 0 + 8 gives 20. |
| Replace October by 103, keeping the other closes | The implied November amount is −1. A plausible outer difference cannot validate the monthly path. |

**LD-06 · Numerical meaning.** Support reported finite decimal amounts in the measurement currency at unit, thousand, million or billion scale, with up to 36 integral and 12 fractional digits per reported amount. Preserve each scale. Convert exactly to the chosen base currency unit without exchanging currencies. Calculate each difference and the full sum without intermediate rounding or narrowing to the input width. An unsupported representation needs an explicit limitation. Any rounded presentation must identify the display unit, step and rounding rule and leave the exact reported-basis result recoverable.

**LD-07 · Precision evidence.** For exact observations the reporting error contribution is zero. For a known positive nearest-rounding step in the same measure require a reported value on its grid. The contribution is at most half the step, expressed in the base unit. Retain the identity and signed contribution of each input. For the sum combine the coefficients of the very same observation before adding the absolute contributions weighted by those net coefficients. Give the nominal sum with the resulting inclusive bounds. Unknown precision on a surviving term leaves the bound unknown. Cancellation removes no monthly qualification requirement.

Three separately reported amounts rounded to the nearest million give a conservative half-width of 1.5 million. Three adjacent differences reusing the very same two internal closes cancel those terms. With two outside closes each rounded to the nearest million, the half-width is one million. Equal printed values from different observations cannot establish that cancellation. The bounds describe reporting precision alone.

## 4. A changed month

**LD-08 · Result and revision.** Identify LD-1, the selected months and source occurrences, actual and derived amounts, controls, method, unit, qualification, period sum if available and limits of reliance. An authorized reader can reproduce the arithmetic on that selection. Distinguish a changed answer from a changed dependency. In the complete cumulative case above, restating October to 101 changes the monthly sequence to 11, 1, 8. The sum remains 20. Reassess both affected months and every dependent comparison.

An answer made on an earlier selection remains a statement about that selection. Apply [IS-07 and IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md) before replacing any released figure. A direct calculation carries the [scope and custody limits of AR-03 through AR-07](../03-Operation-contracts/01-Analytical-requests-and-result-scope.md). A lost reply, interrupted calculation or permission to repeat it creates no authority to publish a revision.
