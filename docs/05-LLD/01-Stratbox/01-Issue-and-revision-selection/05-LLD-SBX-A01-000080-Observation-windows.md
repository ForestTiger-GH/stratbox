# LLD-SBX-A01-000080 · Observation windows and evidence of change

**A positive observation can prove that a publication was visible by a deadline. A first observation after the deadline usually cannot prove it was late.** This proposed inspection separates a publication obligation, the evidence acquired in a visit and the point at which a result became usable.

Use the [release timing procedure](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/09-Dating-a-change-in-a-release.md) for the chosen channel, component, audience and stage. A listing, a complete report and a qualified observation of one amount are distinct subjects of inspection.

[Direct dependencies](06-Observation-windows-dependencies.md#lld-sbx-a01-000080) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000040#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m03) · [R03](#lld-sbx-a01-000080r03). Bounds genuine observations and unknown intervals on the selected time basis.
- Contributes [ARC-SBX-A01-000540#M01](../../../04-Architecture/06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000540m01) · [R02](#lld-sbx-a01-000080r02). Supplies attributable visit evidence when the observation is commissioned from a service.
- Contributes [ARC-SBX-A01-000380#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000380m02) · [R04](#lld-sbx-a01-000080r04). Applies the responsible clock and scheduled windows to a managed watch.

## Contents

1. Generate the expected occasions.
2. Record what a visit actually observed.
3. Bound a change and judge a deadline.
4. Resume a partial inspection and challenge its limits.

## 1. Construct the expected set

### LLD-SBX-A01-000080#I01

**FIXED.** The catalogue owns the reach of the observation. The watch coordinator owns the obligation to visit when one exists. The issuer controls its own timetable. No successful present visit can manufacture an earlier visit or fill a past interval by itself.

### LLD-SBX-A01-000080#R01

Freeze the [schedule revision](../../../02-What/01-Stratbox/02-Publisher-coverage/26-Release-stages-and-revised-dates.md#1-which-date-applies), issuer, stage, audience, channel, reference period, report parts, local calendar, time zone, exceptions, endpoint inclusion and precision. Classify each rule as a commitment, estimate, possible reference grid or unknown. A filing date or a displayed month end cannot become a publisher deadline by default.

Split the requested range at every effective change. Enumerate reference starts in each covered segment using its active frequency and calendar. Include its lower bound and exclude the next segment start. Apply explicitly scoped cancellations, additions and postponements. Preserve both the effective time of a replacement and when the relevant observer learned it. A changed appointment discharges a previous commitment only with evidence of that consequence. Keep a separate obligation per stage and required component, including any independently released parts. Record an uncovered range explicitly. A rule for monthly starts through November gives no December promise even if a December release appears.

## 2. Establish what happened

### LLD-SBX-A01-000080#R02

Key an observation by actual observer, selected source and representation, scope, attempt identity and clock basis. Record scheduled occasion if any, start and completion with uncertainty, accessible parts, channel, audience, outcome and freshness evidence. A supplied copy establishes a present encounter. Without further proof it cannot establish a fresh publisher observation. For a service require its actual extent and sampling conditions.

Keep a due occasion without execution evidence distinct from a confirmed miss, attempted refusal, failure, uncertain result or adequate reading. Update the attempt account on failure. Advance an adequate-reading boundary only for the actual examined scope and comparable evidence, retaining earliest positive support separately. A verified listing leaves the last adequate body time intact. If an encountered body fails interpretation, keep the older qualified reading with its age and the current unresolved evidence. No assertion of continuing currency follows.

Compare membership, order, duplication, position, layout, notes, content, status, unit, value and method independently. A page move can affect a quotation. A blank to zero changes the reported observation. Require [coordinate qualification](03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03) before changing the interpretation. Report a content change even if the listing day is unchanged.

## 3. Bound the evidence

### LLD-SBX-A01-000080#R03

For each comparable object define an observation interval containing all possible sampling instants. Require a common clock, actual ordering and adequate freshness for the channel. If old content holds at an earlier instant s and different content at a later t, at least one visible change occurred after s and no later than t. Use the earliest possible s and latest possible t as conservative outside limits. Retain the precision and open or closed ends. If order or freshness fails, report the encounters alone. Equal readings at the two ends leave intermediate appearances possible.

For an inclusive deadline D, an adequate positive observed wholly by D establishes availability by D. To label first availability late require affirmative later availability and independent coverage excluding any earlier qualifying presence through D. A single absence at D cannot exclude a prior release and withdrawal. Apply the stated boundary for exclusive deadlines. Treat overlapping uncertainty as unresolved. Use [the correct event](01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) for a local qualification or decision rather than transferring a publication judgment.

For a serial preparation chain with deadline T subtract each required duration and waiting allowance from T to find the latest start. Keep a duration on its elapsed-time basis separately from the wall-clock observation. Unknown necessary delay leaves feasibility open. Historical discovery lags of 1, 2 and 4 days have median 2. A new lag of 3 can reflect visit frequency. Record its population and measurement definition, with no breach inferred from this estimate.

### LLD-SBX-A01-000080#R04

**BOUNDED_OPEN.** The analyst chooses the current inspection, an explicit lookback or all covered history, subject to permission and cost. Generate the requested set independently of the observed list. Add supporting periods outside that window as separately justified inspections. Mark releases checked, unavailable, unresolved and outstanding. Only claim absence for the covered and adequately interpreted population. Distinguish day unchanged, listing unchanged, body unchanged and no eligible revision found.

At interruption retain the supported coverage, cursor, exact evidence, authority and unexamined remainder if permitted. Recheck them on return. Resolve uncertain earlier contacts before repeating them. An accepted visit remains subject to its own waiver, delay or missed-visit decision. A complete replacement history can establish the intervening source state without proving execution of a missed visit. At a limit hold the wider claim. For s schedule boundaries, n generated occasions and k examined observations, ordered enumeration visits each once after sorting. Require increasing starts, bounded ranges and a finite inspection allowance. Charge actual parts and bytes separately. No polling starts inside this decision.

## 4. Distinguishing checks

### LLD-SBX-A01-000080#V01

A complete listing lacks the entry at 08:55 and contains it at 09:02. The interval (08:55, 09:02] straddles 09:00. Timeliness remains unresolved. Suppose the last adequate body at 14:40 contains 100, a 14:55 visit fails, a 15:01 listing shows the same day and the body at 15:04 contains 130. The body interval is (14:40, 15:04]. Qualification at 15:09 misses a 15:05 use deadline. Remove freshness evidence across caches. Retain two body encounters but no origin interval.

### LLD-SBX-A01-000080#V02

For a 16:00 briefing subtract ten minutes of preparation and twenty of analysis, then two of qualification. Detection must occur by 15:28 under zero further wait. Delay by one additional minute and the bound moves to 15:27. Inspect three out of twelve earlier issues. Keep nine open plus any necessary comparator outside the original horizon. Repeat the listing alone and require no change in body coverage.
