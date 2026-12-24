# Regional workbooks

The [economic cascade](../../README.md#economic-workbooks) uses a records-only
selection. Its regional scenario builds the standard three books. The managed
regional task below also offers an earlier preparation stage. A first run can
admit source publications and retain tables before freezing a records snapshot.
A previous mixed-role snapshot requires a new selection. The Excel projection
has no fallback to publisher workbooks.

The first tab is **Оглавление**. Expand a green section to see the indicator,
unit, publishing agency, source link, last populated period, filled positions
versus plan and missing positions. The latest period includes observed zeros
and complete calculated periods. A dash means there are no populated dates.

Each detail sheet reserves hidden column A. The yellow button in B1 and the
link beneath it both return to the contents. The indicator and unit are in C3
and C4. Row 6 holds the territory heading and dates. Values begin at C7.
Balances use the period end. Flows require the complete interval. The output
converts totals in millions of roubles to billions once after the period is
resolved. The native magnitudes remain in the evidence. Percent levels retain
their numeric scale. Excel shows one decimal for rates and whole numbers for
absolute quantities. Small amounts may display as zero. The formula bar
shows the stored value. Territory identifiers stay in the evidence files.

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

See [regional input controls](regional-inputs.md) for monetary units,
accumulation headers, territory footnotes and SME counter checks.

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
        "cbr.project_finance.escrow",
    ):
        print(target, space.incoming(target, create=False))
```

1. For 1-YUR provide the relevant XLS, XLSX, ZIP or RAR. An explicit reference
   day such as `2026-12-01.xlsx` is suitable for a manually named workbook.
   For SMEs provide the JSON response containing the observation date.
2. Supply annual January bulletins and/or operational estimates. The
   reviewed window for the mart covers January 2020 through January 2025.
   The 2019 bulletin is valid for records outside the mart calendar.
   Industrial production has reviewed June and August 2026 releases with
   historical columns. Additional layouts require qualification.
3. For historical FNS records use a local folder, a Tabularium checkout
   containing `data/records`, its `data` folder, or the FNS collection root.
   Dated files in year folders are accepted. A staged `regional-archive/`
   directory under the data root is discovered automatically. The importer
   checks the active profile before parsing, so an unrelated office delivery
   cannot stop a valid FNS import. Keep manual originals and retained inputs
   with the data root for future runs.

```python
with DataSpace.open(root, mode="offline") as space:
    folder = Path("tabularium")
    for item in space.preview_regional_archive(folder):
        print(item.target, item.issue, item.action, item.row_count, item.warnings)
    plan = space.prepare("regional_mart", archive_folder=folder, prepare="local")
    review = space.preflight(plan)
    print(review.summary())
    result = space.run(plan)
    paths = result.downloads()
