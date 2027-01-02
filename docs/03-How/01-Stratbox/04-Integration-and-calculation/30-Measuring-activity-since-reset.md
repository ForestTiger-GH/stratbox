# Measuring activity since reset

**Find the boundary before the first period.** The opening for a stock comparison is a qualified previous close. A cumulative flow may instead have a verified zero at reset.

**Target Stratbox procedure.** For analysts measuring activity or change since the beginning of a calendar or fiscal year.

## Contents

1. Establish the cycle.
2. Select the stock or flow calculation.
3. Extend or reduce cumulative coverage.
4. Compare the same part of another year.

## 1. Where did the cycle start?

**A1 · Under [YD-01](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#1-where-did-the-cycle-start) determine the calendar, reset rule, inclusive coverage, close convention and target date.** Take 1 January for a calendar year or the actual start of the named fiscal year. Investigate changed reset dates and short cycles. Require evidence beyond a filename or first visible row.

For [YD-02](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#1-where-did-the-cycle-start) verify a zero reset, time additivity and complete first interval before using the first cumulative as an increment. A full July cumulative can give July activity at a July reset. A partial July, an unverified reset or a carried balance fails that inference. The [calendar quarter procedure](02-Selected-quarter-calculation.md) keeps its January boundary.

## 2. What moved?

**A2 · For a stock under [YD-03](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#2-is-the-question-about-a-stock-or-a-flow) take the [qualified close](../03-Interpretation-and-alignment/23-Matching-the-bounds-of-a-comparison.md) immediately before reset and the requested comparable close.** A preceding December balance of 100 million and a March balance of 120 give +20 million. If January 110 is the only earlier close, +10 describes the change since January close. The movement in January remains outside it.

For a flow under [YD-04](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#2-is-the-question-about-a-stock-or-a-flow) use a qualified cumulative amount or cover the elapsed interval exactly once with disjoint eligible components. Check time additivity first. Monthly counts of distinct clients can count one returning client twice. New advances of 45 million through March are a separate quantity from the +20. If [every month of issuance](12-Building-quarterly-and-annual-loan-disbursements.md) is required, retain the obligation even with a reported total.

## 3. Can the available evidence support another span?

**A3 · To extend under [YD-05](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#3-can-i-extend-or-shorten-a-cumulative-amount) check the anchor and complete remainder on the same definition and revision basis.** A first-half total of 80 plus July 12 and August 9 gives 101 through August. Record the extension separately from a reported eight-month total. The first six months remain undivided on this evidence.

To reduce under [YD-06](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#3-can-i-extend-or-shorten-a-cumulative-amount) take the cumulative through the target end and subtract the cumulative through the instant immediately before the start. Verify common reset and that the later close still includes the earlier contribution on the selected basis. Separate revisions from new activity. For June alone in the example obtain the May close as well. A [comparison of June and May](31-Comparing-months-from-cumulative-closes.md) needs further support.

## 4. Which earlier amount answers the question?

**A4 · Under [YD-07](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#4-what-is-comparable-a-year-earlier) reconstruct the corresponding elapsed window in the earlier cycle.** For eligible totals of 120 and 100 through June, [ordinary growth](29-Calculating-movement-and-growth.md) is +20%. Using 200 for the prior full year would yield −40% over different spans. Report a missing like interval instead of that substitute.

For [YD-08](../../../02-What/01-Stratbox/01-Statistical-objects/23-Since-the-start-of-the-year.md#4-what-is-comparable-a-year-earlier) label the amount since reset, its year-on-year change, growth in one month and any [annual equivalent](33-Calculating-annual-equivalents-and-compound-rates.md) separately. In an [annual presentation](../06-Edition-and-delivery/21-Presenting-economic-workbooks.md) omit redundant since-January columns as required. Keep the comparison between full years where applicable.

**FIXED.** Reset, close and elapsed coverage govern the supported operation.

**BOUNDED_OPEN.** Use a reported cumulative, an extension or a complete composition within its evidence. Check a fiscal reset and a missing inner month.
