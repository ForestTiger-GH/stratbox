# LLD-SBX-A01-001430 · Population editions and information boundaries

**Test the clocks before applying source preference.** This proposed [population choice](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/10-Population-editions-at-a-cutoff.md#1-the-question-and-its-boundary) identifies the publication eligible for [a particular time and reader](../../../03-How/01-Stratbox/01-Discovery-and-preparation/24-Choosing-a-population-edition-at-a-cutoff.md). Missing material can prevent a preferred answer even when another table is ready.

[Direct dependencies](144-Population-selection-dependencies.md#lld-sbx-a01-001430) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000090#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02) · [R03](#lld-sbx-a01-001430r03). Establishes the eligible population source under uncertain timing and competing revisions.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-001430r02). Checks the requested publisher and receipt events at the actual cutoff.

## Contents

1. Freeze the population and selection policy.
2. Test publication and receipt independently.
3. Choose the supported source and revision.
4. Distinguish readiness from historical replay.

## 1. Bind the request

### LLD-SBX-A01-001430#I01

**FIXED.** The population interpreter identifies the required annual role and channel preference. The issue catalogue establishes releases and eligible revisions. A selection identifies the evidence that must be checked. It grants no authority to copy, publish or replace it.

### LLD-SBX-A01-001430#R01

Freeze year measured, 1 January stock or whole-year regional mean, fields, population, geography, roles, purpose, source inventory, current rights and information boundary. For a regional mean of year Y require the Y + 1 bulletin. For a January stock consider the same year's [bulletin and operational channels](131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r01) within their supported scope.

**BOUNDED_OPEN.** Ask for the preferred source, one specified channel, a stated revision or an exact prior choice. Preserve every examined occurrence, actual announcement, unresolved visit, competing part and coverage limit. A complete local inventory supports a local choice. It cannot certify the latest public release. A missed candidate capable of changing the decision keeps it open.

## 2. Establish timely evidence

### LLD-SBX-A01-001430#R02

Order a publisher boundary, receipt boundary for a named participant or both. Preserve the corresponding [events and possible times](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) separately. An instant requires a zone and includes equality. For a date-only cutoff in this profile use instants before the next UTC midnight. Bind any expressly agreed business calendar separately. An event known only by local date spans the entire supported day under its own zone. Convert the possible instants, preserving any ambiguity.

For each required event mark a nonempty supported time set wholly within the limit timely and one wholly later late. A straddling set, missing evidence or unsettled clock remains unresolved. Flag contradictory evidence. Require every selected clock. A definite late excludes the candidate regardless of another unresolved clock. With no late, any unresolved required clock leaves possible eligibility. Only all timely passes. Ignore an unrequested clock for this comparison and retain its limits for stronger uses.

## 3. Establish precedence

### LLD-SBX-A01-001430#R03

For each [identified annual issue](131-LLD-SBX-A01-001370-Rosstat-issues.md#lld-sbx-a01-001370r02) distinguish encounters, bodies and publisher revisions. Collapse only repeated encounters of a proven common revision. For January prefer an eligible bulletin. Use the operational estimate by default only after establishing bulletin absence within scope or exclusion at the boundary, with an eligible estimate. A timely authoritative announcement of the relevant bulletin with unavailable or unusable material leaves the preferred answer unresolved. A known later announcement cannot retroactively prevent the earlier choice.

At the highest applicable rank require a unique [eligible winner](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04) under evidenced supersession or an explicit in-scope revision. Preserve unresolved competition even at equal totals. An explicit late or missing revision stays unsatisfied. File spelling, arrival order and changed bytes alone establish no precedence.

For uncertain timing ask whether any completion compatible with the evidence changes the winner, admits a new contest or removes the sole eligible choice. Resolve only on an invariant supported decision. A possible lower-ranked estimate cannot change a qualified unique bulletin. A possible bulletin can displace an eligible estimate. A separate explicit operational result can survive with its label. Bound candidate, event and precedence checks. If exhaustive comparison would exceed its authorized effort, require a sufficient dominance proof or leave the affected choice open.

## 4. Check material and replay

### LLD-SBX-A01-001430#R04

Check every commissioned member against the chosen revision, common origin and actual interpretation. A qualified bulletin stock can survive a missing annual mean for a stock-only order. A joint order remains incomplete. Neither an available operational count nor a new publication satisfies that bulletin mean by substitution.

For historical replay require the prior choice, channel, issue, release, actual body, members, interpretation, original clocks, alternatives and current access. An unavailable original member limits replay. A new cutoff, revision or additional role starts a distinct selection. Compare changed field identities, coverage, statuses and [affected uses](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) even on equal totals. Preserve the old decision and explain any limit of renewed review.

### LLD-SBX-A01-001430#V01

With both limits at 31 May and a settled inventory, September publication with unknown receipt and unknown publication with June receipt both fail. April publication with unknown receipt remains possible. April publication and May receipt qualify on time. If the last receipt is known only as 31 May, changing its cutoff to noon that day can leave it unresolved.

### LLD-SBX-A01-001430#V02

A March operational issue qualifies. A timely bulletin announcement without accessible material prevents a settled default. An announcement established to be later than the selected boundary has no such effect on that choice. A later preferred bulletin can support a new question but cannot recover a lost March body.
