# SORS inputs, independent commands and retained values

SORS is the coupled calculation `cbr.sors` in `domains/russia/cbr/calculations/sors`.
The source-neutral operation `operation.constraints.restore` supplies its graph.
Domain records bind each standard command to one scientific method and immutable
settings. There is one repository release identity; source bytes, reference
material, settings and actual scientific states have content fingerprints.

## Source preparation

Each source is interpreted using its own `SeriesTarget` and
`operation.series.extract_workbook`. The regional 0105a source retains its full
six-sheet native stream. The other sources retain independent corporate source
observations with exact values, missing-cell status, original receipts and all
available periods. Source interpretation precedes mathematical model admission.

The `cbr.sors.inputs` declaration records these roles:

| Role | Publication | Required | Mathematical purpose |
| --- | --- | --- | --- |
| `regional_traditional` | 01_05_A | Yes | Regional corporate totals and legacy activity evidence |
| `national_traditional` | 01_02_A | Yes | National corporate totals and legacy activity evidence |
| `national_okved2` | 01_02_C | Yes | National corporate OKVED2 constraints |
| `federal_district_okved2` | 01_03_C | Yes | District corporate OKVED2 constraints |
| `sme_national_totals` | 01_11 | Yes | National SME portfolio constraints |
| `sme_national_okved2` | 01_11_F | Yes | National SME OKVED2 constraints |
| `sme_ie_national_okved2` | 01_11_I | Yes | National SME individual entrepreneur constraints |
| `sme_federal_district_okved2` | 01_12_A | Yes | District SME OKVED2 constraints |
| `sme_regional_totals` | 01_13_F | Yes | Regional SME totals |
| `sme_ie_regional_totals` | 01_13_I | Yes | Regional SME individual entrepreneur totals |
| `regional_totals_history` | 01_05_D | No | Validation and historical context |

`command.model.inputs` accepts a mapping from these roles to their interpreted
`SourceDataset` values, or a retained `SorsSourceBundle`. It checks one reporting
date, publication step, full portfolio scope, source structure and exact original
receipts. The native scientific schema must be available. Raw file bytes belong
to upstream decoding commands. URLs and source layouts stay in the source records.

A narrow result or optimization target keeps the full coupled input vector.
Selecting one region or indicator narrows the requested output or extrema; it
preserves every source and auxiliary constraint needed to justify the answer.

## Standard calculation route

```python
from stratbox.sdk import StrategyBox
from stratbox.actions.model.targets import CalculationTarget
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig

with StrategyBox() as box:
    outcome = box.invoke(
        'operation.constraints.restore',
        target=CalculationTarget('cbr.sors'),
        inputs={'datasets': interpreted_by_role},
        parameters={'config': SorsRunConfig('2026-07-01')},
    )
    if outcome.outcome != 'succeeded':
        raise RuntimeError(outcome.diagnostics)
    dataset = outcome.output('dataset')
```

The graph explicitly executes input admission, constraint construction, an
inner propagation/inheritance/reconciliation fixed point, compilation, global
feasibility, one optimization phase and reconciliation. An outer loop sends new
qualified optimization facts through deterministic closure and fresh global
feasibility. Final certification requires the current state and its matching
feasibility evidence. Each action is independently callable through its standard
command ID; a domain method never schedules another command.

`cbr.sors.crosswalk` is a separate coupled calculation over the retained strict
result. It binds the same standard model route to conditional scenario graphs,
closure, feasibility, extrema and robust-envelope certification. The mapping
resource fingerprint pins the actual four resource files. Proven infeasible
scenarios are reported; incomplete scenario coverage prevents full certification.

## Regional credit records

The public entry points live in `stratbox.sdk.analytical.sors`. A strict
restoration produces six derived tables for the report date. One table covers
every pair of atomic region and OKVED2 class. For the reviewed 85 regions and
88 classes this gives 7,480 rows per table and 44,880 rows per reporting date.
The nested SME portfolios supply constraints. Published geographic aggregates,
overlapping territories and conditional crosswalk estimates stay outside the
primary matrix.

