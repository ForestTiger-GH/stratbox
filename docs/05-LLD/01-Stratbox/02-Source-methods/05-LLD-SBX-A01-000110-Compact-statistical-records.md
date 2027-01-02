# LLD-SBX-A01-000110 · Compact statistical records

**Keep a statistical table compact without making its interpretation depend on row order.** A verified filename can identify a common date, currency and scale. The moment two currencies are mixed, each amount must still lead to its own currency.

This proposed contract implements the [records requirements](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#1-two-tables-one-family) and [preparation procedure](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/02-Preparing-compact-records.md). It works for a single in-memory table and for a retained, detachable issue. A calculation log is outside the analytical table.

[Direct dependencies](06-Compact-statistical-records-dependencies.md#lld-sbx-a01-000110) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000020#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m02) · [R01](#lld-sbx-a01-000110r01). Determines the observation key, common descriptors and row-varying dimensions. Rejects a compact form that loses a required distinction.
- Contributes [ARC-SBX-A01-000190#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m01) · [R03](#lld-sbx-a01-000110r03). Checks the remaining harmonisation obligations when a compact table is offered for integration.

## Contents

1. Identify the observation and the related tables.
2. Place the context and preserve value states.
3. Determine what can already be harmonised.
4. Verify the detached table after sorting and merging.

## 1. Identify the assertion

### LLD-SBX-A01-000110#I01

**FIXED.** The statistical position owner preserves the meaning and usable evidence of every released assertion through every supported transformation. The publisher and family identify a shared lookup. The table designation, grain, frequency, date convention, population, measure definitions and issue distinguish its members. A single directory may contain related tables. If access or size requires separation, retain the permitted family lookup.

### LLD-SBX-A01-000110#R01

For each table define the key of one observation before parsing data rows. Preserve code fields as text. For an office family, OFFICES can identify an institution in a territory at a daily capture. OFFICES-REG identifies the published regional reading without a bank dimension at its official monthly date. A historical label with no verified capture stays a label. Keep these tables distinct even if two institutions with four and six sites yield exactly the published ten.

Maintain two identities. An assertion identifies economic subject, measure and definition, actual time, geography and role, population, dimensions, unit and nature of the value. Support identifies the source occurrence, coordinate, representation, applicable notes, rule edition and qualification. Repeated evidence for one assertion is not a second disjoint contribution. Distinct supported readings can remain as rival editions. Never remove a duplicate on amount alone.

## 2. Assign context once

### LLD-SBX-A01-000110#R02

Parse the native positions and tokens first. For each qualification establish its scope from the table definition **and** actual applicable population. A filtered sample cannot prove an issue constant. Use the following lossless allocation.

| Condition | Place for the information |
| --- | --- |
| The definition holds across the family | Family definition available to the reader |
| One value holds throughout this issue | Verified designation, filename or bound issue description |
| It differs by measure | Column heading or keyed column description |
| It varies within a column | Actual statistical dimension, group with recoverable membership, row or cell |
| It concerns an execution, error investigation or administrative record | Separate evidence where required, outside the analytical rows |

For each cell recover exactly one applicable value from these scopes for each required attribute. Require agreement where scopes overlap. A narrower qualifier that genuinely changes an attribute invalidates a broader claim that it was constant. Resolve before reuse. A row meant to travel independently must carry its own varying dimensions. Do not copy common units, issue dates, identifiers of processing runs or diagnostics down every row.

Keep zero, withheld, inapplicable, unreported, unspecified blank, failed interpretation and absent position distinct. Preserve a reported decimal's sign, native scale and precision. A zero rounded to a million need not be an exact zero. A missing state never supplies a number. Hold conflicting evidence, including a cached result inconsistent with a verified calculation. Record whether the reading came from a formula, displayed cache, reported amount, estimate or derivation.

## 3. Harmonise by supported field

### LLD-SBX-A01-000110#R03

For each field bind the native interpretation, proposed common representation, dated correspondence, authorized purpose, precision consequences and reversibility evidence. Apply a supported useful transformation while forming the record. Keep the native context or a verified route to it. On failure keep a qualified native field if possible and mark its unresolved uses outside the repeated data. An observation-specific qualification must still travel with the affected value.

Take 438 million and 0.438 billion. Both convert exactly to 438000000 base units. Retain the native steps. If one population includes subsidiaries and the other excludes them, equal converted values cannot justify merging. Require the [actual territorial perimeter](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) and the relevant correspondence for any territorial assertion.

Decide the destination independently. On a direct report require only the [required report qualifications](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#4-how-far-to-harmonise), including any necessary checks outside its display. A native quotation can stand when a geographic comparison cannot. At Universe admission require every admitted contribution fully harmonised and verified against the target definition. Exclude unresolved candidates and reassess completeness. An integrated edition also needs the report's own controls when used for that report.

## 4. Detach and verify

### LLD-SBX-A01-000110#R04

**BOUNDED_OPEN.** The table author may use any placement in R02 that allows the recipient to recover the full advertised meaning. Before a filter, merge, rename or reorder bind the selected parent and scope, omission account, transformations and evidence to the individual assertions. Carry the binding with the row or use a recoverable external correspondence. If two rows cannot be distinguished under their output keys, require a retained distinct association or narrow the verification claim. Positional lookup from the unsorted parent is insufficient.

After transformation independently decode the output with only the promised recipient context. Compare each required attribute, state, occurrence, note and supported coordinate to its selected parent with the declared changes. Require exact multiplicities, no invented rows and recovery of every required qualification. Loss of a name carrying essential context requires a new verified name or transfer into the data or accompanying description. Restrict a disclosure that would expose a protected component. Return a narrower finding or withhold the use on a missing binding. No candidate becomes a released file here.

For n cells and a applicable attributes a full recovery takes n × a attribute checks plus correspondence work. An ordered merge of already sorted parent and child keys needs one pass after sorting, preserving duplicates. Stop at an incomplete inspection or changed source version and retain only supported findings. Do not mark an unexamined export verified. Resume against the same selection and permissions.

### LLD-SBX-A01-000110#V01

In `2026-12-31_Balances_RUB_thousands.csv` branch 0007, area North, balance 100 represents 100000 RUB under the verified convention. Merge with a USD file and sort by area. Currency must now follow each reading or a recoverable group. Drop the association and require failure even if all amounts are unchanged. Branch 0007 must still be text.

### LLD-SBX-A01-000110#V02

Take East 4 at line 3, West 6 at line 4 and North 6 at line 7. After alphabetical sorting the required source lines are 3, 7, 4. A mapping of 3, 4, 7 passes the value and total checks but swaps both sixes. Reject the verification claim. Change a rule underlying an earlier mapping and require reassessment of the dependent uses.
