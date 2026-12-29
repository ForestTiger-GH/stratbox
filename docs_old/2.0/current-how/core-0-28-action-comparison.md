# Wave I — complete action inventory and authored graph comparison

**Result:** all 105 standard action IDs and kinds are retained. All 37 authored composite graphs, including nested bodies and every declared obligation, compare equal after the documented structural rename. All 105 acceptance contracts and all 68 command execution contracts are preserved. The 17 recipe entry functions remain present under their local action owners. The 11 changed passports and three added declared entrances correspond to existing conditional recipe behavior. No unexplained inventory or authored-graph change was found.

This report is static migration evidence for W14. [Core 0.28 qualification](core-0-28-qualification.md) records runtime qualification and the complete test result.

The revision IDs in this comparison identify the original local measurements. The qualification report's published-source table maps them to GitHub commits with exactly the same complete Git trees.

## Scope and comparison method

- Baseline revision: `29ba9aecba1a5a7e0328e6102fdfb86823cabecb`; catalog snapshot `baseline_actions.json`; SHA-256 `2176dbdd50d167a33e01f8200b86366abb40ee7a5020600088f10b64b1cdb8b3`.
- Compared working-tree catalog: `current_actions_inventory.json`; SHA-256 `8d59c27a1cb5da27d861b8481c0c05f92143d6047583e9ed26005986a45d5026`. The declarations were captured at `17eb5001446399e437bca7b5d11ba8f82025a85b`. The later compact diagnostic-identity change in `6554a5fb` leaves the compared action fields unchanged.
- Complete machine-readable detail is in the `action_structure` section of [qualification evidence](core-0-28-evidence.json): 105 inventory rows, 37 composite rows, all exact port deltas, three entrance classifications, 17 recipe relocations and normalized body digests.

The graph comparison renames `capability_id` to `action_id`, supplies empty defaults for the two new `DispatchCall` metadata mappings and accounts for shared semantic-class owner relocation in passive type descriptors. It preserves step order, action targets, inputs, output references, call parameters, nested `RepeatUntil` bodies and all checks, effects and completion obligations. Shared class qualified names are unique within each compared descriptor inventory; their old/new owner paths are recorded in JSON.

Normalized JSON digests are comparison evidence. They do not represent runtime plan seals, and no old/new plan-seal equality is asserted.

## Complete inventory totals

| Kind | Baseline | Wave I | Added | Removed | Kind changes |
|---|---:|---:|---:|---:|---:|
| command | 68 | 68 | 0 | 0 | 0 |
| operation | 32 | 32 | 0 | 0 | 0 |
| scenario | 3 | 3 | 0 | 0 | 0 |
| cascade | 2 | 2 | 0 | 0 | 0 |
| **Total** | **105** | **105** | **0** | **0** | **0** |

The 68 commands also retain their method, effects, required/optional providers, resources, reuse policy and specification requirement. Their input/output contracts are equal after semantic-owner relocation. New typed parameter and error metadata are intentional contract additions.

## All 37 authored composite graphs

Every row has an equal authored body and equal acceptance contract. Node counts include nested bodies. “Recipe” means the same recipe-backed action now points to its local owner. Zero base nodes indicate that the recipe authors the executable graph. Passport codes are explained in the next section.

