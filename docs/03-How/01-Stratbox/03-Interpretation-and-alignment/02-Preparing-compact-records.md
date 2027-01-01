# Preparing compact records

**Keep the statistical table useful on its own terms. Put a stable qualification once where it applies, and keep changing dimensions attached to their values.** Test the result after sorting, renaming and handing it to a second analyst.

**Target Stratbox procedure.** Start from a [qualified source reading](01-Qualifying-a-source-table.md). Preserve recognizable source tables, harmonise the fields already supported and decide which [downstream route](../01-Discovery-and-preparation/16-Choosing-a-statistical-route.md) the evidence can sustain.

## Contents

1. Choose the family and the unit of observation.
2. Place the context at the right level.
3. Preserve values, states and origin.
4. Harmonise what the evidence supports.
5. Check the report and the integrated route separately.
6. Detach and verify an extract.

## 1. Which table is this?

**A1 · Keep related tables discoverable.** For [CR-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#1-two-tables-one-family) group by publisher and family. Identify the designation, dimensions, frequency, date convention, population, unit of observation and separate issue occurrence. Keep closely related tables together unless access or scale warrants separate storage. Preserve one permitted family lookup in either case.

For the Bank of Russia offices family offer both entries for the same date where available.

| Table | One observation | Meaning of the date |
| --- | --- | --- |
| `OFFICES` | Institution within a territory | Daily capture. Preserve a supplied historical label as such when capture is unproved |
| `OFFICES-REG` | Published territory figure without a bank dimension | Official monthly reference day |

Two bank counts of four and six can sum to the same ten as the monthly figure. Equality cannot identify the monthly publication, prove a stable population or rule out an opening offset by a closure. Keep both readings. Use the monthly series for the official territorial question.

## 2. What belongs in the table?

**A2 · Assign context by scope.** For [CR-04](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#3-where-the-context-belongs) list the useful dimensions and measures. For each qualification establish the smallest scope in which it stays true. Put a family definition with the family, a confirmed issue constant with the file, distinct measure units with their columns and variable attributes with the affected group, row or cell. Check the definition and the actual issue before treating an attribute as constant. A filtered sample is insufficient.

A verified file named `2026-12-31_Balances_RUB_thousands.csv` can carry the closing date, designation, currency and scale. The table can then contain just the following useful fields.

| Branch | Area | Balance |
| --- | --- | ---: |
| 0007 | North | 100 |
| 0008 | North | 120 |
| 0011 | South | 80 |

Keep branch codes as text. The first balance is 100,000 RUB. Area belongs on each row because a reader can move the row independently. Leave run identifiers, processing times, diagnostics, administration and repeated file constants outside the table. Preserve a separately bound account of the particular occurrence and checks where required. A filename can convey meaning within this verified scope. No single naming grammar is required for every family.

## 3. What did this cell assert?

**A3 · Bind the reading.** Under [CR-02](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#2-what-one-observation-says) retain a recoverable connection to the occurrence, coordinate, entity or population, measure and definition, geography, dimensions, actual observation time, quantity kind, sign, state, unit, currency, scale, precision, footnotes and applicable rules. Distinguish report, derivation, estimate and authored forecast. Record conflicts and meaningful multiplicity. Two submissions of one assertion cannot be added as two disjoint contributions.

Under [CR-03](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#2-what-one-observation-says) preserve zero, suppression, inapplicability, no report, unknown blank, failed interpretation and missing position. A zero to the nearest million has nominal value zero at that precision. An unreadable balance has no supported amount. Identify whether a formula, cached display or verified recomputation supplied the reading. On conflict keep competing evidence and hold the unproved assertion.

Check the combination of released figures, gaps and explanations. With a protected component, a total and the remaining parts might disclose it. Restrict the combination or refuse the release under the actual audience's terms.

## 4. How much should be harmonised now?

**A4 · Apply justified transformations early.** For [CR-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#4-how-far-to-harmonise) separate source parsing from interpretation. For each field identify the native reading, proposed common representation, dated rule, applicability, loss of precision or distinctions and intended use. Apply a supported useful transformation while forming records. Preserve the native context or an exact route back. Keep the table recognizable. Record any unfinished matching work outside the analytical rows unless the qualification varies with the observation.

For example, 438 million and 0.438 billion convert to the same nominal level. Retain the native steps and conversion. If one population includes subsidiaries and the other excludes them, the observations remain different. Keep a supported native entry when conversion fails. Reassess the dependent assignments after a changed rule.

## 5. Which result can proceed?

**A5 · Test the destination separately.** For [CR-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#4-how-far-to-harmonise) reopen the confirmed field decisions, including [territory](03-Resolving-territories-and-reporting-rows.md) and [operand correspondences](04-Matching-statistical-operands.md). On the direct records-to-wiki route complete every qualification needed by that report, including controls outside its visible scope. Show coverage and warnings. An unresolved territorial match may block a regional comparison while allowing a quotation of the native entry.

On the [Universe route](../04-Integration-and-calculation/07-Admitting-a-Universe-edition.md) require complete harmonisation of every admitted contribution. Reject unresolved interpretations from the integrated body. Earlier field decisions apply only while their evidence and definitions hold. An integrated edition can still lack the special evidence needed by a particular report.

## 6. Can another analyst use the extract?

**A6 · Rebind after selection or sorting.** For [CR-07](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#5-what-follows-the-extract) identify the parent, selected scope, omissions, transformations, order, applicable context and intended use. On combining the file above with a USD file, preserve the correct currency of every row before sorting. Per-row currency can become necessary in the combined table. Two filenames alone cannot restore the relationship. On renaming a single file transfer essential meaning into a verified name, column or accompanying description. If access prevents that, narrow the offered use or refuse it.

For [CR-08](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/02-Compact-records-and-detached-extracts.md#5-what-follows-the-extract) when source verification is promised, carry the correspondence with each observation or retain an authorized lookup that follows the rearrangement. Take East 4 on line 3, West 6 on line 4 and North 6 on line 7. After alphabetical sorting the required source lines are 3, 7 and 4. The old order points North at West, even though the number and sum still agree. Check identity, occurrence, notes and evidence separately from arithmetic. If the binding was lost, report the exact verification that can no longer be performed.

**FIXED.** Administrative history stays outside useful statistical rows. Every variable qualification must remain attributable through permitted operations.

**BOUNDED_OPEN.** The table author may use a checked name, heading, repeated dimension or bound accompanying context according to its scope. The recipient must be able to recover the same meaning after every advertised transfer. Test mixed currencies, leading zeros and two identical amounts in different territories.
