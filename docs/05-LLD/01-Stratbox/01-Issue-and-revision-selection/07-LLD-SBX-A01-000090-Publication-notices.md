# LLD-SBX-A01-000090 · Publication transitions and notice delivery

**One accepted change can create several independent delivery obligations.** The proposed publication history preserves each change even when no message can leave. A recipient can still be waiting for an earlier notice after another recipient has received a later one.

Use the [notice procedure](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/10-Recording-and-delivering-publication-notices.md) for day feeds and individual monthly trading reports. A single status read, a preview, commitment of an observation, preparation and delivery all have different effect boundaries.

[Direct dependencies](08-Publication-notices-dependencies.md#lld-sbx-a01-000090) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000040#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m03) · [R01](#lld-sbx-a01-000090r01). Orders the accepted observation, position and any event in the feed history. The same order binds registration boundaries even in direct use.
- Decides [ARC-SBX-A01-000380#M03](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000380m03) · [R03](#lld-sbx-a01-000090r03). Orders the per-subscriber follow-up where the application manages delivery.
- Contributes [ARC-SBX-A01-000220#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m03) · [R04](#lld-sbx-a01-000090r04). Reconciles the intention and outstanding effects of an external notice.
- Contributes [ARC-SBX-A01-000550#M01](../../../04-Architecture/06-Plugins/03-Provider-layout/01-Supplier-and-caller-boundaries.md#arc-sbx-a01-000550m01) · [R04](#lld-sbx-a01-000090r04). Records actual service attempts and replies for commissioned delivery. A destination retains its own acceptance.

## Contents

1. Order the observation with its event.
2. Distinguish day feeds and revised reports.
3. Match recipients and prepare notices.
4. Settle uncertain delivery and challenge the history.

## 1. Commit the observed transition

### LLD-SBX-A01-000090#I01

**FIXED.** The publisher catalogue owns the accepted observation and event sequence. The application watch owner, when present, orders authorized follow-up. A channel owns the attributed consequence of each attempt. A single subscriber failure cannot reverse a source transition or settle another subscriber's obligation.

### LLD-SBX-A01-000090#R01

A saved-status read returns the last recorded scope and age only. A preview uses supplied evidence or a separately authorized visit. It changes no accepted position, event or dispatch cursor. For live commitment bind feed, comparison profile, effective scope, observation identity, previous accepted version, order evidence, permitted action and the [actual observation](05-LLD-SBX-A01-000080-Observation-windows.md#lld-sbx-a01-000080r02). Keep historical inspections on a distinct, read-only path.

For each feed and comparison scope use one effective order for source decisions and registrations. A live history must support durable atomic compare-and-append, uniqueness of the observation decision under its original identity and consistent inquiry through the promised term. Without these guarantees refuse commitment. A read or preview may remain available.

1. Within that order recheck authority and recover any decision on the original identity. If the bound request agrees return that disposition under present read rights. On a different binding report conflict. Do not compare the old request to today's latest value first.
2. Compare the observed predecessor and the current position. On mismatch obtain the winner and re-evaluate the evidence against the new predecessor only if the observation can still be placed in order. Never present an older observation as a new return merely because its reply arrived late. Hold ambiguous order for reconciliation.
3. Classify the observation under R02. Append the resulting decision, position and any event in one transition. Give each accepted history entry a strictly increasing position within this feed and scope. No event is visible before commit. Record a gap or pending finding without advancing an unsupported accepted value.
4. On loss of the reply, inquire by the original identity. An unresolved outcome blocks duplication. A later registration or change cannot erase the original decision. Bound contention by the remaining attempt and time allowance.

## 2. Compare only like evidence

### LLD-SBX-A01-000090#R02

For [day feeds](../../../02-What/01-Stratbox/02-Publisher-coverage/03-Date-watches-and-release-notices.md#2-what-the-date-means) require complete traversal of the configured scope on one calendar basis. Use exposed dated forecasts and scenario conditions for the Ministry of Economic Development, file dates across exposed years and topics for DOM.RF and visible dates in the unfiltered latest-research grid for J.P. Morgan. Exclude featured items outside that grid and hidden dates. An empty or incomplete set supplies no new maximum.

The first adequate maximum establishes a quiet baseline. A strictly greater day replaces it and creates one event naming the old and new days. Equality records an observation. A regression or unresolved scope keeps the previous accepted day and records a reason. Require demonstrated continuity before carrying the baseline into a changed definition. Otherwise start a separate baseline. A jump does not enumerate intermediate publications.

For [Moscow Exchange reports](../../../02-What/01-Stratbox/02-Publisher-coverage/03-Date-watches-and-release-notices.md#3-which-trading-report-changed) identify the Russian-language exchange-wide monthly trading summary by news identity, publication day, reporting month and actual material. Require the report, controlling notes and tables. A single market, retail-only activity, financial results or an annual headline alone cannot qualify. Hold a rival identity for the same month pending resolution. Record decoration separately from substantive changes.

Establish the initial quiet collection with its boundaries and inspected members. A newly verified report outside that baseline or a material revision of a known report generates its own event. Reuse an existing retained representation only while its required contents remain checkable. A repeated body after an intervening different one is a distinct transition. A page move requires overlap on verified identities and ordering. Otherwise reacquire the affected window within allowance or keep the gap. Track remaining bodies separately from remaining pages. An already selected body can finish after a later listing failure.

## 3. Bind each notice to a route

### LLD-SBX-A01-000090#R03

Record the registration decision in the same effective order. Bind subscriber, route, destination, permitted content, start position and any end. By default an event follows its effective start and precedes its effective termination. The history gives distinct positions to competing actions. A separately authorized retrospective grant specifies the earlier range. A repeated active registration under the same terms returns its original start. A different destination requires a new decision. Closing a route preserves its earlier dispositions and still requires current permission to settle them.

Fix the route set, history upper bound, examination budget, preparation grant and delivery budget for a pass. Scan in position order from just beyond each confirmed examined boundary. For each in-scope event determine membership at that position. Use one durable obligation per event occurrence, registration, destination and approved content version. Atomically retain the obligation or explicit disposition **with** advancement of that route's examined boundary. A competing scan must use the existing disposition or recheck from the winning boundary. A delivery attempt cannot move an examination cursor. No preparation grant means no new prepared records.

A notice states the two observed days or the actual release, period and revision, with the extent checked. Recheck destination, permitted content, current authority and combined exposure immediately before release. If an effective change invalidates preparation, block that obligation pending a fresh authorized decision. An application must also establish the attributable visit and follow-up mandate. Do not reveal a restricted title on a less protected surface.

### LLD-SBX-A01-000090#R04

**BOUNDED_OPEN.** The ordering owner chooses strict order or independent dispatch under the route agreement. Strict order blocks later items behind an unresolved or blocking rejected item. Independent dispatch may pass the gap while retaining it. Both preserve prior unresolved attempts. Record the chosen agreement with the obligation.

Before possible contact admit at most one outstanding actor for the original effect and retain the intended channel, recipient, content, attempt, current decision epoch and protection term. Require effective exclusion of competing or delayed dispatch for any retry that needs it. Treat interrupted contact as possible delivery. Distinguish unsent, definitely rejected, unknown, channel accepted and independently confirmed recipient access. Record later evidence against the original attempt. Channel acceptance cannot prove reading.

Apply [the original-effect inquiry](../../../03-How/06-Plugins/03-Replacement-and-cleanup/01-Settling-an-uncertain-effect.md) under current read authority. An empty history from a replacement channel cannot settle the attempt. Apply the [full repetition test](../06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r04) to each possible consequence, including fees. Require authoritative exclusion of prior and delayed effects or effective same-order duplicate protection before an authorized repeat. On loss of evidence or term expiry keep the uncertainty and block unsafe resubmission. Never send on a status inquiry. A delayed notice reopens its current destination and evidence under current permission.

For e events and r routes a direct examination admits at most e × r membership checks for this cut, plus separately bounded page, body and attempt work. Stop on any exhausted allowance. Return the actual examined positions, unchecked range, outstanding bodies, prepared obligations and per-route outcomes. One pass need not finish another group's work.

## 4. Distinguishing checks

### LLD-SBX-A01-000090#V01

Days 3, 6, 6, 4 yield accepted days 3, 6, 6, 6 and one event. Reports P, P, Q, P under one identifier with a material confirmed Q give two corrections after a quiet P. Crash between event preparation and commitment. Neither event nor advanced baseline may survive alone. Lose the reply after commitment and replay the same observation. No extra event may appear.

### LLD-SBX-A01-000090#V02

East starts after position 40 and West after 43. Events at 43 and 51 give two East obligations and one West obligation. With one attempt per route let East 43 be rejected and West 51 succeed. Under strict ordering East 51 remains held. Changing only to independent order and providing a fresh attempt allowance can admit East 51. The rejection at 43 remains attributable. A third route examined through 42 has no supported answer about 51. Re-register East and require its original boundary.
