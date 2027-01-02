# Testing calendar exposure

**An operating calendar must describe the activity being measured.** A weekday count can be accurate even when it assigns a full working day to a closed business.

**Target Stratbox procedure.** For deciding whether a calendar effect can be identified, estimated and removed from a particular movement.

## Contents

1. Recover exposure by segment.
2. Check the calendar available at the time.
3. Test whether exposure can be separated.
4. Compare the treatments under one question.

## 1. Which days can contribute?

**A1 · Under [ZC-01](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#1-which-days-matter) identify the activity, territory, channel, hours where material and relation to the measurement interval.** For a flow construct eligible exposure accounting for weekday composition, leap days, holidays, closures and transferred working days. A holiday during an existing closure removes no additional whole day. Resolve a partial reopening into justified fractional exposure or identify it as unsettled.

Under [ZC-02](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#1-which-days-matter) for a separately qualified stock recover the reference date, last reporting day, intervening settlement time and first visibility. Two twenty-day months can close on opposite sides of settlement. Check the actual [closing convention](23-Matching-the-bounds-of-a-comparison.md) before attributing the difference to exposure.

## 2. Which calendar was available?

**A2 · For [ZC-03](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#2-which-calendar-was-known) identify the source, edition, jurisdiction, coverage, applicable exceptions and [availability at the cutoff](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) for every affected segment.** Distinguish an unknown day from a confirmed closure and a confirmed opening. Reconsider the earlier answer separately if a holiday is later corrected.

For [ZC-04](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#2-which-calendar-was-known) cover the effective estimation and [extension spans](../04-Integration-and-calculation/44-Comparing-X-11-and-SEATS-estimates.md). Mark future assumptions beyond established dates. If 36 future months are needed but only twelve are covered, qualify a separately supported alternative or withhold the longer treatment. Never use a later announcement to label an earlier assumption as known.

## 3. What can the history identify?

**A3 · Under [ZC-05](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#3-can-the-effects-be-separated) record the normal exposure, centring period and treatment of ordinary seasonality.** At 22 days a norm of 21 gives one additional day. A norm of 20 gives two. The allocation can change while the joint prediction stays fixed. Use only information admissible at the historical decision for centring.

For [ZC-06](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#3-can-the-effects-be-separated) check dependence among length, weekday counts, seasonal effects, holidays and interventions. Suppose every fourth quarter has exactly one extra day and an excess of six over a known baseline. The history gives only a + b = 6 for the quarter effect a and daily effect b. Pairs (6,0), (2,4) and (0,6) reproduce it. In a fourth quarter without the extra day they predict six, two and zero. An otherwise identical observed excess of two would select (2,4) in this exact model. With noise, other shocks or changed scope, require further evidence before claiming a unique split.

## 4. Which removal can be defended?

**A4 · For [ZC-07](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#4-which-comparison-supports-removal) compare no calendar term, a generic weekday treatment and an economically supported calendar on aligned information.** For 210 units over 21 weekdays including one closure, daily activity is 10 per weekday or 10.5 per operating day. At a reference of twenty days the proportional estimates are 200 and 210. State the assumed constant daily productivity. Neither figure proves it.

Under [ZC-08](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#4-which-comparison-supports-removal) examine rationale, coefficient signs and stability, dependence, residual patterns, revisions and relevant later or held-out performance. Record unavailable comparisons. Preserve material disagreement in the statistical review and any [description of the movement](24-Identifying-the-movement-after-adjustment.md). A seasonal test does not resolve a calendar question.

**FIXED.** The selected calendar and the evidence separating its effect must cover the actual fit.

**BOUNDED_OPEN.** Use a qualified operating calendar, an explicit approximation or a more limited joint claim. Test the first quarter with a new exposure pattern.
