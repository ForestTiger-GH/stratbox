# LLD-SBX-A01-000120 · Admissible statistical routes

**A direct report from qualified records is a valid route.** Keeping the original, checking a rendition, integrating observations and delivering a workbook are independently testable requirements. The proposed route decision accepts only the combinations needed and allowed for the actual order.

Use the [statistical position contract](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/01-Statistical-positions-and-permitted-routes.md#1-what-the-reader-has) and [route procedure](../../../03-How/01-Stratbox/01-Discovery-and-preparation/16-Choosing-a-statistical-route.md). Classify data by the assertion they support. Do not infer the role from a filename or the number of directories crossed.

[Direct dependencies](02-Statistical-route-admission-dependencies.md#lld-sbx-a01-000120) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000020#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m01) · [R01](#lld-sbx-a01-000120r01). Decides whether the proposed material route preserves required meaning and evidence, including same-stage changes.
- Contributes [ARC-SBX-A01-000010#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000010m02) · [R02](#lld-sbx-a01-000120r02). Binds each intended role and required result at preparation.
- Contributes [ARC-SBX-A01-000160#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000160m02) · [R04](#lld-sbx-a01-000120r04). Selects among the permitted alternatives for composed work only.

## Contents

1. Decide which transitions are legal.
2. Check the named contributions and their lifetimes.
3. Distinguish an independent save from required readback.
4. Exercise shortened and forbidden paths.

## 1. Check every step

### LLD-SBX-A01-000120#I01

**FIXED.** The statistical position owner decides whether each consumption and production is meaningful. The request boundary decides whether that sequence can meet the order. The execution owner separately admits work and effects. Passing the route test alone neither executes nor authorizes a step.

### LLD-SBX-A01-000120#R01

For each operation identify the input, produced assertion, actual source of that assertion, applicable method and direct destination. Expand any single-call shortcut into logical transformations, including transient results. For every statistical input to a statistical output use the following matrix. An entry lists the complete allowed set for that input.

| Starting position | Permitted direct statistical outputs |
| --- | --- |
| external | originals, readables, records |
| originals | originals, readables, records |
| readables | readables, records |
| records | records, universe, wiki |
| universe | universe, wiki |
| wiki | wiki |

The external position describes an outside input. Discovery of another locator has no internal statistical output. Taking an existing object outside is a delivery. An edited workbook supplied back is a new external occurrence related to the earlier product. Preserve that relation. A same-position transformation must retain the position's guarantees and establish any changed assertion. An operation within Universe still needs full qualification of its result.

Treat `_registry` and supplied dated references as controls for interpretation. They cannot satisfy a statistical operand. A flow entering from outside, an original or a rendition needs a [qualified records stage](../02-Source-methods/05-LLD-SBX-A01-000110-Compact-statistical-records.md#lld-sbx-a01-000110r03) before a statistical wiki or Universe result. No requirement to write a file follows from this stage alone. No additional results position exists.

## 2. Check the requested obligations

### LLD-SBX-A01-000120#R02

Bind each named input and output to its kind, admissible position, use, scope, cardinality, acceptable alternatives, dependencies, checks and required lifetime. Test the [role](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/01-Statistical-positions-and-permitted-routes.md#3-what-each-port-contributes) in the specific order.

- A primary contribution answers the request.
- An intermediate supplies a necessary calculation or interpretation.
- A supporting contribution supplies a definition, mapping or other required context.
- Evidence establishes the promised result or check.
- A diagnostic states a limitation and never supplies an absent operand.

For each required group validate a complete allowed alternative. Every member must satisfy its own role, identity, lifetime and permission. An optional output that fails cannot displace or stand in for a required member. Reject missing or ambiguous bindings and undeclared transformations before execution. Retained evidence can reuse an earlier answer only where source occurrence, method, selection, controls, authorization, scope and required process all permit it. An explicit fresh calculation cannot be satisfied by an earlier value.

### LLD-SBX-A01-000120#R03

Record the outcome required for each value independently as transient return, retained object or delivery, with the corresponding custody and term. A table can be primary in one order and intermediate in another. A package requiring a retained register and an in-session table can survive a failed optional table save. If the retained table is also required, the same history fails the package.

For [preservation](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/01-Statistical-positions-and-permitted-routes.md#6-when-the-saved-original-must-be-read) require confirmed retention of the selected occurrence and material. A parallel rendition can use the same fixed input. For readback additionally require a causal chain from that retained object to actual reading and then the rendition. A second retrieval at the same address supplies no such chain. Refuse an obligatory prohibited write before starting the combination. If the caller permits an independent narrower request, bind it separately. A lost save response leaves the retention obligation unresolved pending inquiry. Never silently repeat the save.

## 3. Bound alternatives

### LLD-SBX-A01-000120#R04

**BOUNDED_OPEN.** Where the order permits alternative interpretation paths, the caller can require a particular one or the planner can select a feasible one within the reviewed set. With a fixed plan, inspect every contribution and transformation once plus the declared group membership tests. Reject unbounded self-repetition. A bounded repeated operation must still meet the same conditions at every occurrence. On resource exhaustion return the unexamined extent. Resume only on the same input and controls with current authority.

### LLD-SBX-A01-000120#V01

From a new external issue choose direct interpretation, interpretation of a saved original, interpretation of a direct rendition, or interpretation of a rendition made from the saved original. From qualified records take either the direct wiki path or Universe then wiki. These eight simple paths exclude repetition and branches. Require a reviewed rendition and integrated edition. Two survive. Require readback of a saved original to make that rendition. Only one survives.

### LLD-SBX-A01-000120#V02

Challenge a direct readables-to-wiki edge, a reverse wiki-to-records edit and a diagnostic offered as a missing amount. Reject all three. Test an eligible wiki-to-wiki presentation change. Keep the same supported assertion and check the new representation. A new measurement embedded in that edit requires a new input path.
