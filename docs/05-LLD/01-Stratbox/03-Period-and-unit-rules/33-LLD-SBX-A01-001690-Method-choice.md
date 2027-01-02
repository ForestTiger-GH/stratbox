# LLD-SBX-A01-001690 · Standard calculation and effective question

**A calculation can be meaningful, specified and still unavailable for this release.** This proposed [standard calculation entry](../../../02-What/01-Stratbox/03-Operation-contracts/17-Choosing-a-standard-calculation.md#1-what-can-i-ask-for) binds the [actual question](../../../03-How/01-Stratbox/01-Discovery-and-preparation/28-Selecting-a-standard-calculation.md) before selecting data or promising a result.

[Direct dependencies](34-Method-choice-dependencies.md#lld-sbx-a01-001690) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001690r02). Adjudicates economic applicability of a named method on the actual inputs.
- Contributes [ARC-SBX-A01-000230#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m01) · [R01](#lld-sbx-a01-001690r01). Finds a measure, calculation or related prerequisite within the visible catalogue.
- Contributes [ARC-SBX-A01-000010#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m01) · [R01](#lld-sbx-a01-001690r01). Resolves the offered operation and its actual contract.
- Contributes [ARC-SBX-A01-000010#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m02) · [R03](#lld-sbx-a01-001690r03). Binds defaults and the actual meaning selected by the caller.
- Contributes [ARC-SBX-A01-000240#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000240m01) · [R04](#lld-sbx-a01-001690r04). Checks the active operation and context of an adapted call.

## Contents

1. Enter from a measure or a method.
2. Resolve a particular definition.
3. Identify the effective comparison.
4. Distinguish readiness from a result.

## 1. Find the operation

### LLD-SBX-A01-001690#I01

**FIXED.** The comparison evaluator owns economic applicability. The request boundary owns the terms being submitted. The catalogue exposes the definitions available to this reader. Discovery has no publication or execution effect.

### LLD-SBX-A01-001690#R01

For a measure entry bind identity, quantity kind, domain, classification, dimensions and requested periods in the [current search scope](../01-Issue-and-revision-selection/09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r01). Follow declared method associations in that scope. For a method entry bind its revision first and expand the named input and control roles under the [operation contract](../04-Plan-and-value-lifetime/13-LLD-SBX-A01-000220-Action-and-port-resolution.md#lld-sbx-a01-000220r02). Match supplied observations or proposed selections to those roles. Require the same definition and effective terms in either direction. A search match alone confers no eligibility.

For flows offer total, increment, previous interval and corresponding period a year earlier subject to additivity and coverage. For stocks offer closing observation, net movement and eligible growth. For rates and shares expose points, spreads and appropriate averages subject to their denominators, conventions and weights. Show the decisive missing prerequisite for a requested alternative within disclosure rights. A frequency of use cannot authorize summing rates.

## 2. Bind one calculation

### LLD-SBX-A01-001690#R02

For each candidate resolve name, stable identity, effective revision, economic meaning, input roles and types, allowed units, applicable periods, sign domain, formula and ordering, output interpretation, controls, exclusions, evidence, uncertainty and approximation terms. Compare the shared definition with applicable source conditions. A narrower source requirement still applies. Hold a material conflict until the governing authority resolves it. An authored formula matching a standard expression has its own identity, applicability and change history.

Keep three distinct findings. The question is economically meaningful when its roles and domain support the requested interpretation. A supported definition requires an applicable admitted operation. Local readiness also requires the actual inputs, controls, implementation capability, rights and feasible resource terms. Distinguish a definite barrier from unassessed readiness. A service may execute a calculation inquiry whose answer is a qualified gap.

## 3. Resolve the requested sense

### LLD-SBX-A01-001690#R03

Record the selected series and roles in order, method revision, units, [calendar](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r01), horizon, population, perimeter, valuation, adjustments, sign convention, precision, absence and conflict treatments, actual issue selection terms and cutoff. Make every consequential default and its source visible. Distinguish monthly activity, cumulative amount and published comparison. Apply the [ambiguity decision](../01-Issue-and-revision-selection/11-LLD-SBX-A01-000330-Question-resolution.md#lld-sbx-a01-000330r04) to materially different readings. Use a single authorized interpretation or retain the choice and its implications for the caller. Missing evidence for one reading cannot choose the other.

## 4. Preserve the entry

### LLD-SBX-A01-001690#R04

**BOUNDED_OPEN.** Use direct supplied inputs, a separately qualified selection or the same effective calculation through a supported SDK, notebook or application. For an SDK or notebook verify the [actual loaded operation](../04-Plan-and-value-lifetime/09-LLD-SBX-A01-000180-Notebook-custody.md#lld-sbx-a01-000180r01). Preserve the [effective request](../04-Plan-and-value-lifetime/05-LLD-SBX-A01-000140-Analytical-invocation.md#lld-sbx-a01-000140r01) across representation changes. Direct arithmetic needs no implicit workspace or live data acquisition. A named edition still requires its own access and selection.

Bound the search, role expansion and candidate inspections. Return the qualified alternatives, unresolved search extent, selected effective definition where determined and outstanding decisions. No claim of uniqueness from a truncated search. Reassess after definition, role, source, information or capability change.

### LLD-SBX-A01-001690#V01

With cumulative 100, 140 and 178 the later monthly flow changes by −5% against the previous flow. The cumulative amount rises by 190/7 percent against the earlier cumulative. Three available numbers do not select either meaning of November growth.

### LLD-SBX-A01-001690#V02

A stock and a flow both carry 120 million. Only the latter can support turnover by addition over disjoint months. Remove one required month. Keep the definition and the separate readiness obstacle. A notebook showing an earlier successful result does not establish a current invocation.