| Action ID | Nodes | Preserved obligations | Recipe | Passport | Added entrances |
|---|---:|---|---|---|---|
| `cascade.analysis.release` | 2 | complete: publish | Local | P01 | None |
| `cascade.sources.refresh` | 1 | None | Local | P02 | None |
| `operation.archive.publish` | 2 | effect: save | Local | P03 | None |
| `operation.calculate.change` | 1 | None | None | Unchanged | None |
| `operation.calculate.flow` | 1 | None | None | Unchanged | None |
| `operation.calculate.formula` | 1 | None | None | Unchanged | None |
| `operation.calculate.index` | 1 | None | None | Unchanged | None |
| `operation.calculate.ratio` | 1 | None | None | Unchanged | None |
| `operation.calculation.apply_table` | 2 | None | None | Unchanged | None |
| `operation.constraints.restore` | 15 | check: feasible, certify | None | Unchanged | None |
| `operation.dataset.ingest` | 1 | effect: write | None | Unchanged | None |
| `operation.dataset.retain` | 2 | effect: save | None | Unchanged | None |
| `operation.dbf.export_csv` | 4 | effect: csv, evidence | None | Unchanged | None |
| `operation.material.acquire` | 3 | None | Local | P04 | None |
| `operation.material.acquire_file` | 2 | None | Local | Unchanged | None |
| `operation.material.acquire_http` | 3 | None | Local | P05 | None |
| `operation.material.receive` | 4 | check: identify; effect: receive | Local | P06 | None |
| `operation.observations.align` | 1 | None | None | Unchanged | None |
| `operation.observations.history` | 3 | check: validate | Local | Unchanged | None |
| `operation.observations.merge` | 1 | None | None | Unchanged | None |
| `operation.observations.validate` | 1 | check: validate | None | Unchanged | None |
| `operation.product.publish` | 3 | effect: save | Local | P07 | `product` |
| `operation.release.publish` | 2 | effect: publish | None | Unchanged | None |
| `operation.series.acquire` | 0 | None | Local | Unchanged | None |
| `operation.series.extract_any` | 0 | None | Local | Unchanged | None |
| `operation.series.extract_archive` | 0 | None | Local | Unchanged | None |
| `operation.series.extract_document` | 4 | check: validate | Local | Unchanged | None |
| `operation.series.extract_structured` | 0 | None | Local | P08 | `physical`, `tables` |
| `operation.series.extract_structured.csv` | 4 | check: validate | None | Unchanged | None |
| `operation.series.extract_structured.dbf` | 4 | check: validate | None | Unchanged | None |
| `operation.series.extract_structured.json` | 4 | check: validate | None | Unchanged | None |
| `operation.series.extract_workbook` | 4 | check: validate | None | Unchanged | None |
| `operation.source.check` | 5 | None | Local | P09 | None |
| `operation.timeseries.adjust` | 3 | check: validate, diagnose | None | Unchanged | None |
| `scenario.analysis.prepare` | 1 | None | Local | P10 | None |
| `scenario.release.publish` | 1 | complete: release | None | Unchanged | None |
| `scenario.series.refresh` | 1 | None | Local | P11 | None |

## Conditional passport changes — all 11 classified

All added ports are optional in the authoring envelope. No input port, output port or declared entrance was removed. The source references below identify pre-existing recipe behavior and, where relevant, the current declaration that exposes it.

### P01 — `cascade.analysis.release`

Expose the release_members override already consumed by the baseline cascade recipe.

- Added inputs: `release_members`.
- Added outputs: None.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/cascades.py` (`_compose`).

### P02 — `cascade.sources.refresh`

Expose expected_token, member_destination and release_members already added by the baseline cascade recipe for explicit member compositions.

- Added inputs: `expected_token`, `member_destination`, `release_members`.
- Added outputs: None.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/cascades.py` (`_compose`).

### P03 — `operation.archive.publish`

Declare optional named_destination, expected_destination and delivery_receipt already provided by the baseline _named delivery branch.

- Added inputs: `expected_destination`, `named_destination`.
- Added outputs: `delivery_receipt`.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/publication.py` (`_named / archive`).

### P04 — `operation.material.acquire`

Declare the optional claim input already forwarded by the baseline material recipe to the selected HTTP/file acquisition.

- Added inputs: `claim`.
- Added outputs: None.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/acquisition.py` (`material`).

### P05 — `operation.material.acquire_http`

Declare the optional claim input already supplied to identification by the baseline HTTP recipe.

- Added inputs: `claim`.
- Added outputs: None.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/acquisition.py` (`http`).

### P06 — `operation.material.receive`

Declare the optional claim input already supplied to identification by the baseline receive recipe.

- Added inputs: `claim`.
- Added outputs: None.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/acquisition.py` (`receive`).

### P07 — `operation.product.publish`

Expose existing view/product late entrances, retained-reference delivery and named delivery. Dataset input and product output become optional in the authoring envelope because the baseline reference-only branch has neither. The ordinary render/save body and its save obligation are unchanged.

- Added inputs: `expected_destination`, `named_destination`, `product`, `reference`, `view`.
- Added outputs: `delivery_receipt`.
- Existing fields changed: inputs `dataset.required`; outputs `product.required`.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/publication.py` (`product / _named`); baseline `src/stratbox/capabilities/operations/standard.py` (`PUBLISH_PRODUCT`); current `src/stratbox/actions/operations/product/publish.py` (`DEFINITION`).

### P08 — `operation.series.extract_structured`

Declare the assessment output and physical/tables entrances already returned by the baseline extraction builder after selecting CSV, DBF or JSON. The unexpanded authored body remains empty; the existing recipe supplies the four-step extraction graph.

- Added inputs: None.
- Added outputs: `assessment`.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/extraction.py` (`structured`); baseline `src/stratbox/capabilities/operations/standard.py` (`extraction`); current `src/stratbox/actions/operations/series/extract_structured/definition.py` (`DEFINITION`).

### P09 — `operation.source.check`

