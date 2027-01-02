# Calculating budget increments and ratios

**Choose the interval before subtracting.** A reported June amount of 260 can support a first-half figure of 260, a second quarter of 160 and a June figure of 60. Each result depends on different evidence.

**Target Stratbox procedure.** For signed [budget execution flows](../03-Interpretation-and-alignment/14-Matching-budget-execution-lines.md). It covers a selected period, a consecutive breakdown, a like-window change and a ratio of reported flows. Use the actual release and calendar in each operation.

## Contents

1. Fix the calculation and operands.
2. Select one period or reconstruct the series.
3. Reassess the earlier subtotal.
4. Calculate the annual change or ratio.
5. Check numerical uncertainty and reuse.

## 1. Which operation did the user request?

**A1 · Partition the request under [BI-01](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#1-which-answer-is-due).** At a direct, notebook or application entrance select each line with perimeter, effective definition, frequency, basis, issue and revision, cutoff, unit, sign, comparison rule and permission. Define the expected keys and mandatory results before calculation. Keep a stock, rate, already separated flow or another perimeter outside the cumulative selection.

## 2. Which closes are necessary?

**A2 · For one period apply [BI-02](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#1-which-answer-is-due).** For a quarter use [the complete QI-1 procedure](02-Selected-quarter-calculation.md) with its admission order, exact conversion, sign rule, evidence and return conditions. Use two cadences only with evidence for the same selected basis and correct dates. For a month apply those same tests to the monthly window with January as the first period. Use the confirmed reset for January. Otherwise require the exact previous month end and current close in the same year. A monthly selection is a distinct calculation.

Check invalid input and unsupported scope first, then contrary evidence before absence, then unresolved support. Compute current less earlier only after qualification. From 20 to 12 the signed fiscal result is −8. A nonnegative definition rejects that result. Unproved compatibility permits neither conclusion.

**A3 · For a sequence apply [BI-03](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#1-which-answer-is-due).** Start each year at January or Q1. Use the first cumulative after confirming the reset. Subtract adjacent cumulative closes thereafter. Require every close through the requested end to certify the chain. For only three monthly contributions to Q2 require the March base through June.

| Closing month | Jan | Feb | Mar | Apr | May | Jun |
| --- | --- | --- | --- | --- | --- | --- |
| Reported since January | 25 | 60 | 100 | 140 | 200 | 260 |
| Individual period | 25 | 35 | 40 | 40 | 60 | 60 |

Remove May. June stays 260 since January. The last two individual flows lose support. The difference 120 from April to June covers two months. March and June can still establish Q2. A [loan disbursement history](12-Building-quarterly-and-annual-loan-disbursements.md) has its own monthly evidence requirements.

## 3. Does the earlier part match?

**A4 · Recheck each pair under [BI-04](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#2-a-revised-march).** Suppose a new June release still shows 260 but restates March to 130. With confirmed inclusion on that revised basis Q2 becomes 130. A comparator of 100 would mix revision and activity. An equal revision to March expenditure can preserve the [balance check](22-Reconciling-budget-balances-and-releases.md). Recheck April's increment as well. If the June basis is uncertain, hold Q2 even when both figures are present.

A close on 29 June contradicts the required interval. A published zero participates on its actual basis. An absence supplies no opening zero. A revision after the cutoff cannot displace the earlier citation. Never bridge a gap with December, an annual report or a previous breakdown. Preserve independently supported intervals.

## 4. How do I compare flows?

**A5 · Choose the matching rule.** For [BI-05](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#3-absolute-change-over-a-year) compare reported amounts on the same perimeter, line, frequency and measurement and revision basis. Require full windows one calendar year apart with identical start and end month and day. Later 260 less earlier 240 through June gives +20 over first halves. February 28 and 29 as endpoints fail this strict test. A leap day inside two complete years does not. A last-day rule would be a different comparison.

For [BI-06](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#4-a-ratio-with-an-explicit-denominator) match one numerator and one denominator for each key within one evidenced edition. Require the same actual interval, frequency, perimeter, definition context, valuation, currency and scale. Resolve missing, extra, repeated and competing terms before claiming complete pairing. Reject mixed increments and reports for this measure.

Under [BI-07](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#4-a-ratio-with-an-explicit-denominator) preserve the exact signed quotient. A missing denominator leaves it unavailable. A verified zero makes it undefined, including 0/0. A zero numerator over a nonzero denominator gives zero. For six decimal places divide a million times the absolute numerator by the absolute denominator after exact common scaling. Round up when twice the remainder exceeds the divisor or equals it with odd quotient. Restore the sign. Thus 1 over −3 displays −0.333333. A signed quotient alone establishes no share.

## 5. What can another analyst infer?

**A6 · Apply [BI-08](../../../02-What/01-Stratbox/01-Statistical-objects/14-Budget-increments-changes-and-ratios.md#5-reuse-and-uncertainty).** For exact nominal differences add the known absolute error limits, with zero at the reset. Mark the bound unknown if any required limit is unknown. For a denominator interval clear of zero take the least and greatest of all four endpoint quotients with the numerator interval. For [2,3] over [−4,−2] this gives [−1.5,−0.5]. If zero is possible in the denominator, keep a defined nominal ratio separate from any unsupported finite bound. An interval crossing zero leaves direction open.

Carry occurrences, permissions, basis, precision and applicable calendar into [the retained result](../03-Interpretation-and-alignment/16-Preserving-fiscal-observations-and-evidence.md). Check combined disclosures and reopen affected claims on revision. A calculation alone leaves prior editions in place.

**FIXED.** The selected interval, complete chain, annual comparison and paired ratio have distinct operand requirements.

**BOUNDED_OPEN.** Use verified monthly or quarterly material as eligible. Test a missing month, a hidden revision, a leap endpoint and a zero within the denominator range.
