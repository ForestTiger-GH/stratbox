# LLD-SBX-A01-002390 · Which quantities are equivalent

**One quantity can have two exact presentations and one less precise one.** This proposed [starting decision](../../../02-What/01-Stratbox/01-Statistical-objects/44-Economic-links-between-indicators.md#1-is-this-the-same-quantity) determines what the [connection inquiry](../../../03-How/01-Stratbox/01-Discovery-and-preparation/32-Finding-an-economic-connection.md) can treat as an alias before examining movement.

[Direct dependencies](120-Equivalent-quantities-dependencies.md#lld-sbx-a01-002390) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M05](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m05) · [R03](#lld-sbx-a01-002390r03). Decides which representations refer to one quantity for the requested use.
- Contributes [ARC-SBX-A01-000420#M01](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m01) · [R01](#lld-sbx-a01-002390r01). Selects the permitted catalogue entries for an application reader.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R01](#lld-sbx-a01-002390r01). Supplies the applicable occurrence at the specified time.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-002390r02). Resolves correspondence of the two measurement bases.

## Contents

1. Identify the selected reading.
2. Test the claimed transformation.
3. Preserve differences in evidence.
4. Change the basis but keep the number.

## 1. Identify the selected reading

### LLD-SBX-A01-002390#I01

**FIXED.** The connection owner decides equivalence for a specified economic question on a fixed inventory. Equivalence of the represented quantity, equality of a reported value and permission to substitute a reading are three different findings. Only the first can group representations in discovery.

### LLD-SBX-A01-002390#R01

Take the [permitted inventory](../01-Issue-and-revision-selection/09-LLD-SBX-A01-000320-Visible-catalogue.md#lld-sbx-a01-000320r01), chosen indicator, definition revision, source occurrence or supplied definition, period or observation, geography, population, unit, currency, price and valuation basis, measurement rule, adjustment, issue, information boundary and proposed purpose. Identify whether the selection refers to a particular cell or all positions in a stated domain. Refuse an ambiguous start. For a definition alone, restrict conclusions to proven definition relations.

Build a comparison record per presentation including source precision, conversion evidence, applicable positions and support for identity of origin. Resolve one meaning for each required dimension. A converted earlier release and a current release remain different occurrences even when all printed values coincide.

## 2. Test the claimed transformation

### LLD-SBX-A01-002390#R02

First require the same origin or authoritative correspondence for the selected scope. Then check [actual dates and availability](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02), consistent units and compatible definitions including reset and population rules. For a unit change by a positive exact ratio a/b multiply the signed native quantity by a and divide by b under [exact arithmetic](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02). Carry any interval of source values through the same map with its endpoint inclusions.

Compare both representations on that common basis. For exact data require equality. For rounded reports test a common assignment under both observation rules. Inconsistent constraints indicate a conflict. An intersection alone cannot establish one source. A published rounded derivative with proven origin remains related with explicit loss. It can replace an exact operand only to the extent all required decisions are preserved.

## 3. Preserve differences in evidence

### LLD-SBX-A01-002390#R03

Group by verified underlying identity and applicable scope, retaining each presentation, direction of conversion and precision. For a chain of transformations take the intersection of their domains and compose only supported maps. Reject the asserted equivalence for a position outside any link. If alternative routes disagree about the same exact observation, retain the competing evidence and withhold automatic choice. An approximate numerical match never supplies a transitive link.

When grouping several rounded derivatives verify a single feasible source assignment for all of them. A route through an imprecise intermediate cannot make two disjoint exact endpoints equal.

### LLD-SBX-A01-002390#R04

**BOUNDED_OPEN.** The analyst may display native or common units. The connection owner returns each supported group, separate unresolved candidates, permitted conflicts and uncovered scope. Bound presentations, paths, exact digit growth and evidence. Stop at a bound with incomplete grouping visible. Before reuse check the edition, mapping, reader rights and decision again. A new search or revised source creates a new finding without changing the prior explanation.

## 4. Change the basis but keep the number

### LLD-SBX-A01-002390#V01

An exact 2.4 billion and 2,400 million from one release have the same normalized value. A rounded 2.4 billion compatible with 2,360 million cannot supply an exact 2,400 million operand. Both 2,360 and 2,440 can round to 2.4. They cannot represent the same exact amount.

### LLD-SBX-A01-002390#V02

Hold the printed 2,400 million fixed. Change a monthly flow to a closing stock or change the issuer's coverage from June to July. Neither case establishes identity. An independently supplied display of a second issue may still be read on its own terms.