Expose the five existing input variants and three optional result ports. The conceptual evidence port declares material/listing/inventory alternatives already emitted by the baseline fixed-source, supplied-listing and local-inventory branches. This corrects the former material-only authored envelope without changing the authored graph.

- Added inputs: `index`, `listing`, `location`, `material`, `retained`.
- Added outputs: `listing`, `material`, `report`.
- Existing fields changed: inputs None; outputs `evidence.alternatives`, `evidence.type_id`, `evidence.value_type`.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/source_check.py` (`source / _direct`); current `src/stratbox/actions/operations/source/check.py` (`DEFINITION`).

### P10 — `scenario.analysis.prepare`

Declare the existing calculation selection over the 32 standard operations: 28 added optional inputs and 23 added optional outputs. Dataset requiredness is conditional on the selected operation. Dataset output types explicitly include DerivedDataset and IntegratedDataset, which inherit SourceDataset. The baseline recipe already forwarded the selected child inputs and outputs; the current authoring envelope makes that scope explicit.

- Added inputs: `baseline`, `claim`, `datasets`, `denominator`, `destination`, `expected_destination`, `expected_token`, `index`, `issue`, `listing`, `location`, `locator`, `material`, `members`, `named_destination`, `numerator`, `observations`, `physical`, `policy`, `product`, `query`, `reference`, `retained`, `selection`, `series`, `table`, `tables`, `view`.
- Added outputs: `adjustment`, `assessment`, `csv_reference`, `decisions`, `delivery_receipt`, `diagnostics`, `evidence`, `evidence_reference`, `inspection`, `listing`, `manifest`, `material`, `materials`, `outcomes`, `physical_assessment`, `product`, `receipt`, `receipts`, `reference`, `report`, `results`, `selection`, `summary`.
- Existing fields changed: inputs `dataset.alternatives`, `dataset.required`, `dataset.value_type`; outputs `dataset.alternatives`, `dataset.required`, `dataset.value_type`.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/scenarios.py` (`analysis`); current `src/stratbox/actions/scenarios/analysis/prepare.py` (`DEFINITION`); current `src/stratbox/actions/model/alternatives.py` (`alternative_ports`); current `src/stratbox/shared/data/datasets/models.py` (`SourceDataset / DerivedDataset / IntegratedDataset`).

### P11 — `scenario.series.refresh`

Declare the ten conditional inputs already enumerated by the baseline refresh recipe. Replace the untyped material and physical inputs with existing readable-carrier and physical-evidence contracts, including result collections. Existing outputs and the authored workbook graph are unchanged.

- Added inputs: `baseline`, `dataset`, `destination`, `index`, `listing`, `location`, `locator`, `product_destination`, `query`, `tables`.
- Added outputs: None.
- Existing fields changed: inputs `material.alternatives`, `material.value_type`, `physical.alternatives`, `physical.element_types`, `physical.value_type`; outputs None.
- Source evidence: baseline `src/stratbox/capabilities/preparation/recipes/scenarios.py` (`refresh`); current `src/stratbox/actions/scenarios/series/refresh.py` (`DEFINITION`).

## Three declared entrances — existing recipe behavior

| Action | Entrance | Target | Baseline evidence | Classification |
|---|---|---|---|---|
| `operation.product.publish` | `product` | `render.product` | `src/stratbox/capabilities/preparation/recipes/publication.py`: `product` | Existing recipe entrance declared |
| `operation.series.extract_structured` | `physical` | `decode.physical` | `src/stratbox/capabilities/operations/standard.py`: `extraction` | Existing recipe entrance declared |
| `operation.series.extract_structured` | `tables` | `select.tables` | `src/stratbox/capabilities/operations/standard.py`: `extraction` | Existing recipe entrance declared |

## All 17 recipe owner relocations

Both entry functions are statically present for every row. Before paths are relative to `stratbox.capabilities.preparation.recipes`; after paths are relative to `stratbox.actions`. Current `possible_calls` and finite recipe bounds are retained per row in the JSON evidence.