| Debt | Overdue debt | Currency scope |
| --- | --- | --- |
| `debt.total` | `overdue.total` | All currencies |
| `debt.rub` | `overdue.rub` | Rubles |
| `debt.source_fx` | `overdue.source_fx` | Foreign currency and precious metals in ruble equivalent |

```python
from stratbox.sdk.space import DataSpace
from stratbox.sdk.analytical import sors
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig

day = "2026-07-01"
with DataSpace.open(root, mode="offline") as space:
    result = sors.restore(space, interpreted_by_role, config=SorsRunConfig(day))
    debt = result.tables["debt.total"]
    pin = result.references[0]

with DataSpace.open(root, create=False, mode="offline") as space:
    reopened = sors.reopen(space, issue=day, reference=pin, table="debt.total")
    assert reopened.tables["debt.total"].identity == debt.identity
```

With a previously calculated `dataset` from the standard route above, use
`sors.retain(space, dataset)` to publish the same tables without running the
model again. Pass `save=False` to `restore` for in-memory tables and empty
references. Reopening by date selects the current build. An exact member
reference pins the entire edition, including its earlier revisions.

The six CSV files and six bounded JSON descriptors share a single data-space
receipt under `records/russia/authorities/cbr/corporate-lending/<year>/`.
The SDK verifies the statistical inverse for each member pair before the
single publication. Reopening verifies the receipt, full membership and
edition basis, then reads and verifies the requested pairs. It requires no
source files, network access, spreadsheet rendering or optimization. Export
both members of each pair for typed reuse. Keep the receipt and complete
edition for data-space replay.

Values have unit RUB and scale 1,000,000. A cell with
`value_status="derived"` has a certified published-precision value. Read
`value_precision` to distinguish a published bucket from an exact latent
point. For example, a published zero can coexist with a positive upper bound.
Only a point carries `exact_value`. An unresolved cell carries
`value_status="unavailable"`, a null value and its certified bounds. Endpoint
attainment, unbounded flags, evidence methods, assumption tiers and source
fact and proof identifiers travel with the rows. Full matrix coverage can
therefore include cells without identified quantities. The table basis pins
the actual source vector, classifier snapshot, calculation rules, model and
execution, publication step and sealed result. The full scientific snapshot
below retains the solver state and proof grids needed for deeper investigation.

### Selecting worksheets as model inputs

`calculations/sors/inputs/model_tables.py` projects one model period from
sealed corporate observations. Use `corporate_model_period` when interpreting
history workbooks for a single period. For C07 use the complete industry
interpretation. Generic source-label rows lack the portfolio and physical cell
evidence required by this inverse.

```python
sheets = {
    role: sors.model_tables(dataset, as_of_date=day)
    for role, dataset in interpreted_by_role.items() if dataset is not None
}
with DataSpace.open(root, mode="offline") as space:
    previous = sors.input_snapshot(space, issue=day)
    pin = sors.retain_inputs(space, sheets, issue=day, expected_snapshot=previous)

# A later session only needs the locally retained worksheet records.
with DataSpace.open(root, mode="offline", create=False) as space:
    result = sors.restore(space, config=SorsRunConfig(day), snapshot_id=pin)
```

Use `sors.model_sources(sheets, as_of_date=day)` for a transient run. Pass
the resulting roles directly to `restore`. For a managed selection,
`retain_inputs` checks the cross-source constraints before writing any table.
It publishes 52 native record groups for the ten required roles. The optional
history adds six more. An atomic snapshot links these groups after every
write succeeds. If the writer stops early, individually written tables remain
available but the previous snapshot stays active. Pass the previous ID as
`expected_snapshot` to replace it. The default empty string means create only.
The same input vector can be retried after a lost acknowledgement.

