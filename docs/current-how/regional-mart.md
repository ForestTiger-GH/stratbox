# Regional workbooks

Open one [data space](data-space.md). A single call reads the relevant local
files, acquires allowed missing inputs, and publishes one edition under
`wiki/regional-mart/`. In a notebook, collect the paths before closing the
space. Install the `excel`, `dataframe`, `excel-legacy`, `rar` and `http` extras
for the full mix of carriers. Some RAR files also need a compatible local
extraction backend.

```python
from pathlib import Path
from stratbox.sdk import DataSpace

root = Path("stratbox-data")  # /content/stratbox in Colab
with DataSpace.open(root, network="cbr") as space:
    result = space.run("regional_mart")
    paths = result.downloads()
    print(result.outcome, result.manifest["metrics"])
    for path in paths:
        print(path)
    print(result.manifest["missing"])
    snapshot = result.snapshot_id
```

The same logical request works with `space.submit`, followed by
`handle.result()`. Cancellation is checked between requests and work units
and before the edition commit. Acquired files remain available for the next run.

## How to supply inputs

| Situation | What to set |
| --- | --- |
| Notebook with restricted access | Default `network="cbr"`. Place other inputs locally. |
| Connected notebook | `network="registered"` permits registered publishers including FNS and Rosstat. Select this explicitly. |
| Local files only | `mode="offline"` or `network="offline"`. Manual inputs remain eligible. |
| Retained files only | `mode="rebuild"` skips manual intake and network requests. |
| First build | `prepare="missing"` reuses current rolling workbooks and checks missing historical issues. |
| Refresh | `prepare="refresh"` also requests already retained issues and rolling files subject to the network policy. |
| Avoid all publisher calls for this task | `prepare="local"`. A pinned snapshot always replays locally. |

Use the installed catalog to preview exact paths. File discovery is limited
to relevant collections. Empty folders are created only when explicitly
requested. The registered label for an input may differ from its publisher's
filename. Keep the native name, especially for workbooks sharing a directory.

```python
with DataSpace.open(root, mode="offline") as space:
    for target in (
        "fns.1yur", "fns.sme", "rosstat.population_municipalities",
        "rosstat.socioeconomic_regions.industrial_production",
        "cbr.service_network.territorial_offices", "cbr.project_finance.escrow",
    ):
        print(target, space.incoming(target, create=False))
```

1. For 1-YUR provide the relevant XLS, XLSX, ZIP or RAR. An explicit reference
   day such as `2026-12-01.xlsx` is suitable for a manually named workbook.
   For SMEs provide the JSON response containing the observation date.
2. For population use a reviewed January edition (2022, 2023 or 2024).
   Industrial production has reviewed June and August 2026 releases with
   historical columns. Additional layouts require qualification.
3. For territorial CBR offices a date such as `DivisionsPerRegion_011226.xlsx`
   identifies 1 December 2026. A current bank-office collection records the
   actual observation instant. The acquisition route never requests an
   artificial series of earlier bank-office snapshots.
4. To import a local CSV archive, pass the directory once. The operation reads
   a flat directory, year folders, or the corresponding collections below a
   local archive's `flakes/` directory. Keep the archive separate from a new
   data root. A pre-staged `regional-archive/` under the data root is also
   recognized automatically. The same four named CSVs are discovered in the
   corresponding `originals` and `records` collections. Imports are retained
   as dated `records`. CSVs
   are checked before admission. Repeating an unchanged import is safe.

```python
with DataSpace.open(root, mode="offline") as space:
    space.import_regional_archive(Path("regional-history"))
    result = space.run("regional_mart", profile="ru-macro", prepare="local")
    paths = result.downloads()
```

| Reviewed filename | Meaning of the date |
| --- | --- |
| `2026-12-01_1-YUR.csv` | 30 November close |
| `2026-12-10_SME-REG.csv` | 31 December close, visible once December has closed |
| `2026-12-01_OFFICES-REG.csv` | 30 November close |
| `2026-11-30_OFFICES.csv` | 30 November observation by bank registration number |

Use the archive's published columns. Renaming an arbitrary table to one
of these names does not supply the required schema. Ambiguous source revisions,
conflicting coordinates and incompatible units stop publication. A filtered
corporate records build cannot hide its complete parent workbook. A newer
issue can revise a prior value, including replacing it with a suppressed cell.

## Choose a profile

| Profile | Sheets per workbook including the index | Scope |
| --- | ---: | --- |
| `ru-core` | 132 | 60 credit, 21 mortgage, 19 funding, 3 legal-entity, 12 SME, 15 office, 1 population measure |
| `ru-macro` (default) | 145 | Core plus 10 project-finance measures and 3 industrial production comparisons |
| `ru-full` | 148 | Macro plus three cumulative mortgage counts |

