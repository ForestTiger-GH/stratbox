# A quarterly flow from two cumulative reports

**The second quarter contributed 160 million.** This answer assumes that a publisher reported 100 million through March and 260 million through June for the same additive flow starting on 1 January. You can check the calculation on paper. The final section follows a proposed correction workflow. A Python user can also follow the release guide below.

## Contents

1. Check what the two figures count.
2. Decide which number belongs in the report.
3. Reopen the calculation after a correction.

## 1. Check what the two figures count

Take the dates, captions and units from the two reports. Both must include the last full day of the period. Confirm that June includes the same first quarter as March, including any revisions. Check the territory, population, currency and accounting rule. A balance on 30 June answers a different question. Subtracting two balances gives their net change and cannot establish the amount of new lending.

| Question about the example | Answer in millions | Evidence |
| --- | ---: | --- |
| How much accumulated through March? | 100 | First reported total |
| How much accumulated through June? | 260 | Second reported total |
| How much accrued during April through June? | 160 | 260 − 100 on the common basis |

A June report covering only the first 29 days leaves the full quarter open. A missing March amount also leaves it open. Supply the missing evidence or report the gap. A guessed zero would attribute the entire first half to the second quarter.

## 2. Decide which number belongs in the report

**Stratbox 26.1229.1437.** Use the [worked Python and SDK example](../../../03-How/01-Stratbox/04-Integration-and-calculation/01-Current-quarterly-workflows.md) with its two observations. Check the returned period and compare the amount with the subtraction above. Both calls share a converter. Agreement between them cannot detect a common calculation error. A fiscal headline on a quarterly sheet can legitimately show 260 when its caption calls for the cumulative total.

**Proposed procedure.** Start with the [conditions for selecting the observations](../../../02-What/01-Stratbox/01-Statistical-objects/01-Quarterly-increment.md#1-one-series-one-year-one-quarter). Use the [direct calculation](../../../03-How/01-Stratbox/04-Integration-and-calculation/02-Selected-quarter-calculation.md) with the chosen issues and reporting precision. If each total is rounded to the nearest million, either can be off by up to half a million. The reported difference is 160. The conservative range from rounding alone is 159 to 161 million. If either precision is unknown, the same nominal difference has no established rounding bound.

## 3. Reopen the calculation after a correction

Suppose a later issue reports 270 through June with the same March basis. A fresh calculation gives 170. Keep the two issue pairs and the date each was available. For an earlier briefing, first determine which pair the analyst could use then. [Trace the change](../../../03-How/01-Stratbox/04-Integration-and-calculation/06-Explaining-a-revised-quarter.md) before updating the [book or quotation](../02-Data-and-publications/01-From-a-published-table-to-an-economic-book.md). The two totals cannot tell you how the 160 was distributed among the three months.