`reopen_inputs(space, issue=day, snapshot_id=pin)` reconstructs and validates
the source bundle without starting the solver. To recalculate from the current
accepted selection use `sors.restore(space, config=SorsRunConfig(day))`.
For a custom publication step supply that same step to `input_snapshot`,
`retain_inputs`, `reopen_inputs` and the run configuration. An explicit
snapshot pins the complete vector across revisions. It cannot be combined
with an in-memory source mapping. Input snapshots and calculated results
serve separate purposes. Use `reopen` to read results without recalculation.

C07 requires six complete, workbook-checked native groups from one issue and
edition. Their source cell coordinates, original tab names, 96 geography nodes
and 26 published activities must agree with the source parser. Derived APK and
LPK rows cannot act as model operands. The other projections cover stock data
for one period. Each district publication contributes two stock tables of 128 rows,
for 256 model rows in total. Issuance remains independently
available upstream. The C13 national totals retain both SME portfolios.
Each projected input carries the exact selected observation digest.

The ordinary ten-role model validation still owns date, classifier, hierarchy,
publication precision and cross-source consistency. The worksheet path is
explicit and limited to recognized, complete input slices. Retain the
independent model route for editions without verified worksheet parity.
`tests/integration/cbr_sors_restoration/test_worksheet_parity.py` compares the
source grids, validation and model identities for supplied June and July
2026 snapshots. A skipped case provides no evidence of publisher parity.

## Retention and replay

The target bindings for `command.value.encode` and `command.value.decode` retain
bundles, strict/crosswalk results, certified values, prepared views and resumable
numerical states. The bounded JSON codec has a static vocabulary of scientific
types. It preserves every DataFrame axis, dtype and scalar, open interval
endpoint, CSR array, ledger fact, setting, source receipt and qualification.
Decoded data cannot select an import path or create a solver session. Live
workbooks, Python pickles and solver handles are outside this representation.

```python
encoded = box.invoke('command.value.encode', target=CalculationTarget('cbr.sors'),
                     inputs={'value': dataset}).output('representation')
# The application can retain encoded.data in its artifact provider.
replayed = box.invoke('command.value.decode', target=CalculationTarget('cbr.sors'),
                     inputs={'representation': encoded}).output('value')
```

The generic artifact-commit and dataset-ingest commands handle snapshot persistence.
Encoding a value does not save it or claim that its original publication exists
at a particular provider. Retained source receipts distinguish exact content
from availability. Content evidence rejects a changed retained source table.
Admission also rejects missing dependency roles and mismatched original hashes.

## Products and observability

`ProductTarget('cbr.sors.workbook')` binds `command.view.prepare` and
`command.product.render`. Preparation selects tables and pivots and produces
`View(SorsViewPack)`. Rendering consumes those exact sheets and returns an
`EncodedProduct`; it runs no mathematical model. A retained prepared view can be
rendered in another process with the original publications and solver absent.
The full source vector follows a selected-region pivot and retained view.

The common execution service journals every scientific command, scope,
iteration, resource claim and failure. Mapping and source receipts are attached
as actual command evidence. Scientific ledger rows remain part of the data;
invocation events and notification delivery belong to the common runtime.

The executable [example](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/examples/cbr_sors_restoration.py) accepts an
explicit JSON mapping of role names to local original paths, or a retained input
value. It uses the standard SDK path for source interpretation, calculation,
retention, optional crosswalk and workbook rendering.

## Validation perimeter

Synthetic regressions exercise the real HiGHS solver, all strict optimization
phases, exact compiled-state replay, conditional crosswalk, source provenance,
prepared-view rendering in a fresh process, and evidence qualification. Real
June/July source cases remain opt-in through `STRATBOX_SORS_REAL_DATA_DIR` or
`STRATBOX_SORS_REAL_20260701_DIR`; performance cases additionally require
`STRATBOX_SORS_RUN_PERFORMANCE=1`. Skipped real-data cases provide no certification
of the current publisher vintage or large-model performance.
