# LLD-SBX-A01-000070 · Publisher scope and table qualification

**A source can qualify for a notice, a quotation or a whole table at different times.** This proposed catalogue decision binds a publisher, a permissible entrance and the exact positions needed for one use. It separates [choosing the source](../../../03-How/01-Stratbox/01-Discovery-and-preparation/10-Choosing-a-publisher-and-source.md) from [qualifying its contents](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/01-Qualifying-a-source-table.md).

For example, a table can have both requested regions and both requested dates yet contain only half the expected observations. The request tells the interpreter whether it needs one cell, a comparison or the whole panel.

[Direct dependencies](04-Publisher-and-table-scope-dependencies.md#lld-sbx-a01-000070) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000040#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m01) · [R02](#lld-sbx-a01-000070r02). Qualifies issuer, entrance and supported extent for the requested publication use.
- Contributes [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R03](#lld-sbx-a01-000070r03). Qualifies the actual coordinates and dimensions where the claim extends to table positions.

## Contents

1. Select the credited publisher and active sources.
2. Establish what can be requested.
3. Reconcile positions and missing evidence.
4. Test coverage and a corrected observation.

## 1. Match the mandate

### LLD-SBX-A01-000070#I01

**FIXED.** The publisher catalogue identifies the issuer in its effective capacity. A distributor, translator, address or language does not transfer that role. The applicable source interpreter owns the economic reading. The qualification returned to the caller covers one use, its governing requirements and the material actually examined.

### LLD-SBX-A01-000070#R01

Freeze catalogue revision, effective interval, requested purpose, grants, selection filters and optional explicit entry. Resolve each issuer against its period of responsibility and publication credits. Preserve joint credits and disputed attribution. Use [publisher grouping](../../../02-What/01-Stratbox/02-Publisher-coverage/01-Publishers-and-source-capabilities.md#2-selecting-a-group) independently of subject, language and currency. Use `russia` for Russian publishers and `world` for other national or international publishers under their assigned mandate. An unassigned addition remains outside either named group until assigned.

1. Reject an unknown group before attempting a source action. Enumerate the active permitted population including eligible unassigned entries when no group is specified.
2. Intersect with any selected group and the separate content filters. Resolve an explicit source only in that intersection. An incompatible request stops without acquisition. A known group can be empty.
3. Return only permitted membership and counts. Keep a restricted remainder out of error details. Bind a continuation to the revision, filters, visibility basis, last ordered stable key and purpose. Reject a changed context, repeat of a key or missing coverage. Recheck current rights before exposure.
4. For a saved choice resolve the earlier identity again and compare mandate, purpose and effective membership. Hold a changed selection for a new decision. Never expand a retired individual entry into a whole group.

## 2. Establish usable inputs

### LLD-SBX-A01-000070#R02

Check the [source-specific entrance](../../../02-What/01-Stratbox/02-Publisher-coverage/01-Publishers-and-source-capabilities.md#3-what-each-domain-offers). A Bank of Russia form requires its effective edition, an office count its population and date. A tax register needs its snapshot and population, fiscal material its controlling tables and notes, Rosstat its territory and period convention. For Frank RG require authorized supplied reports or delivery. Record the availability of listing, acquisition, recognition, interpretation, calculation and product eligibility independently. Monitoring a date alone cannot supply an interpreted amount. Require authority at each proposed access, redirection, copy or notice.

Bind selected occurrence, actual encounter, retained representation, use and inspection time. Determine the expected assets **before** reading the returned set. Write the acceptance condition as complete alternatives. For example, accept both table and appendix together, or a separately qualified consolidated edition. With one missing member of each alternative, neither passes. Cross-combination requires proof of a coherent representation. An outage may leave the retained alternative usable. An input switch during examination leaves only version-specific evidence and requires a fresh check for the affected use.

### LLD-SBX-A01-000070#R03

For each required [coordinate](../../../02-What/01-Stratbox/02-Publisher-coverage/04-Qualifying-a-source-table.md#2-what-the-publisher-reported) resolve issue and layout, section role, period, heading path, row identifier, column, footnotes and source tokens. Match the intended observation to possible coordinates, then map each candidate back to its documented meaning. Accept only one established reading, allowing demonstrably equivalent occurrences to share a conclusion while retaining the alternatives. A reused cell or an unexplained duplicate remains unresolved. Preserve unit, scale, precision, sign, population, exclusions, method, period convention and transcription or derivation status.

Build expected keys from the applicable independent roster and permitted exclusions. For each expected key inspect the actual bucket of occurrences. Require a single established reading and check for unexpected keys and required whole-publication controls. Track separately a missing issue, missing row, blank with unknown meaning, unreadable content, inapplicable position, withheld value and confirmed zero. A contradictory status cannot carry a disclosed number. Break the claim of completeness on unknown membership, conflict or unfinished inspection. Re-evaluate the exact use after a changed layout, heading, issue, value or rule.

## 3. Return a bounded finding

### LLD-SBX-A01-000070#R04

Return a full qualification only if every required member and control for the use passes. A known contradiction defeats its dependent claim. With incomplete evidence hold that claim and state the permitted remedy. An independent, expressly accepted narrower claim may still pass. Distinguish that narrower use by its own extent, obligations and effective time. Restrict any diagnostic or result that could recover a protected item by subtraction from an available total and other components. For protected application use require the current combined disclosure decision. Where safety of the combination cannot be established, withhold it.

The result includes evidence references, actual issue, intended use, checked extent, findings, applicable terms, controls and remaining gaps. Never publish or replace an issue here. On interruption resume only findings whose material, controls and rights can be established again. Hand any changed selection to its own calculation and impact decisions.

**BOUNDED_OPEN.** The source specialist may verify a stable position or a remapping under a supported layout. The catalogue can use pages or a complete view with identical effective membership. With ordered keys, sorting n observed and m required positions and merging them takes O((n + m) log(n + m + 2)) key comparisons and O(n + m) entries plus heading, source and control work. Cap the roster and inspected evidence before expansion. At a limit identify the unchecked extent. A new interpretation or grouping rule reopens the corresponding decisions.

## 4. Distinguishing checks

### LLD-SBX-A01-000070#V01

With two active Russian feeds, one international feed and one eligible unassigned source, recover four in an unfiltered selection and three in the two named groups together. Restrict the international feed to the Russian group and require a selection error before contact. Reorder a row with verified headings, then put an unrelated measure at its old address. Only the remapped coordinate passes.

### LLD-SBX-A01-000070#V02

North in April and South in May leave two holes in a two-region, two-month panel. A single qualified North quotation can survive. For a column changed from during May to through May, 12 thousand with a supported common April cumulative of 9 thousand gives a May flow of 3 thousand. Without that support retain the cumulative reading alone. Correct March to 130 with June still at 260. Hold subtraction until the [earlier subtotal evidence](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) covers the revised pair.
