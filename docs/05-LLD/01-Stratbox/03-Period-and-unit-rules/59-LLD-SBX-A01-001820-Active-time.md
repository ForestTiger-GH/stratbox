# LLD-SBX-A01-001820 · Effective time and activity per day

**A closed day, an open day with zero flow and an open day with no report have different effects.** This proposed [time weighting](../../../02-What/01-Stratbox/01-Statistical-objects/30-Weights-and-economic-exposure.md#3-how-much-time-was-active) establishes [exposure to a rate and amounts per active unit](../../../03-How/01-Stratbox/04-Integration-and-calculation/36-Weighting-rates-and-active-time.md).

[Direct dependencies](60-Active-time-dependencies.md#lld-sbx-a01-001820) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R02](#lld-sbx-a01-001820r02). Determines the active exposure counted by each applicable clock and economic role.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-001820r01). Checks correspondence of time exposure and measured quantity.

## Contents

1. Set the time convention.
2. Count the eligible duration once.
3. Compute a rate over time.
4. Calculate a flow per active unit.

## 1. Bind the schedule

### LLD-SBX-A01-001820#I01

**FIXED.** The contribution evaluator qualifies the time occupied by each exposure and its matching quantity. A missing observation never changes the calendar by itself. A rate observed at a single instant has no implied duration.

### LLD-SBX-A01-001820#R01

Freeze the [calendar](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r01), time zone and effective schedule, covered population, start and excluded end, closure and exception rules, time unit, treatment of breaks and partial days, information cutoff and intended quantity. Distinguish elapsed hours, complete calendar days, open sessions, fractions of a standard day and exposure over contracts. State whether a price remains effective through closure. A trading session calendar cannot determine the interest convention.

Identify each period for which a rate, activation, suspension or closing condition applies. Resolve conflicting reports and revisions before treating changes as effective. A rule effective from its starting boundary displaces the prior one there only on the confirmed scope. Preserve the earlier assignment for historical use.

## 2. Establish the active exposure

### LLD-SBX-A01-001820#R02

Partition the requested interval at its bounds, schedule changes, session starts and ends, applicable reporting boundaries, effective rate changes and any discontinuity material to the selected time scale. Sort unique boundaries. For each adjacent interval determine active, outside or unresolved from evidence rather than from flow. Count the interval once per intended exposure unit. For a common open calendar use the union of active spans. For contract-time, sum separately over eligible contracts and identify that distinct denominator.

For elapsed time subtract resolved instants on the declared timeline. For session fractions divide applicable duration by the stated positive full-session duration. Under a one-per-day rule evaluate its explicit day condition on the complete group before assigning one weight. Two disjoint openings of one day cannot earn two whole days. A day with an unavailable report can remain known open. A verified zero activity day still contributes its active time.

## 3. Weight a rate

### LLD-SBX-A01-001820#R03

For each positive duration establish exactly one applicable rate under the selected precedence. Overlapping effective notices require reconciliation, a gap requires evidence of continued effect, and a final close alone proves neither. Match [rate and exposure states](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r02). Sum rate times duration and divide by the positive total duration using the [weighted decision](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03). Preserve the rate unit and the actual time unit. An equal-quote mean, business-volume rate and accrued interest require their own evidence.

## 4. Normalize activity

### LLD-SBX-A01-001820#R04

**BOUNDED_OPEN.** For a flow per active unit establish the [complete compatible flow](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r03) over the same active population and window. For noncontiguous sessions apply the coverage test on each required span and reconcile the union. Require explicit treatment for activity outside that scope. A full-period source amount needs proof that it corresponds to the selected exposure. A missing open-day amount cannot silently reduce either the numerator or time. Retain any separately qualified aggregate.

Divide exact eligible flow by positive active exposure. Distinguish an undefined zero-time quotient from unresolved exposure. Preserve evidence and precision. This normalization alone cannot support a seasonal adjustment claim. For n boundaries allow O(n log(n + 1)) comparisons and a sweep over ordered changes plus actual overlapping-role checks. Bound time expansion, matching, arithmetic and retained evidence. Incomplete classification leaves dependent rates open.

### LLD-SBX-A01-001820#V01

At 10% for ten days and 13% for twenty, 360 percent-days over 30 days give 12%. The equal-quote mean is 11.5%. On a common clock, active intervals from 9 to 13 and 12 to 16 cover seven hours. Two distinct contracts with those lives represent eight contract-hours.

### LLD-SBX-A01-001820#V02

The pairs 200 over 20 active days and 210 over 21 both give ten units per active day. A confirmed twenty-first day with zero additional activity instead gives 200/21. An unavailable daily report does not establish that zero. A closure supported by the calendar preserves twenty days.
