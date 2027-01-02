# LLD-SBX-A01-000100 · Territory identity and disjoint coverage

**A place identifier does not specify which observations a row includes.** The proposed mapping contract returns a territorial identity, an attribution role and an explicit coverage decision. A match on one of those axes leaves the others to be checked.

Apply the [territory requirements](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#1-from-a-label-to-a-subject) and [row interpretation procedure](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/03-Resolving-territories-and-reporting-rows.md) before using an inclusive parent, an excluded remainder or a component. An unresolved row can remain a native reading.

[Direct dependencies](04-Territory-and-perimeter-dependencies.md#lld-sbx-a01-000100) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R02](#lld-sbx-a01-000100r02). Resolves dated identity, attribution and disjoint population for each territorial row.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R03](#lld-sbx-a01-000100r03). Enforces the common perimeter before accepting an additive comparison across rows.

## Contents

1. Resolve the place under the applicable rule.
2. Recover row membership and prove an additive partition.
3. Compare dates and verify an altered extract.

## 1. Identify the place

### LLD-SBX-A01-000100#I01

**FIXED.** The statistical position owner interprets the row within its publisher, table role, question and reference period. A reference supplies dated correspondence. Neither an expected count of territories nor a familiar shortened name can grant a match. Keep the original assertion even when a proposed mapping is rejected.

### LLD-SBX-A01-000100#R01

Freeze publisher, collection, issue, layout, sheet or section, row, enclosing labels, full native designation, code as text, code system, notes, measure, geography role and relevant date. Keep the reference edition, authority, covered source and effective interval with the selection. Test applicability to the actual question. A rule for residence cannot supply a servicing-location assignment.

Derive eligible subjects for each supplied identifier independently under its applicable reference. Retain leading zeros, administrative distinctions and exclusion clauses. Spelling normalization can propose a candidate. Confirmation requires an authorized code, name or alias in context. If contemporaneous authoritative evidence disagrees, return conflict. If a necessary date, role or rule is missing, return unproved. Otherwise intersect the supported candidate sets. One survivor identifies a subject. Several leave alternatives. A known code alone can suffice where the name is absent and that code system, date and source uniquely identify the subject. An unrecognized available identifier still needs disposition.

Keep Moscow city and Moscow Oblast distinct. An unqualified Altai label can leave two alternatives. Do not select the first row returned. A supplied exercise mapping stays local to that exercise.

## 2. Establish what the row covers

### LLD-SBX-A01-000100#R02

Classify country, district, constituent territory, inclusive parent, remainder after named exclusions, component, other group or unassigned from the [actual reporting perimeter](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/06-Territorial-identity-and-reporting-perimeters.md#2-a-territory-with-two-totals). Preserve multiple legitimate roles on distinct assertions. Use the source hierarchy, applicable notes and dated boundaries to enumerate the smallest mutually exclusive units justified for this question. If the role is known but the covered set cannot be recovered, leave coverage unproved.

For an inclusive parent P and documented excluded components E, the remainder covers P less their union. Require all exclusions to belong to P and identify any overlap within E before treating excluded components as separate addends. Check whether Arkhangelsk includes Nenets, and whether Tyumen includes Khanty-Mansi and Yamalo-Nenets, independently on each applicable sheet and date. A correct interpretation on one sheet cannot settle another.

### LLD-SBX-A01-000100#R03

For an additive question establish target set T independently of the available rows. Resolve the intended exclusions first. For each selected contributor enumerate its covered identifiers once, rejecting an unresolved or contradictory list. Count occurrences per identifier across those contributors. Accept the partition exactly when each target unit occurs once, no outside unit occurs and every contributor has the required meaning and usable value. A zero amount still occupies its unit. On failure retain the overlap, uncovered, outside or unassigned extent and withhold the claimed total. Keep a publisher's independent total separately qualified.

With n source rows and k enumerated memberships, sorting membership and target identifiers and comparing consecutive groups takes O((k + |T|) log(k + |T| + 2)) key comparisons plus the row qualification work. Stop on exhausted scope or inspection allowance. A partial set cannot certify a partition. A verified representation of identical membership sets may replace expansion where it proves the same counts.

## 3. Preserve the interpretation

### LLD-SBX-A01-000100#R04

**BOUNDED_OPEN.** Where the requested meaning permits, the analyst may select dated native perimeters or a constant-area reconstruction. For a constant area require exact coverage on both sides, the same geography role and a positive correspondence through every split or transfer. Weights without exact support establish only a separately identified estimate. Carry the original description, subject, role, period, membership and evidence binding through sorting or abbreviation. On interruption resume under the same evidence and rights or rematch the affected rows. A new mapping opens review even when the displayed value survives.

### LLD-SBX-A01-000100#V01

Let P cover three disjoint groups with 23, 12 and 5 sites. The remainder and both components give 40. Taking P as well would give 80 and multiplicity two at every unit. A separate source total of 41 leaves a discrepancy of one, with no identified missing site. If the last component is restricted, exposing 40 alongside 23 and 12 reveals 5. Hold the unsafe combination even on a correct partition.

### LLD-SBX-A01-000100#V02

Give two rows the same short caption, one inclusive and one excluding a component. Reverse their order. The recovered memberships must follow row identity. Omit the qualifying note on export and require the affected comparison to become unproved. Change only the mapping date across a split and require fresh coverage proof.
