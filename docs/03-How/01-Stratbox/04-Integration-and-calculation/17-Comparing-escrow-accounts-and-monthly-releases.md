# Comparing escrow accounts and monthly releases

**Keep balances, counts of accounts and actual transfers separate.** A complete quarterly count of released accounts can coexist with an incomplete quarterly amount.

**Target Stratbox procedure.** For the [dated project finance survey](../03-Interpretation-and-alignment/09-Reading-housing-project-finance-surveys.md). Use the actual field definitions and retain the evidence for each observation.

## Contents

1. Place an observation at a close.
2. Harmonise two specified quantities.
3. Compare the same account population.
4. Calculate releases over complete months.
5. Check precision and changed inputs.

## 1. Which observation can represent the close?

**A1 · Keep the published day.** For [ER-01](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#1-survey-and-regional-dates) use an eligible first-day snapshot at the preceding regional month end only under that convention. A 1 December 2020 balance can represent the 30 November close. The exceptional surveys on 3 February and 2 March 2020 supply neither closing observations nor full monthly flows.

For quarter-end or year-end contract amounts, debt or funds use the qualifying stock at that close. Never add successive stocks or fill a missing close with a previous month. For regional loan rates use districts only. Preserve an eligible national weighted rate in the survey. A simple mean of districts cannot recover it. Mark the change of method between simple and weighted rates.

## 2. Which common quantity is established?

**A2 · Preserve all native fields.** Under [ER-02](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#1-survey-and-regional-dates) check the specific definition, period, native unit, dated identity and perimeter before either conversion.

| Input | Earliest survey day | Result |
| --- | --- | --- |
| Position 1 | 1 November 2020 | Individual active housing development credit contracts at that date |
| Position 6 | 1 December 2020 | Housing project escrow balance at that date in billions of rubles |

Require nonnegative integers for counts. Keep 12.25 as evidence of a source reading only. Divide 12,345.6 million once by 1,000 to obtain 12.3456 billion. Retain both units and values. Other fields require their own grounds for any common definition.

For territorial addition prove complete disjoint coverage at the same snapshot. In Arkhangelsk and Tyumen distinguish inclusive and remainder rows. Two presentations of one planned position can contribute at most once. Establish their actual [perimeters](../03-Interpretation-and-alignment/03-Resolving-territories-and-reporting-rows.md). Retain a supported local reading while an unresolved mapping prevents [Universe admission](07-Admitting-a-Universe-edition.md).

## 3. Is the change a rise or a fall?

**A3 · Compare the paired counts.** Under [ER-03](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#2-open-and-funded-accounts) check February through July 2026 where both fields apply. At one date and perimeter, a funded count exceeding the all-open count disputes their joint reading. On 1 August the funded series continues. Carry these definitions into exports and charts.

Suppose July has 110 open accounts and 80 with a balance. August reports 88 with a balance. The funded change is 88 − 80 = 8. Dividing by 80 gives a rise of 10 percent. Dividing 88 by 110 and subtracting one would suggest a decline of 20 percent while changing populations. August's all-open change remains unknown. Even a constant observed funding proportion cannot prove its value before the overlap. Identify any linked estimate and assumptions separately.

## 4. Which months can be added?

**A4 · Build a separate list for each release field.** Under [ER-04](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#3-monthly-and-longer-releases) require the complete preceding month explicitly supported on the selected occurrence, with exact boundaries, territory, consistent unit and a valid observation. An unknown accumulation start, future announcement, off-calendar label or change in escrow stock cannot establish a monthly transfer.

For [ER-05](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#3-monthly-and-longer-releases) take each of three calendar months once for a quarter and each of twelve once for a year. Check gaps and overlap separately for count and amount. Add the reported counts in accounts and the amounts in millions of rubles.

| Month in 2026 | Survey | Released accounts | Transferred millions |
| --- | --- | --- | --- |
| July | 1 August | 2 | 8 |
| August | 1 September | 0 | 0 |
| September | 1 October | 3 | 12 |
| Third quarter | All three | 5 | 20 |

Remove the monthly qualification of the middle amount. Five accounts remain supported, but a zero count cannot establish the transfer date. Reverse the gap and only the amount of 20 survives. Remove the issue and both sums fail. A [cumulative increment](02-Selected-quarter-calculation.md) cannot replace the monthly evidence.

Through the November 2026 close the reference survey calendar can supply at most July through November, one complete quarter and no complete year. The 1 December issue covers November. It cannot complete the fourth quarter.

## 5. What can another analyst reproduce?

**A5 · Calculate before display.** For [ER-06](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#4-precision-and-correction) preserve finite reported decimals, source precision, rounding qualifications, whole counts and rates in percent. Keep exact ratios. For relative change use 100 times the difference divided by the positive initial value. At a zero start keep absolute change only. Display relative change to two places, nearest with ties to even. Moving from 32 to 33 gives exactly 3.125 percent, shown as 3.12 percent.

For [ER-07](../../../02-What/01-Stratbox/01-Statistical-objects/08-Escrow-balances-and-monthly-releases.md#4-precision-and-correction) trace changed releases, counts, headings, mappings and choices to every affected period and [dependent statement](../07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md). A replacement can preserve a quarter sum but change its months or availability at the cutoff. Keep an earlier [history workbook](../06-Edition-and-delivery/13-Checking-a-project-finance-history.md) bound to its own evidence and rights.

**FIXED.** The comparison follows the actual population. Each period sum requires its own series of complete months.

**BOUNDED_OPEN.** Use a qualified close or native observation according to the question. Vary only the count population and then only the monthly qualification on a reported zero.