```

Preview only inspects the archive. The run admits the selected records.
Use `space.import_regional_archive(folder)` to retain them independently.
The filename `2026-01-01_1-YUR.csv` identifies the 31 December 2025
closing observation. `2025-12-10_SME-REG.csv` is the December register
as of the tenth day. Both use the published header and geography.
An unresolved perimeter, including codes 29 and 72 when the inclusion
of autonomous districts is ambiguous, leaves a gap. Never replicate one
observation into the composite and the narrower territory.

## Choose a profile

| Profile | Monthly | Quarterly | Annual |
| --- | ---: | ---: | ---: |
| `ru-macro` (default) | 93 | 91 | 92 |
| `ru-core` | 81 | 81 | 81 |
| `ru-core-escrow` | 91 | 91 | 91 |

The counts include the first navigation sheet. All three profiles exclude
mortgage breakdowns and all office series from acquisition, admission,
calculation, expected coverage and publication. Total household lending
retains the publisher's scope. The source identifier for household balances
still contains `mortgage_debt_ind`. The catalog selects exact identifiers.

The first sections cover lending to organizations and entrepreneurs,
households, agribusiness and client funds. Select `ru-core-escrow` for project finance with no industrial production dependency. Macro adds project finance,
including escrow. Three 1-YUR measures and population follow. Industrial
production comparisons are available in the monthly and annual macro books.
The final block groups 30 SME sheets in all books: nine credit measures,
nine for individual entrepreneurs within SMEs and twelve register measures.
The subgroup is already included in the wider total.

## Interpret publication decisions

The profiles `ru-core`, `ru-core-escrow` and `ru-macro` use the period-specific sheet
plans. The diagnostic profile `regional-mart-pilot-1` has a separate
prepared-input contract. Select the same profile when previewing and
executing the request.

| Coverage | Partial publication allowed | Execution and destination |
| --- | --- | --- |
| Complete | Either | Succeeded, normal profile scope |
| Partial | Yes | Partial, separate scope ending in `-partial` |
| Partial | No | Failed, no new edition |
| Empty | Either | Failed, no new edition |

Coverage describes the input snapshot against the sheet plan. Execution
describes the decision and delivery. A rejected edition leaves the prior
confirmed edition in place. Reopening checks the recorded member identities
and the index. Re-evaluating the same input under a different build may
require fresh computation.

## Read the period and coverage

All books begin with 31 December 2019. The regular calendar begins in
January 2020 and includes closed periods through the selected horizon.
The optional `as_of` controls the reference day, by default in Moscow time.
An explicit `date_to` must be a closed month end. A partial current year
does not appear in the annual workbook.

For example, `as_of="2026-12-17", date_to="2026-01-31"` can use the January
columns of a reviewed June 2026 industrial archive. A February 2026
information cutoff excludes that archive. The reviewed industrial horizon
ends with the latest qualified edition before the cutoff month. With no
eligible edition the series contributes zero planned positions. Population
is scoped by the January following each displayed December. Each year
uses one [selected population release](rosstat-data-route.md#population-records).
The bulletin has priority. The operative estimate covers an absent bulletin.
A missing pair is prepared from the chosen original. Only the regional CSV
supplies observations to the matrix. On a warm read neither the archive nor
the municipal CSV is required to calculate this column. The six reviewed
closes span December 2019 through December 2024. The value comes from the
published regional total in persons, with its source perimeter. Gaps remain
visible. Annual averages and municipal sums cannot fill them. The issue
calendar is a publication-period filter. It cannot establish the exact
historical retrieval time of an undated rolling workbook. Pin an input
snapshot to reproduce its actual revision.

The [typed period operations](period-conversion.md) combine only observations
from the same series, geography and unit after revision selection.

| Series | Meaning in a quarter or year |
| --- | --- |
| New loans by segment and currency | One flow over the complete quarter or year |
| Escrow releases and transferred amounts | Sum of verified monthly observations. A historical accumulation without a confirmed start is ineligible |
| Balances, arrears, funding, active contracts, account counts and closing rates | Exact closing observation. Federal-district rates remain district-only |
| Legal entities | Form observation as of closing. The liquidation figure has no confirmed accumulation basis |
| Population | January 1 observation at the preceding December close |
| SME register | Day 10 of the closing month, retaining its actual date |
| Industrial production | Monthly comparisons with the preceding month and the same month of the prior year. Annual comparison uses January through December. No quarterly proxy |

Quarterly flows require three months and annual flows require twelve.
The opening column uses October through December or January through
December 2019 as appropriate. Hidden months may contribute operands.
A missing February invalidates Q1 and that year, leaving Q2 eligible.
Reported zeros are numbers. Each workbook measures expected and observed
coverage on its own dates and applicable territory set. Its final displayed
date and per-sheet statistics refer to that frequency.

In `coverage.json`, `required` counts planned territory slots and `satisfied`
counts distinct filled slots. Status flags on an input cannot shrink the plan.
`supplementary` counts other numerical cells, including additional perimeters.
`latest_in_scope` is the latest filled planned date and `latest` includes
supplementary values. Both dates stay in the evidence. `source_date`
retains the input date. Sheet counts exclude the navigation page.
`qualifications` retains header, geography and reconciliation evidence from
admitted issues. Integer counts of 16 or more digits use exact text in Excel.

## Diagnose a partial or empty run

Inspect `result.manifest["metrics"]["acquisition"]` before retrying.

| Field | How to read it |
| --- | --- |
| `policy` | Publisher eligibility for each target, including an explicit subset, local mode and provider restrictions. |
| `available_targets`, `missing_targets`, `out_of_scope` | Distinct accepted, missing and unplanned series. Acceptance alone says nothing about the number of usable cells. |
| `selected` | Accepted record counts. Acquisition decisions are tracked separately. |
| `failed_targets` | Counts by target and error code. Several targets can share one failed index request. |
| `denied_targets` | Sources affected by a publisher's HTTP 403 response. |
| `paused_targets` | Sources affected by a local pause. Those requests never reached the publisher. |
| `fallback_targets` | Sources with both an acquisition failure and usable inputs. Check the warnings for missing issues. |
| `folders` | Relative paths for supplying originals for missing or affected targets. |

When an index is unavailable, the run continues with verified local files
and other accessible sources. A failed refresh keeps usable deliveries.
If a retained file and its private copy are both missing, an unpinned run
can use the other representation of the same source bytes. An incomplete
delivery without a matching alternative leaves a gap. A pinned replay
requires its exact files and preserves the original acquisition diagnostics.
To include new files or retry requests, run again without `snapshot_id`.

After checking publisher access, an explicit subset can limit the next
network attempt. Other eligible local files remain in the edition. Existing
network and refusal limits still apply. The notebook exposes the same choice
as `NETWORK_TARGETS` and offers `COVERAGE_ZIP` for the verified books and report.

```python
with DataSpace.open(root, network="cbr") as space:
    plan = space.prepare("regional_mart", network_targets=["cbr.funding.funds_org"])
    print(space.preflight(plan).summary())
    result = space.run(plan)
    if result.downloads():
        with space.export_zip(result, include_coverage=True) as delivery:
            print(delivery.path, delivery.sha256)  # temporary until the context exits
