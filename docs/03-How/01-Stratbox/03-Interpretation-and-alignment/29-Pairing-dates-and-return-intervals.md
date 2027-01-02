# Pairing dates and return intervals

**Match both ends of a return.** The same Wednesday close can end one series' Monday-to-Wednesday change and the other series' Tuesday-to-Wednesday change.

**Target Stratbox procedure.** For constructing a paired sample for a comparison, plot, correlation or model. Retain the expected pairs before exclusions.

## Contents

1. Set the schedule and economic relation.
2. Distinguish joint closes from individual sessions.
3. Check economic continuity and compounding.
4. Reconcile the sample.

## 1. Which observations belong together?

**A1 · Under [XC-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#1-what-defines-a-pair) define the target schedule and intended relation to the second series before removing absent values.** Recover economic times, local time zones, actual closing instants, units, [editions](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) and calendars. Compare availability even on the same day. A later close can include news absent at the earlier one.

For [XC-02](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#1-what-defines-a-pair) check [the number and role of counterparts](04-Matching-statistical-operands.md). Distinguish an interval flow, instant, session change and reporting label. Aggregate three compatible complete months for a quarterly flow. Repeating one quarterly measurement in three monthly positions changes its weight and supplies no independent monthly observations. Require separate grounds for a mixed-frequency study.

## 2. Did both markets trade?

**A2 · For [XC-03](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#2-which-start-belongs-to-the-return) require the same eligible start and end and one session on each side.** Suppose a security closes at 100 on Monday and 104 on Wednesday after a scheduled Tuesday closure. Its index closes at 200, 202 and 206. The security's 4% and the index's 100 × 4/202 percent end together but start on different dates. Exclude that single-session pair.

For [XC-04](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#2-which-start-belongs-to-the-return) take successive common scheduled closes instead. From Monday to Wednesday recover 4% and 3%. Identify the elapsed time and intervening sessions. If both markets were open Tuesday and a record was lost, the common schedule has a gap. A distinct comparison on observed common closes must disclose the bridge.

## 3. What is the return on the same holding?

**A3 · Under [XC-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#3-which-transformations-preserve-the-question) check price versus total return, denomination, distributions, share count and adjustment edition.** With a two-for-one split and no other event, one unit at 100 becomes two at 52. The equivalent holding rises by 4%. The raw unit price falls by 48%. Verify that the adjustment evidence existed at the [decision time](../04-Integration-and-calculation/49-Checking-lags-against-release-time.md).

For [XC-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#3-which-transformations-preserve-the-question) compound consecutive simple returns by multiplying one plus each fractional change. A 10% increase followed by a 10% fall gives 1.10 × 0.90 = 0.99. For positive ratios add their natural logarithms instead when log returns are intended. Match conventions and actual intervals before comparison. Never bridge unavailable valuation implicitly.

## 4. Which pairs reached the output?

**A4 · Under [XC-07](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#4-which-pairs-reached-the-result) retain expected and used pairs, actual source positions, exclusions and reasons.** Record common span, largest gap and any duration weights. Distinguish absence, invalid base, non-trading date, lateness and conflict as permitted. Losing one interior close can remove two adjacent returns.

For [XC-08](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#4-which-pairs-reached-the-result) keep each method's supported sample and the common sample for comparing methods. Retain prehistory including the first base and any lagged observation outside the visible range. Check changes of calendar, gap and cutoff before comparing [coefficients](../04-Integration-and-calculation/47-Calculating-linear-and-rank-correlations.md).

**FIXED.** The schedule and both endpoints determine each pair. A gap changes the evidence even when both last values survive.

**BOUNDED_OPEN.** Use individual sessions, common scheduled closes or an explicitly qualified observed interval. Change a closure into a missing quote.
