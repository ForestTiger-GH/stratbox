# LLD-SBX-A01-001960 · Historical extremes and consecutive changes

**The latest known high may be earlier than the last actual high.** This proposed [history comparison](../../../02-What/01-Stratbox/01-Statistical-objects/36-Peer-ranks-and-historical-context.md#3-what-counts-as-an-unusual-movement) checks [historical precedence and consecutive changes](../../../03-How/01-Stratbox/04-Integration-and-calculation/41-Checking-rank-and-historical-context.md) against the required calendar. It retains the distance that the evidence can establish.

[Direct dependencies](88-Historical-run-dependencies.md#lld-sbx-a01-001960) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m04) · [R03](#lld-sbx-a01-001960r03). Establishes the verified run length and any uncertain extension.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-001960r01). Supplies the permitted historical releases under the comparison rule.
- Contributes [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R01](#lld-sbx-a01-001960r01). Determines the eligible transformation behind each observation.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-001960r04). Traces changed incidents into dependent histories and claims.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-001960r04). Assesses exposure from quoted positions and excluded dates.

## Contents

1. Reconstruct the historical frame.
2. Search for the last qualifying observation.
3. Count a strict run.
4. Reassess the wording after revision.

## 1. Recover every relevant position

### LLD-SBX-A01-001960#I01

**FIXED.** The context evaluator counts verified comparisons of eligible observations. The elapsed period between dates, the number of printed rows and the number of confirmed transitions are different quantities.

### LLD-SBX-A01-001960#R01

Freeze the target date and observation, reference window, frequency, [calendar sequence](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02), season, regime, transformation, units, comparison direction, revision basis, cutoff, minimum history and inclusion of the current observation. Define whether history compares levels, changes or rates. Expand the underlying support before calculating each comparable observation. A missing earlier term can affect several displayed changes.

Mark expected positions with supported comparable values, confirmed exclusion from this question, a proven bound or unresolved status. Retain the applicable eligibility and minimum count separately for every proposed statement. For a season-specific comparison, planned intervening months outside that season are excluded by definition. They cannot silently disappear from a request about consecutive monthly increases.

## 2. Establish the latest qualifying date

### LLD-SBX-A01-001960#R02

For the most recent prior value strictly above the target, scan eligible dates backwards starting immediately before the target period. A proved value at or below it cannot qualify. Skip a confirmed exclusion under the declared policy. A missing eligible value whose upper bound cannot exceed the target also cannot qualify. Record each comparison with its actual evidence. Apply the [joint comparison rule](83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r03) if the target or any competitor varies.

A supported larger value is the latest only if every later relevant position has been ruled out. Otherwise keep it as a known earlier occurrence and identify the unresolved interval. With no qualifying date, report absence in the whole stated window only after excluding every candidate. A short series can still document its observed range. A claim requiring more history stays unavailable. An unfinished search can confirm a latest occurrence only if the entire required later interval and the other coverage terms are already settled.

## 3. Count adjacent transitions

### LLD-SBX-A01-001960#R03

For a run ending at the chosen date require a qualified endpoint. Start with zero transitions. Compare it with the immediate preceding position under the run calendar. For a rise require later strictly greater, for a fall strictly smaller. On success increment once and move to that preceding position. Stop at equality or the opposite direction with a verified break. Stop at missing or incompatible support with an unknown extension. Never bridge the gap by comparing the next available earlier observation.

Return the earliest and latest verified endpoints and number of successful comparisons. For a run touching the oldest inspected date identify whether the claim is restricted to that window. A tail with k verified transitions has k + 1 supported positions. A lone supported endpoint has zero verified transitions. An unsupported endpoint leaves the requested terminal run unresolved.

### LLD-SBX-A01-001960#R04

**BOUNDED_OPEN.** Use a fixed historical assertion, a current reassessment or a separately named eligible-only comparison. For a full list of runs scan forwards once, ending the current run at each break and opening a new start at the next usable position. An observed reversal can itself start the opposite run. Keep an uninspected prefix distinct from a confirmed stopping observation. Bound expected history, underlying lookback, arithmetic and exposure of excluded terms.

Recompute affected observations and incident comparisons after a revised source, treatment or seasonal estimate. An altered comparison can join or split long runs. Extend reassessment to the next established break in each affected direction and revisit any longer-window claim. Check rank, omissions and quoted dates together under current rights. Preserve the earlier assertion on its original evidence.

## 4. Test gaps

### LLD-SBX-A01-001960#V01

For 5, 6, 8, missing, 9, 10 the opening rise has two transitions and the verified terminal rise has one. A valid 8.5 in the gap gives five transitions. A valid 9 gives equality at the next step and a terminal run of one, now with a known break.

### LLD-SBX-A01-001960#V02

For 12, 8, missing, 9, 10 the first observation is known to exceed the target 10. A third value of 11 would be more recent. A supported upper bound of 10 on the gap excludes it and establishes the first as latest within this window. A rule requiring ten comparable prior observations still fails.