| Action | Previous recipe suffix | Current recipe suffix | Entry coverage |
|---|---|---|---|
| `cascade.analysis.release` | `cascades:analysis_release` | `cascades._composition:analysis_release` | Present → present |
| `cascade.sources.refresh` | `cascades:sources_refresh` | `cascades._composition:sources_refresh` | Present → present |
| `operation.archive.publish` | `publication:archive` | `operations.archive._recipe:archive` | Present → present |
| `operation.material.acquire` | `acquisition:material` | `operations.material._recipes:material` | Present → present |
| `operation.material.acquire_file` | `acquisition:file` | `operations.material._recipes:file` | Present → present |
| `operation.material.acquire_http` | `acquisition:http` | `operations.material._recipes:http` | Present → present |
| `operation.material.receive` | `acquisition:receive` | `operations.material._recipes:receive` | Present → present |
| `operation.observations.history` | `publication:history` | `operations.observations._history:history` | Present → present |
| `operation.product.publish` | `publication:product` | `operations.product._recipe:product` | Present → present |
| `operation.series.acquire` | `acquisition:series` | `operations.series._acquisition:series` | Present → present |
| `operation.series.extract_any` | `extraction:any_representation` | `operations.series._extraction:any_representation` | Present → present |
| `operation.series.extract_archive` | `extraction:archive` | `operations.series._extraction:archive` | Present → present |
| `operation.series.extract_document` | `extraction:document` | `operations.series._extraction:document` | Present → present |
| `operation.series.extract_structured` | `extraction:structured` | `operations.series._extraction:structured` | Present → present |
| `operation.source.check` | `source_check:source` | `operations.source._recipe:source` | Present → present |
| `scenario.analysis.prepare` | `scenarios:analysis` | `scenarios.analysis._recipe:analysis` | Present → present |
| `scenario.series.refresh` | `scenarios:refresh` | `scenarios.series._recipe:refresh` | Present → present |

The static local helper scan finds equal catalog action-ID literal sets for 16 recipes. In `operation.product.publish`, the two former `BY_ID` lookups for `command.artifact.commit` and `command.product.render` become explicit imported command definitions. Both actions remain in the unchanged authored body and declared possible calls. The scan follows the baseline extraction builder as well as the current local builder, so helper relocation does not appear as added extraction scope.

Archive recursion/depth bounds, finite map limits and branch-specific dispatch parameters are intentional preparation changes. This report records their declared envelopes; it does not equate all recipe ASTs or claim exhaustive branch execution.

## All 68 command IDs

The following retained command inventory completes the 105-action list alongside the 37 composite rows above.

| Family | Retained command IDs |
|---|---|
| `archive` | `command.archive.inspect`, `command.archive.pack`, `command.archive.unpack` |
| `artifact` | `command.artifact.commit`, `command.artifact.materialize`, `command.artifact.reconcile` |
| `bounds` | `command.bounds.optimize`, `command.bounds.propagate` |
| `calculate` | `command.calculate.change`, `command.calculate.flow`, `command.calculate.formula`, `command.calculate.index`, `command.calculate.ratio` |
| `constraints` | `command.constraints.build` |
| `csv` | `command.csv.decode` |
| `dataset` | `command.dataset.ingest`, `command.dataset.query` |
| `dbf` | `command.dbf.decode`, `command.dbf.export_csv` |
| `document` | `command.document.convert`, `command.document.decode` |
| `facts` | `command.facts.inherit`, `command.facts.reconcile` |
| `issue` | `command.issue.select` |
| `json` | `command.json.decode` |
| `material` | `command.material.fetch`, `command.material.identify`, `command.material.inspect`, `command.material.list`, `command.material.maintenance_apply`, `command.material.maintenance_plan`, `command.material.read`, `command.material.receive`, `command.material.select` |
| `model` | `command.model.compile`, `command.model.feasibility`, `command.model.inputs` |
| `notification` | `command.notification.deliver`, `command.notification.prepare`, `command.notification.reconcile` |
| `observations` | `command.observations.align`, `command.observations.assemble`, `command.observations.compare`, `command.observations.merge`, `command.observations.resolve_revisions`, `command.observations.select`, `command.observations.validate` |
| `processing` | `command.processing.assess` |
| `product` | `command.product.render` |
| `publication` | `command.publication.scan`, `command.publication.transcribe` |
| `release` | `command.release.assemble`, `command.release.publish` |
| `request` | `command.request.prepare` |
| `source` | `command.source.assess`, `command.source.state.read` |
| `table` | `command.table.extract`, `command.table.interpret` |
| `timeseries` | `command.timeseries.adjust`, `command.timeseries.diagnose`, `command.timeseries.partition`, `command.timeseries.prepare`, `command.timeseries.validate` |
| `value` | `command.value.decode`, `command.value.encode` |
| `values` | `command.values.certify` |
| `view` | `command.view.prepare` |
| `workbook` | `command.workbook.decode` |

## Interpretation and limits

The complete static comparison shows no loss of standard action scope: IDs, kinds, authored base topology, declared obligations, acceptance contracts and command execution contracts are retained. Every observed passport/entrance change has a concrete baseline recipe explanation.

Runtime recipe specialization depends on selected targets, inputs and parameters. Source presence, static helper coverage and authored-body equality do not by themselves prove every such execution path. The full test suite, preparation/admission tests and domain fixtures supply the separate behavioral evidence. Final qualification should bind this snapshot to the final repository revision.
