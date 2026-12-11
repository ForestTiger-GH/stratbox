# Regional mart pilot

Run the pilot with `AnalyticalWorkspace`, a local prepared-input root, and a
closed date interval. Install the `excel` extra for XLSX and the `dataframe`
extra for native escrow workbooks.

```python
from stratbox.sdk.analytical import AnalyticalWorkspace

workspace = AnalyticalWorkspace('state', output_root='exports', mode='offline')
result = workspace.run('regional_mart', data_root='regional-inputs',
                       date_from='2026-03-01', date_to='2026-03-31')
books = result.downloads()
index = result.files(role='metadata')
```

The pilot covers escrow balances, the SME registry total and the published
territorial office total. Native publishers' files supply national observations.
Prepared datasets can also supply selected territories from the reviewed
geography reference. Pass their canonical IDs in `geography`. The default is
`('iso3166-1-alpha2:RU',)`.

## Input snapshot

The root contains `catalog/layout.json` with `{"layout_version":1}` and a
completed snapshot at `catalog/snapshots/<id>.json`. Pass `snapshot_id` to
select it explicitly, or provide `catalog/current.json` with `snapshot_id`,
`size` and `sha256` for the exact snapshot JSON. Publish a new pointer once its
snapshot and selected assets are complete.

A snapshot contains `schema_version` and `layout_version` equal to `1`, its
`snapshot_id`, `status` equal to `completed`, and the `assets` array. Declare
the following fields for each asset.

| Field | Meaning |
| --- | --- |
| `asset_id`, `series_id`, `issue_id`, `revision` | Stable safe identifiers for the exact selected publication material |
| `representation`, `relative_path` | `original` under `originals/` or `dataset` under `datasets/` |
| `size`, `sha256`, `format`, `schema_id` | Exact bytes and an admitted decoder contract |
| `source_date`, `date_basis`, `source` | ISO source date, qualified date interpretation and origin label |
| `perimeter_id`, `completeness`, `selected` | Explicit statistical perimeter, completeness assertion and edition selection |

| Series | Date basis | Native format and schema |
| --- | --- | --- |
| `cbr.project_finance.escrow` | `next_month_start` | `xlsx`, `cbr-escrow-xlsx-v1` |
| `fns.sme` | `same_month_tenth` | `json`, `fns-sme-json-v1` |
| `cbr.service_network.territorial_offices` | `snapshot` | `csv`, `cbr-territorial-offices-csv-v1` |

National observations supply the `source-declared` perimeter. To supply
prepared observations use `format=csv`, `schema_id=regional-observations-v1`
and the columns `geo_id,metric_id,unit,perimeter_id,value,status,source_coordinate`.
Metric IDs in table order are `escrow_balance`, `sme_entities`, and
`territorial_offices`. Escrow values use `rub_million`. Both counts use `count`.
Use `observed` or `structural_zero` for numbers, including a reported zero.
Statuses `suppressed`, `unavailable`, `not_applicable`, `unresolved_geography`
and `parse_error` keep the value blank and retain the original coordinate.

## Edition and delivered proof

Quarterly and annual dates are subsets of the same accepted monthly matrix.
An office snapshot first uses a direct date, then a comparable prior snapshot,
then the first comparable future date within seven days. The index stores
the original dates, source coordinates, statuses, and hashes of the three
verified workbooks. A committed delivery of the workbooks and index writes the
`complete.json` marker in the run directory.

The default strict scope requires full coordinate coverage. Selecting
`allow_partial=True` permits known partial coverage in its own publication
slot. An unclosed observation scope remains unknown. The pilot has a three-sheet
profile and a reviewed geographic subset.
