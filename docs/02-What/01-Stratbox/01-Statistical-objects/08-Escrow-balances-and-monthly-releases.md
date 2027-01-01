# Escrow balances and monthly releases

Three surveys can support a quarterly count of released accounts while leaving the quarterly amount unknown. The number of accounts with money in them, the balance at a close and the money transferred during a month answer three other questions.

**Target definition ER-1.** This proposed Stratbox reading covers the dated housing project finance survey under [HP-01 through HP-08](../02-Publisher-coverage/10-Housing-project-finance-surveys.md). It defines common quantities, regional eligibility and direct comparisons from those fields. It does not estimate hidden observations.

## Contents

1. Place an observation and qualify its unit.
2. Compare like account counts.
3. Establish the monthly and longer flows.
4. Retain precision and revisit a changed answer.

## 1. Survey and regional dates

**ER-01 · Closing observations.** Keep the survey date as published. An eligible first-day snapshot can serve the regional comparison for the preceding month end. For example, 1 December 2020 supplies a possible 30 November close. A date assigned for comparison leaves the original date available. The exceptional surveys on 3 February and 2 March 2020 furnish neither a close nor a complete month.

Keep the amount of active contracts, debt and funds in escrow distinct. For a quarterly or annual closing position use the qualifying observation at that close. Do not sum successive stocks or carry a missing close forward from another month. Regional loan rates cover districts only. Preserve the national weighted rate in the survey where applicable. A simple mean of districts cannot recover it. The move from the simple to the weighted rate requires a method break even if the two displayed values happen to agree.

**ER-02 · Two common quantities.** Preserve every native field. Offer the following harmonised readings only when the stated measure, unit, period, dated identity and reporting perimeter are supported.

| Survey input | Earliest survey date | Common result |
| --- | --- | --- |
| Active contract count, position 1 | 2020-11-01 | Individual active housing development credit contracts at the survey date |
| Open account funds, position 6 | 2020-12-01 | Housing project escrow balance at the survey date in billions of roubles |

Require a nonnegative integer for a count. A reported 12.25 can be evidence about the source while failing this rule. Divide the balance in millions by exactly 1,000. For 12,345.6 million the result is 12.3456 billion. Keep the original and the converted value identifiable. A second division of the common amount would corrupt the unit.

For either quantity, a territorial sum requires complete, disjoint parts at the same snapshot with compatible definitions. For Arkhangelsk and Tyumen distinguish the inclusive and remainder perimeters. Where they are alternative representations of one planned position count it at most once. Their amounts need their own perimeter proof. Use [TP-04 through TP-07](../04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md). A missing or ambiguous identity can leave a local source reading. A fully harmonised [Universe edition under UE-01 through UE-03](../04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md) still requires a resolved assignment for that use. The other survey fields gain no common definition merely by sharing a sheet layout.

## 2. Open and funded accounts

**ER-03 · Comparable change.** For the same date and perimeter, a valid count of accounts with a balance cannot exceed the number of open accounts. Report an inconsistency and hold the joint reading if it does. From February through July 2026 both counts are eligible. The 1 August 2026 issue continues the funded count. Keep the distinction after translation, charting and export.

Suppose July has 110 open accounts, of which 80 have a balance. August reports 88 with a balance. The funded change is +8 accounts, or +10 percent. A reported change of −20 percent would divide 88 by 110 and switch populations. The August change in all open accounts remains unknown. Even an identical funding share in every observed overlap month would leave the earlier unobserved shares unproved.

A comparison needs two qualified observations on one definition and perimeter. Subtract the starting count from the ending count. For relative change divide that difference by the positive starting count and multiply by 100. At a zero start retain the absolute change and withhold the percentage. A separate linked index or estimate must disclose its chosen link, assumption and status. It cannot replace either actual count.

## 3. Monthly and longer releases

**ER-04 · Independent intervals.** Use the [HP-05](../02-Publisher-coverage/10-Housing-project-finance-surveys.md#3-release-intervals-and-rates) field evidence to identify a complete, explicitly reported preceding calendar month for each measure. Require the exact start and end, qualified territory, selected occurrence, consistent units and a valid number. An unknown accumulation start, a future method announcement, an off-calendar label or a mismatched interval supplies no direct monthly value. An increase in escrow balances reflects the net effect of several movements and cannot identify transfers.

**ER-05 · Sum over a period.** For a calendar quarter require all three monthly observations. For a calendar year require all twelve. Add exact amounts in millions of roubles or individual counts separately, each eligible month once. No overlap, substitution of another release date for the interval, extrapolation or use of a missing amount as zero. A valid sum in one column survives a gap in the other wherever qualification is independent. A separate [difference between cumulative totals under QI-01 and QI-02](01-Quarterly-increment.md) cannot certify this monthly series.

| Month in 2026 | Required survey | Released accounts | Transferred, million roubles |
| --- | --- | ---: | ---: |
| July | 1 August | 2 | 8 |
| August | 1 September | 0 | 0 |
| September | 1 October | 3 | 12 |
| Third quarter | All three | 5 | 20 |

The middle zero in each column needs its own evidence. Remove the monthly qualification only from the middle amount and the count remains 5. The amount becomes incomplete. Nothing in that zero count proves the settlement date of a transfer. Remove only the middle count and the amount remains 20. Remove the issue and both sums fail.

At the November 2026 close the reference calendar admits at most five monthly releases per measure, one complete quarter and no complete year. The five months run from July through November. A complete answer for those five is still short of the fourth quarter and the year.

## 4. Precision and correction

**ER-06 · Numerical meaning.** Require finite exact reported decimals in their documented units. Retain source precision and rounding qualifications. Treat a whole count as an integer, and a converted rate as a percentage under [HP-06](../02-Publisher-coverage/10-Housing-project-finance-surveys.md). Calculate from the admitted values before display rounding. Keep an exact ratio when a division does not terminate. For this reference comparison display relative change to two decimal places, nearest with ties to even. For example, an increase from 32 to 33 gives 3.125 percent and displays as 3.12 percent. Preserve the exact comparison even when two displays agree.

**ER-07 · Reassessment.** For a changed release, count, heading, mapping or selection identify the periods and derived uses that depended on it. Recheck the affected dimensions, arithmetic, eligibility and published claims under [IS-07 and IS-08](../04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md). A replacement can leave both quarterly sums intact and change which months supplied them. An unchanged number does not demonstrate that the earlier issue was available at a later reader's chosen cutoff. A saved [history workbook under HW-07 and HW-08](../05-Product-and-release-obligations/02-Project-finance-history-workbooks.md) remains identified with its own inputs and rights.
