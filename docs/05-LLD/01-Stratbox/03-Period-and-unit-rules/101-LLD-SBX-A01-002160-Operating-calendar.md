# LLD-SBX-A01-002160 · Operating exposure and calendar coverage

**The calendar for a flow must describe when its activity could take place.** This proposed [exposure decision](../../../02-What/01-Stratbox/01-Statistical-objects/40-Calendar-exposure-and-seasonal-effects.md#1-which-days-matter) matches [working days, settlements and future assumptions](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/26-Testing-calendar-exposure.md) to the actual economic history.

[Direct dependencies](102-Operating-calendar-dependencies.md#lld-sbx-a01-002160) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000130#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01) · [R04](#lld-sbx-a01-002160r04). Establishes the effective calendar extent and supported assumptions.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-002160r01). Supplies the eligible calendar issue at the historical cutoff.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-002160r02). Resolves the operating exposure that corresponds to each actual period.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-002160r04). Traces the revisions affected by a calendar announcement.

## Contents

1. Bind the operating calendars.
2. Build the period exposures.
3. Distinguish a stock close.
4. Check every required extension.

## 1. Identify the affected activity

### LLD-SBX-A01-002160#I01

**FIXED.** The seasonal analysis owner establishes admissible calendar support for each segment and date. A correct count under one schedule cannot establish exposure under a different operating rule.

### LLD-SBX-A01-002160#R01

For each economic series identify the segment, territory, activity, channel, applicable hours, local clock, measurement interval and relation of activity to reporting. Resolve the [actual calendar issue](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04) with its issuing authority, jurisdiction, applicable exceptions and availability at the decision cutoff. Preserve historical schedules and known changes separately. A retrospective correction needs another selection.

Establish the required extent from the estimation span, prior support for effects crossing boundaries, applicable event windows, backcasts and forward extensions. Keep the calendar and its assumptions available beyond the displayed period. Distinguish a known opening, a known closure, a forecast assumption and unresolved coverage. One segment's known schedule cannot fill another's missing exception.

## 2. Establish period exposure

### LLD-SBX-A01-002160#R02

Generate the actual dated opportunities for service from the schedule, including leap days and transferred working days. Partition each date by operating changes, breaks, closures, holidays and partial reopening. Apply the documented precedence of exceptions. Preserve the union of closed spans. A second reason covering the same closed interval removes no additional exposure. An unresolved conflict remains visible. Require authority for any assumed partial-day fraction.

Use the [active-time rule](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r02) for open periods. For a day-equivalent profile divide actual supported active duration by the applicable full-day duration in the same clock units. Keep the actual day class and any transferred business-day role separate. Aggregate mutually exclusive fractions once by weekday and measurement period. Check that the disjoint class totals recover the intended total exposure. Retain the unweighted daily components for diagnosing any dependency between regressors.

Where different channels operate simultaneously, combine only under the declared economic relationship. A common opening interval uses its union. A sum of channel-hours or a weighted mix requires its own compatible units, dated weights and interpretation. The activity being explained cannot silently determine its own exposure.

## 3. Establish the closing event

### LLD-SBX-A01-002160#R03

For a separately qualified stock recover the [actual reporting close](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01), reference date, last eligible activity time, intervening settlement schedule and first visibility. Specify which postings enter the position. A holiday before settlement and the same holiday after settlement can give equal working-day counts and different balances. The initial flow profile cannot qualify this stock by itself.

## 4. Check assumptions at the information end

### LLD-SBX-A01-002160#R04

**BOUNDED_OPEN.** Use an eligible operating schedule, a documented approximation for a stated question or a separately authorized future assumption. Compare the required segment-date set and the actual calendar coverage in both directions. An extra date cannot replace a missing date. If an estimator needs a longer span, recheck both limits and support for the enlarged request. Hold the dependent treatment if any essential exposure remains unresolved.

Return dated exposures, calendar basis, known extent, assumptions, competing schedules and omissions. Bound segments, time boundaries, extension length and evidence. Reassess the [affected estimates and claims](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) on a changed announcement. A future notice learned later cannot enter a past decision as observed knowledge.

### LLD-SBX-A01-002160#V01

A period has 21 weekdays. One date is closed for two overlapping reasons. The eligible count is 20. A supported half-day reopening raises it to 20.5. Removing a full day for each reason would incorrectly give 19 before reopening.

### LLD-SBX-A01-002160#V02

The selected calendar covers twelve future months. A revised request uses 36. Record the 24 additional unsupported months. A distinct scenario can support an alternative if admitted. Neither the scenario nor a later announcement can make those months originally observed.