The scope is stable when files are absent. A blank office history remains
blank. Only the source's aggregate mortgage measures enter the mart. The
currency-specific tabs cannot replace a missing aggregate. The non-DDU series
subtracts DDU from all mortgages only for the same date, unit and perimeter.
Negative differences are flagged. The 1-YUR views select the all-entities
values for entities still operating, entities under bankruptcy proceedings
and cumulative liquidations due to bankruptcy as defined by the form.

## Calendar and geography

The first column of data always represents 31 December 2019. The next
columns start in 2020. The ordinary horizon ends at the previous month end
in Moscow. Pin an evaluation date with `as_of="2026-12-17"` to obtain 84,
28 and 7 dates respectively. Optional `date_to` must be a closed month end.
The evaluation date controls the period selection. Exact historical replay
requires a saved snapshot, since rolling workbooks can be revised later.

Quarterly and annual workbooks select the March, June, September and December
closes or just December. A monthly flow remains a one-month flow in all three
books. Year-to-date values require every monthly operand from January. The
2019 comparison can use supporting months without displaying them. Population
is a January 1 stock at the previous December close. No forward fill is applied.
An escrow disclosure with an unspecified cumulative start cannot supply a
monthly flow.

The same 103 rows appear on every worksheet. Each row has an explicit
perimeter. An inclusive oblast and the corresponding oblast without its
autonomous districts are distinct. Summing all display rows double-counts
nested populations. The historical district, overseas and other rows remain
separate. Use the same reviewed dictionary for charts and other products.

```python
from stratbox.shared.reference.geography import (
    replace_regions, resolve_regions, review_region_aliases,
)

labels = ["г. Москва", "Московская область"]
long_names = replace_regions(labels)
map_labels = replace_regions(labels, "short")
unknown = review_region_aliases(resolve_regions(labels))
```

Use `source`, `code`, `role` and `as_of` when known. A bare ambiguous name
does not determine the perimeter. The dictionary is verified and copied to
`_registry/dictionaries/geography/<sha256>/regional.json`. New reviewed
aliases belong in the versioned reference. See the [geography rules](geography-name-resolution.md).

The default `office_policy="direct"` accepts exact bank closing observations.
An optional `office_policy="archive"` publishes a separate estimated edition.
It uses the preceding comparable observation or a retrospective observation
within seven days when the preceding observation is unavailable. It never
projects before the archive begins or chains two estimates. Gold and pink
cells distinguish a past and a future observation. The evidence records the
observation date, signed age and method.

## What counts as a usable edition

Inspection starts at the linked first sheet. Counts refer to the monthly
projection. The coverage denominator is a common comparison panel, separate
from the full 103-row display. The first 96 positions cover the common
historical layout. Supplementary rows remain visible. Sector offices exclude
district headings. Bank and SME coverage uses subjects. Single-perimeter
series use one comparison slot for either qualified version of each nested
oblast, while the actual values stay on separate rows. District rates use
districts. Population, industrial production, bank history and bankruptcy
procedures have narrower time windows. Explicitly inapplicable observations
are excluded. Estimated values are counted separately from satisfied cells.

A partial edition goes into a separate scope such as
`wiki/regional-mart/ru-macro-partial/e000001/`. Missing series leave blank
cells. A reported zero remains numeric. Set `allow_partial=False` to require
complete coverage. An empty usable selection or a failed strict check returns
a failed receipt with no workbooks. A failed parse or integrity check raises
an error before publication. Use `result.manifest["missing"]` for the
relative paths of absent sources and `result.manifest["warnings"]` for notices.

The three workbook paths are returned in monthly, quarterly, annual order.
The same edition includes a checksum index, `coverage.json`, compressed
`observations.jsonl.gz` and a completion marker. Each observation carries a
source index into the edition manifest or explicit calculation operands.
Hidden support dates and actual intra-month office observations stay available
for audit. Only confirmed editions are returned by the managed reader.

```python
with DataSpace.open(root, mode="rebuild") as space:
    same_inputs = space.run("regional_mart", snapshot_id=snapshot)
    print(same_inputs.downloads())
    reopened = space.open_result("regional_mart", same_inputs.run_id)
    latest = space.open_edition("regional_mart", reopened.manifest["scope"])
```

The snapshot pins sources, registry digest, calendar, office policy and
profile. For byte reproducibility keep the same software and dependencies.
Retain the complete data space, including its private working state, for
offline replay. A downloaded workbook alone cannot reconstruct past inputs.

## Small prepared-input diagnostic

A separate diagnostic with a custom date interval remains available through
`AnalyticalWorkspace` or the explicit managed profile `regional-mart-pilot-1`.
The following section describes that diagnostic only.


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

### Diagnostic input snapshot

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

### Diagnostic edition and delivered proof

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