```

If an original has an unsupported layout during extraction, the assembler
rolls back every value from that publication. The warning identifies the
file. `result.manifest["rejected"]` lists its target,
issue, name, key and error code. Affected runs can publish a partial edition
when usable values remain. Integrity conflicts still stop the run.

For escrow only a snapshot dated the first day of a month can supply the
previous month end. The snapshots on 3 February and 2 March 2020 retain
their actual dates in history. Their cumulative totals do not
supply monthly flows or any end-of-month balances. Earlier account totals that include released
accounts and counts of all contracts cannot stand in for open accounts or
active contracts. Cumulative releases without an established starting date
cannot supply monthly flows. These gaps stay blank.

### Historical releases and rejected inputs

The district average is planned for the April 2020 through January 2023
publications. The weighted rate starts in February 2023. Active contracts
start in November 2020, open accounts and balances in December 2020 and
debt in November 2024. The February through July 2026 releases include
both total and funded account counts. Only the funded count continues
from August 2026. A monthly release needs an explicit monthly header and
an issue dated August 2026 or later. At the November 2026 close the plan
contains five eligible months, one full quarter and no full year for these
flows. A missing or ambiguous header leaves a gap in that plan. The
Arkhangelsk and Tyumen alternatives each count once per period. An
unqualified source row leaves its perimeter unresolved. See the
[escrow calendar](cbr-escrow.md#publication-calendar).

The records snapshot carries rejection details and the source digests. The source ordinals in
the observation file refer to admitted inputs. The edition index and
`coverage.json` both carry the list of rejected issues with their digests.

## Publish and reopen a confirmed set

The default public directory is `wiki/regional-mart/`. Incomplete results
go under `partial/`. The core profiles add `ru-core/` or `ru-core-escrow/` under the corresponding
directory. Each public set contains just the three workbooks. A failed
strict request (`allow_partial=False`) or an empty selection supplies no new
books. Keep the last complete edition until a complete replacement is ready.

Use `result.manifest["missing"]` for absent sources and
`result.manifest["warnings"]` for notices. `result.snapshot_id` identifies
the result. The workbook index refers to the input snapshot. The private
edition retains its completion marker, checksum index, coverage and
compressed observations including calculation evidence. Read through the
SDK to select a confirmed edition during concurrent publication.

```python
with DataSpace.open(root, mode="rebuild") as space:
    same_inputs = space.run("regional_mart", snapshot_id=snapshot)
    if same_inputs.downloads():
        reopened = space.open_result("regional_mart", same_inputs.run_id)
        with space.export_zip(reopened) as bundle:
            print(bundle.path)  # copy or download before leaving this context
```

The archive contains just the three books of that run. Use
`include_coverage=True` to include the coverage report. Replay pins the
input composition, calendar, registry and profile. Keep the whole closed
root, including its hidden state. A standalone XLSX cannot reconstruct
source revisions.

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
