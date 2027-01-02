# LLD-SBX-A01-000320 · Visible catalogue and evidence paths

**Return the kind of match and the evidence for it.** A title can identify a monitored publication with no usable observations. A number in an exported chart can survive when its source binding is lost.

This proposed catalogue decision supports the [discovery request](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md#1-what-a-search-returns) and [five starting points](../../../03-How/01-Stratbox/01-Discovery-and-preparation/11-Finding-an-economic-measure.md). It covers description lookup and return of the authorized evidence path. A separate decision governs access to the data.

[Direct dependencies](10-Visible-catalogue-dependencies.md#lld-sbx-a01-000320) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000230#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m01) · [R02](#lld-sbx-a01-000320r02). Resolves permitted catalogue paths to visible matches and retained evidence for this question.
- Contributes [ARC-SBX-A01-000230#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m02) · [R02](#lld-sbx-a01-000320r02). Determines whether search coverage permits a complete result or a qualified continuation.
- Contributes [ARC-SBX-A01-000420#M01](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m01) · [R01](#lld-sbx-a01-000320r01). Restricts the population before ranking when the application returns a protected catalogue.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R04](#lld-sbx-a01-000320r04). Decides whether the actual combined application response can be released.

## Contents

1. Freeze the visible search space.
2. Follow the actual economic relation.
3. Enumerate without mistaking a page for a population.
4. Test reverse lookup and hidden alternatives.

## 1. Start within the permitted scope

### LLD-SBX-A01-000320#I01

**FIXED.** The catalogue owns the visible candidate set, the kind of relation behind each suggestion and the extent of search. The source owner qualifies an actual issue. The issuer of a display establishes what a reported cell or mark represented. Discovery confers no permission to fetch, publish or monitor.

### LLD-SBX-A01-000320#R01

Freeze the catalogue edition and applicable validity interval, caller, purpose, audience, language, original expression or reference, accepted context, requested object kinds, filters, ordering rule, page bound and work limits. Apply effective rights to each entry, field and traversable relation before matching, expansion, ranking, facets or counting. Include previous exposures when deciding the permitted answer. If this boundary cannot be enforced, restrict the operation to an independently authorized collection or withhold it.

Represent each visible entry by naming authority, kind, scoped identity, revision and interval. A typed link includes direction, actual endpoints, role, applicable interval, evidence and audience. Choose a start as follows.

| Entry | First resolution |
| --- | --- |
| Publisher | Match the [dated issuer and capacity](03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r01), then the permitted family and feed. |
| Topic | Follow defined subjects and labelled narrower or broader relationships. |
| Term or code | Preserve exact identifiers and the [approved comparison form](11-LLD-SBX-A01-000330-Question-resolution.md#lld-sbx-a01-000330r01) separately. |
| Cell or chart | Resolve the exact issued revision, mark or position and value state. |
| Territory or period | Match role, perimeter, frequency and observation interval. |

Intersect accepted filters across the same economic selection. Use alternatives within a filter only where stated. A publisher restriction concerns its issuer even when the publication measures a different country. A topic move cannot by itself create a new series. Report any proposed relaxation separately.

## 2. Establish what the result supplies

### LLD-SBX-A01-000320#R02

Traverse only declared relation types in the requested direction. Track visited entry, edge role, effective interval and remaining query step to avoid following related terms indefinitely. Preserve alternative supporting paths without counting the same identity twice in a list of distinct entries. For reverse lookup start from the issued binding. Resolve the actual observation or calculation, operands, units, issue and method within the grant. Return visible content and the missing correspondence when a picture alone survives. Never rebuild a citation from today's similar name and value.

For each result distinguish concept, series and variant, publication, table, observation, formula, permitted action and displayed product. Report separately the registration, observed issue, accessibility, supported interpretation and [qualified coverage](13-LLD-SBX-A01-000340-Common-method-coverage.md#lld-sbx-a01-000340r02) actually established. Date each finding. A registered action can be inspected through its [declared ports](../04-Plan-and-value-lifetime/13-LLD-SBX-A01-000220-Action-and-port-resolution.md#lld-sbx-a01-000220r02) without executing it.

### LLD-SBX-A01-000320#R03

For a construction return its required components and controls before reducing the expression. For example take a common additive flow on matching dates in exact millions. Let B contain agriculture A and its remaining industry group, with additional disjoint food F, machinery M and wood W. Require independent classification support for containment and disjointness. For B = 100, F = 30, M = 10 and W = 20 the broad sum is 160. A narrower breakdown requires A too. Compute W + (B − A) only after checking 0 ≤ A ≤ B. At A = 70 this gives 50. At A = 101 reject the breakdown even though the arithmetic still cancels A. A missing A cannot defeat the first sum solely because the second formula needs it. Return both definitions and their distinct limits.

## 3. Report the boundary

### LLD-SBX-A01-000320#R04

**BOUNDED_OPEN.** The catalogue owner may use a scan or an index tied to the same visible edition. Require the same eligible identities and relation evidence under the declared comparison rule. Use the approved ranking, then a stable total order on scoped identity and revision for presentation ties. A presentation tie breaker never resolves economic ambiguity. If a partial index lacks a coverage guarantee, retain the incomplete scope, even for an empty page.

Bind continuation to the edition, permitted population, effective query, order and confirmed extent. Recheck access on each page. On an incompatible change restart the affected search or continue a permitted fixed view. Keep exhaustion, page boundary, unsupported restriction, interruption and unavailable source distinct. Only complete exhaustion can justify no visible match within the agreed scope. Suppress revealing counts, reasons and continuation hints together. Hand over accepted terms, actual candidates, evidence, remaining decisions, required rights, additional work and possible effects. An invitation to inspect evidence starts no contact.

For v reachable typed states and e allowed transitions, traversal costs O(v + e) visits plus term comparisons. Ordering k matches by comparison costs O(k log(k + 2)). Bound relation expansion, storage, elapsed work and returned detail independently. Reopen upon a changed relation, authority, catalogue or ranking definition.

## 4. Distinguishing checks

### LLD-SBX-A01-000320#V01

Publish equal amounts under the same title twice. Preserve the old cell binding, then remove only that binding. The first lookup can identify the old issue. The second can describe the visible figure but cannot choose either issue. A present-day search hit must leave this limit intact.

### LLD-SBX-A01-000320#V02

Place a protected entry ahead of the only visible result. Compare with a catalogue in which it never appeared. Where existence is protected the permitted page, counts, suggestions, reasons and next-page indication must agree, including after a filter change. Change the scope to one match per page with two authorized matches. The first page alone cannot establish uniqueness.
