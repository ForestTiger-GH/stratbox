# Independent typed data stages

See [Build, verify and deliver a data selection](operation-transitions.md) for goal planning, result roles, model snapshots, transient files and ZIP delivery.

The standard route is a graph of available actions. Values flow through explicit
ports; the file extension or the position of a function in a script does not
establish the data's processing role.

Physical evidence, source interpretation, integration, calculation, presentation
and external retention remain separate responsibilities. Existing suitable
values permit entry at the corresponding stage.

## Stage ownership and replay

Three independent labels describe a declaration and its values:

| Label | Meaning | Owner and consumer |
| --- | --- | --- |
| Action stage | The function performed, such as `acquire`, `decode`, `validate`, `calculate`, `render` or `retain`. | Authored once in `ActionDefinition.action_stage`; validated against `actions.model.stages.ACTION_STAGES`; retained in bound commands, prepared scopes and execution facts. |
| Data stage | The role of one output, such as `original`, `physical`, `observations`, `representation` or `retained`. | Authored in `ActionDefinition.data_stages`; keys must name outputs and values must belong to the shared processing vocabulary. Selected scopes retain only selected outputs. |
| Action family | The functional namespace, such as workbook, material or observations. | The action identity and catalog organization; it does not determine either stage. |

`actions.route.stages.STAGES` is derived from the standard command definitions.
There is no independently maintained table that can disagree with an authored
command. Composite actions may leave their functional stage unspecified.

The accepted-output fact carries the bound output's `data_stage`. Source-state
replay uses this recorded value, including stages on custom actions. It never
infers historical stages from the currently installed standard catalog. An old
or external fact without a data stage remains unclassified. This preserves the
meaning recorded by the actual selected snapshot and prevents an updated catalog
from silently reinterpreting a previous run.

For accepted-value facts eligible for source-state projection, producer
authority is recorded separately from `data_stage`, using the bound
`LogicalOutputPolicy` and `output_authority_epoch=1`. A stage label describes the
output's role; authority records the qualified acquisition, identification,
inspection, validation or retention established by its actual producer. Equal
content and an asserted stage cannot promote an unqualified output. Replay
validates these fields before committing the projection cursor.

## Contents

1. Material — requests, acquisition and physical decoding.
2. Meaning — typed source and integrated observations.
3. Numbers — individual histories, tables and coupled models.
4. Products — prepared views, encoded bytes and explicit effects.

## 1. Material and physical evidence

| Input | Action | Result |
| --- | --- | --- |
| Locator and issue query | `command.request.prepare` | RequestSpec. |
| RequestSpec | `command.material.fetch` | Bounded in-memory Material and acquisition evidence. |
| RequestSpec and destination | `command.material.receive` | Streamed immutable reference, acquisition evidence and a write receipt. |
| File location | `command.material.list` or `material.read` | Bounded inventory or exact Material. |
| Material | Archive/workbook/document/JSON/CSV/DBF action | Bounded physical evidence. |
| Historical document | `command.document.convert` | Converted material with original/conversion evidence. |
| Physical evidence | `command.publication.transcribe` | Readable publication and explicit coverage. |

Acquired bytes and source attribution are distinct. Several logical series can
use one physical asset. Compatible decoding can therefore be shared independently
of the selected interpretation. A conversion retains the identity of both its
input and output. Streaming reception writes bounded chunks into private staging
and commits only exact verified content. A later explicit `material.read` opens
that reference for decoding; receiving a large original does not load its body
into the result owner.

`command.archive.inspect` records the full member inventory before materializing
individual members. Form 1-YUR uses that inventory to identify the reviewed
Part I workbook, extracts only that member and keeps the original archive
identity. The resulting evidence distinguishes selected member verification
from verification of all member bodies.

For XLSX and XLSM, workbook attestation v1 records decoded values, coordinates,
worksheet extents, merged ranges, formula expressions and source number
lexemes. XLS preserves decoded values, coordinates and merge ranges. XLSB
preserves decoded values and coordinates. `workbook_read_profile=exact_source`
requires the OOXML properties, and historical evidence without a marker keeps
its original identity and assurance. For KEP2, `workbook_sheet_scope=method`
adds v2 attestation for the selected sheets. The reader admits the whole OOXML
package before materializing the contents sheet and the sheets required by the
reviewed indicators. The resulting evidence retains the original SHA-256, full
inventory, original sheet indices and the selection rule.

JSON admits bounded carrier bytes, incrementally decodes and accounts the text,
and then builds a bounded tree with exact numeric lexemes. DOCX checks package
parts before creating the document tree and accounts retained blocks, rows and
text. PDF bounds the pages and retained text and checks cancellation before and
after each extraction. The PDF library allocates during the individual page
call.

## 2. Source meaning and integration

`command.table.extract` selects physical tables. `command.table.interpret`
produces source-local observations. `command.observations.validate` assesses
rules and coverage. `command.observations.align` applies admitted identifiers,
units and semantic mappings to produce integrated data.

Grain, period kind, stock/flow/index meaning, units, scale, perimeter, raw tokens
and value status accompany the values. A published dash, withheld value and exact
zero remain different. National/district aggregates are not implicitly summed
with their constituents.

## 3. Numerical actions

A typed dataset query can feed `command.timeseries.prepare` directly. A single
history is identified by numerical coordinates and does not require a separate
publisher-Series registry entry. Whole-table application partitions compatible
histories at a declared grain and reports each unit's outcome under bounded
execution.

Coupled models receive complete model inputs. SORS can operate on one reporting
date while relating many regions and industries. A narrow output projection
preserves the full necessary constraint system.

`calculate.change` compares periods of one compatible measure. `calculate.formula`
evaluates explicitly related inputs, including different measures on one date.
Ratios, accumulated-flow conversion and index transformations retain their
separate semantic requirements.

Default history coordinates retain currency, bank, portfolio, activity, legal
kind, demographic axes and value basis alongside the usual metric, subject,
unit and frequency. Accumulated flows are differenced within each compatible
history. Ratios and formulas reject incompatible operand coordinates, including
when the caller supplies a coarser join. A domain method owns any scientifically
justified transformation across those semantic boundaries.

Seasonal-adjustment estimation requires a compatible provider and explicit
treatment. Independent estimates for all table rows establish unit coverage,
not additive coherence. Indirect aggregation or reconciliation needs its own
admitted component/constraint policy.

## 4. Products and effects

`view.prepare` selects analytical content; `product.render` encodes it. An
accepted dataset feeds `dataset.ingest` directly. Encoded material feeds
`artifact.commit`. Encoded bytes are not a dataset-ingestion input.

A release checks actual member lineage and immutable retention before publishing
its manifest/current pointer. A confirmed write, uncertain write and accepted
in-memory value have different outcomes. Notifications consume retained journal
facts rather than being called inside the source methods.

Physical access belongs to `core.materials`, processing assessment to
`core.processing`, artifact/release publication to `core.publication` and exact
mutation receipts to `core.effects`. The standard commands call these owners
through the same admitted execution path.
