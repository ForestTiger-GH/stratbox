# Matching the bounds of a comparison

**Write down the two requested intervals before looking for values.** Otherwise the previous row can turn a two-month movement into a supposed monthly change.

**Target Stratbox procedure.** For an analyst pairing observations or comparing two movements. Use the calendar, evidence and information cutoff of the actual request.

## Contents

1. Build the expected pair.
2. Resolve a close on each side.
3. Test yearly comparability.
4. Match two movements and report omissions.

## 1. Which earlier period was requested?

**A1 · Generate the reference under [LY-01](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#1-what-does-“previous”-mean).** For a month or quarter step back one calendar month or quarter. For an annual lag take the corresponding period one calendar year earlier at the same frequency. Require the exact reference even if no row is present.

For [LY-02](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#1-what-does-“previous”-mean) allow named endpoints, an explicit calendar lag or the preceding eligible observation. For the last choice investigate all closer candidates within the agreed population. A filtered page cannot prove that none qualifies. With January 100 and March 120 and no February, report +20 over two months if January is established as the previous eligible close. Leave the March monthly change unavailable. Record which question was answered.

## 2. What was actually measured?

**A2 · Identify both native dates under [LY-03](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#2-which-calendar-was-used).** Recover calendar, time basis for an intraday close, original measurement date or span, authority for any [reporting date assignment](../04-Integration-and-calculation/27-Assigning-measures-to-a-common-close.md), issue and [information cutoff](../01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md). A release in April can describe March activity. Apply a domain shift only to the date role for which it was authorised.

Under [LY-04](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#2-which-calendar-was-used) derive a required closing instant from the calendar or require a complete measured period. If the last two calendar days have no scheduled trading, the scheduled Friday close may qualify. If Friday was open and its quote is missing, Thursday cannot take its place on that rule. A separate as-of question may allow Thursday. Report its actual age and limit, and identify any unresolved later quotation that might displace it.

## 3. What counts as a year?

**A3 · Apply the named rule under [LY-05](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#3-what-counts-as-a-year-earlier).** February 2024 and February 2023 are two full months with 29 and 28 days. Keep those exposures under the full-month rule. Apply no daily adjustment unless requested. The [budget rule requiring matching end days](../04-Integration-and-calculation/23-Calculating-budget-increments-and-ratios.md) rejects the pair. For a single 29 February anniversary require an explicit mapping before selecting a substitute.

For [LY-06](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#3-what-counts-as-a-year-earlier) measure both elapsed intervals from the corresponding [cycle starts](../04-Integration-and-calculation/30-Measuring-activity-since-reset.md). Check short first years, breaks and changed calendars. A 53-week year against 52 needs a rule permitting that difference. A twelve-month lag from 31 March 2024 lands on 31 March 2023. A 365-day lag lands on 1 April 2023.

## 4. Do both changes cover the same interval?

**A4 · Match four endpoints under [LY-07](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#4-which-intervals-can-be-paired).** Check scheduled closures, missing sessions and consistent quoted units. A Monday-to-Wednesday change and a Tuesday-to-Wednesday change share only the end. To compare on successive common dates, rebuild both intervals from the common calendar and identify the sessions spanned. Do not call them one-session returns without that evidence.

Under [LY-08](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#4-which-intervals-can-be-paired) return requested and selected bounds, actual span, mapping, omissions, cutoff and supporting observations outside the visible history. If a previously missing endpoint appears later, reopen the comparison under the new evidence while preserving the earlier answer.

**FIXED.** The declared period and calendar determine eligibility before arithmetic.

**BOUNDED_OPEN.** Exact neighbours, previous eligible observations and as-of readings are distinct choices. Test a hidden February and a missing open-day close.
