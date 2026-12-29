# DataSpace operator guide

See [Running and qualifying statistical routes](statistical-routes-completion.md) for compact population CSV, fiscal calculations, regional profiles and offline replay.

See [Build, verify and deliver a data selection](operation-transitions.md) for goal planning, result roles, model snapshots, transient files and ZIP delivery.

One resolved data root is the only storage address a managed call needs.
The caller selects a series, time window, material purpose or product.
The registered domain owns the collection and slot. The store allocates the
source revision, representation build and product edition.

## Open a profile

```python
from pathlib import Path
from stratbox.sdk import DataSpace

root = Path("stratbox-data")
DataSpace.initialize(root)
with DataSpace.open(root, create=False) as space:
    print(space.incoming("cbr.household_lending.mortgage_debt", create=False))
    print(space.incoming("fns.sme"))
    print(space.routes.resolve("cbr.reporting_forms.f101"))
```

Open an empty directory or an existing initialized profile. A new root may also
contain only pre-staged `originals/` and `regional-archive/` directories.
See [regional workbooks](regional-mart.md) for eligible inputs. A first
open with `create=True` initializes the catalog in `_registry/` and local
state in `.stratbox/`. Opening a profile leaves unused collections and output
roles absent. In this example `DataSpace.open(..., create=False)` requires an
existing profile. The separate `create=False` on `incoming` previews a path.
Only the SME call creates a manual delivery directory.

The generated Colab clients use
`/content/stratbox`. A notebook server can supply a persistent directory.
A desktop host passes its resolved business data directory directly. Keep
the host's installation, process and environment directories separate.

| Root | Content | Selection |
| --- | --- | --- |
| `_registry/` | Compiled routes, dictionaries, mappings and model editions | Manifest identity or edition token |
| `originals/` | Direct manual deliveries and confirmed publisher bytes | Collection, issue, physical slot, revision |
| `readables/` | Reviewed machine-readable transcriptions with anchored evidence | Source, profile and observation scope |
| `records/` | Source-specific observations and evidence | Collection, year and issue filename for dated series |
| `universe/` | Shared database and economic integration snapshots | Pinned records, model, mappings and dictionaries |
| `wiki/` | Derived workbooks, views, marts and rendered reports | Current product or named profile, separate partial results and marker-bound regional editions |
| `.stratbox/` | Retained originals, local ownership, journal, job state, staging and run manifests | Managed by the runtime |

The three source trees mirror publisher provenance. They start with
`<russia|world>/<authorities|corporate-disclosures|surveys>/<publisher>/<collection>`.
An original goes directly into its collection with the publisher's filename
and casing. A single `cbr.household_lending.mortgage_debt` download writes
`originals/russia/authorities/cbr/household-lending/02_14_Debt_mortgage.xlsx`.
The partition, slot and revision are catalog coordinates. They add no folders
below the collection for an original.

For example, consider an SME delivery for 10 November 2026.

| Purpose | Example |
| --- | --- |
| Place the publisher file and find its visible copy after acceptance | `originals/russia/authorities/fns/sme/supplier.json` |
| Read that exact revision after another delivery | `space.read(result.original_ref)` |
| Reopen the extracted table | `records/russia/authorities/fns/sme/2026/2026-11-10.csv` |

### Record filenames

The default for a dated issue adds one year directory below the collection.
The statistical profiles below can supply their own filenames and periods.
The filename retains the issue's calendar precision. Read the observation period
from the rows. One publication
can include a long history of economic periods.

| Case | Example relative to `records/russia/authorities/` |
| --- | --- |
| Escrow issue of 1 July 2022 | `cbr/project-finance/2022/2022-07-01.csv` |
| Monthly KEP2 workbook | `rosstat/short-term-indicators/2026/main-workbook-2026-09.csv` |
| Population bulletin | `rosstat/population-municipalities/2024-01-01_POPULATION.csv`, `2024-01-01_POPULATION-MUN.csv` and `2023_POPULATION-AVG.csv` |
| Population estimate | `rosstat/population-municipalities/2025-01-01_POPULATION-OP.csv` and `2025-01-01_POPULATION-MUN-OP.csv` |
| Several forms in one collection | `cbr/reporting-forms/2026/form-0409101-2026-04-01.csv` |
| Bank office capture in UTC | `cbr/service-network/2026/bank-offices-2026-10-12T231112Z.csv` |
| Undated rolling source | `cbr/funding/dep-corp.csv` |

If several slots share a collection, the slot prefixes each filename.
Additional tables and parts carry their own suffix. The primary table's
first part has no technical suffix. For a non-calendar release identifier,
the file uses its slot and a portable token. Captures preserve subsecond
precision where supplied. The full issue, table and exact build remain in the
catalog.

The same current record is returned by `space.resolve`, folder selection and a
year ZIP for a corrected release. Reopening a frozen run returns the recorded
bytes. In the integrated database, evidence includes the public `path` and
the exact version `key`. Existing spaces retain previously written files and
pins. A new calculation publishes its dated CSV without moving old files.

### Technical tables and workbooks

A reporting form places its CSV and preservation evidence in the same year
directory. For the 1 June 2023 issue of form 101 the two paths under
`.stratbox/technical/russia/authorities/cbr/reporting-forms/` are
`2023/2023-06-01__101__052023b1.csv` and
`2023/2023-06-01__101__052023b1.csv.preservation.json`.
The date comes from the issue. If archive subdirectories contain identically
named tables, a stable suffix derived from the member path distinguishes them.
Keep the CSV and its companion together. A single CSV alone cannot establish
the physical contents of the DBF.

A standard complete banking workbook appears at
`wiki/banking-forms/CBR_0409135_LEGACY.xlsx`. A named scope such as
`north` adds `north/` under the product. Partial books go under
`partial/`, followed by the scope where applicable. Publishing a smaller
set withdraws superseded files from the same current set. The regional mart
exposes only the three current workbooks. Verification metadata and historical
editions are private. Standard scopes use the product folder. Custom selections
use a stable readable scope so a different selection cannot overwrite them.

The store checks the whole proposed membership before switching its catalog.
External file browsers can see individual replacements during a write. Use
the returned references or a confirmed snapshot for a consistent selection.
Opening a past result can materialize private historical copies and leaves
the current public edition in place.

### Move previous publications to the shorter paths

Existing receipts remain readable in their original layout. To preview changes
in one existing root, run the following in a notebook with the current SDK.

```python
with DataSpace.open(root, create=False, mode="offline") as space:
    for item in space.audit_layout():
        print(item.state, item.path, item.relative_path, item.reason)
    moves = space.migrate_layout()
    for change in moves:
        print(change.state, change.key, change.relative_path, change.reason)
```

`project` identifies the current edition. `archive` identifies a historical
member retained under its immutable key. The plan exposes the old path in
`source_path` and the proposed destination in `relative_path`. Resolve any `conflict` first by
preserving and checking the local file. After review, apply the change with
the following call.

```python
with DataSpace.open(root, create=False, mode="offline") as space:
    moves = space.migrate_layout(apply=True)
```

The operation checks receipts, retained bytes and destination names again.
A case-only collision in any path component blocks the move, including on a
case-sensitive filesystem. A conflicting destination takes precedence over a
missing public source copy. A successful move creates only current views and
keeps old run manifests and snapshots intact.

After an interruption, `pending` identifies an unfinished move already recorded
in the catalog. Audit and preview leave it untouched. Run
`space.migrate_layout(apply=True)` in the same session to resume, or reopen
the root for automatic recovery. The operation withdraws verified old copies
after publishing their replacements. A local edit at a superseded name after
the catalog switch stays on disk for review. Check it before manual cleanup.

The audit covers the public layout. Historical objects require separate
verification. Copy the entire data root, including `.stratbox/` and `_registry/`,
when transferring managed history to another computer.

## Accept a delivery

The method `space.incoming(target)` creates just the requested collection
and its parents and returns the collection itself. Copy files there directly.
For a publication with insufficient date evidence,
use the optional issue directory returned by `space.incoming(target, issue)`.
An issue supplied to a query normally filters dated files. For the primary
KEP2 workbook, the operator can declare the month of an undated native file.
Copy under a temporary name ending in `.part` and rename once complete.
The intake process leaves supplied files in place. It skips already managed
copies, temporary files and hidden files. It checks consistency of dates
and rejects conflicting candidates for the same issue.

| Input | How to place or acquire it |
| --- | --- |
| FNS SME | Place the publisher JSON in `fns/sme/`. All rows must agree on `stat_date`. |
| FNS 1-YUR | Place the workbook or publication archive in `fns/1yur/` with a dated name, or in `fns/1yur/2026-11-01/` to declare the issue. The issue is the first day of the month. |
| Rosstat KEP2 | Place `KEP2.xlsx` in `rosstat/short-term-indicators/` and set `issue="2026-09"`, or supply `2026-09.xlsx`. |
| Rosstat socioeconomic reports | Put `osn-08-2026.pdf` in `rosstat/socioeconomic-russia/` or `info-stat-06-2026.zip` in `rosstat/socioeconomic-regions/`. Use the corresponding `report` or `regional_archive` asset. |
| Reporting form 101 | Place `101-20260401.zip`, `.rar` or `.dbf` in `cbr/reporting-forms/` or `cbr/reporting-forms/2026/`, or request the date online. |
| Bank offices | The online capture goes directly to records. An offline HTML or CSV needs a UTC capture such as `c20261012t231112z.html` or an explicit `observed_at`. |
| Territorial offices | Place `territorial-offices.xlsx` under the issue returned for `cbr.service_network.territorial_offices`. The workbook date must agree. |
| Escrow | Preserve the publisher name, for example `01112026.xlsx` or `escrow_01112026.xlsx`, under `cbr/project-finance/`. |
| Ministry of Finance | Preserve publisher names such as `Prilozhenie_3_dannye_109-111_demo_mes.xlsx` in `minfin/fedbud/`. The domain distinguishes monthly, quarterly and annual attachments. A document identifier can stand in for a missing publication date. |
| Frank RG | Use the original report names in the folder for the selected family, for example `space.incoming("frg.express.issuance")`. |

### Optional naming of originals

By default, the published original keeps its filename and extension. Choose
one method for the space or pass a mapping of exact target or publication IDs.
An unlisted source retains its name. For a prefix method the default prefix
is the registered slot. A custom prefix may also be a per-source mapping.

| `original_naming` | Output for `01072022.xlsx` with prefix `escrow` |
| --- | --- |
| `original` | `01072022.xlsx` |
| `year` | `2022.xlsx` |
| `month` | `2022-07.xlsx` |
| `day` | `2022-07-01.xlsx` |
| `prefix-year` | `escrow-2022.xlsx` |
| `prefix-month` | `escrow-2022-07.xlsx` |
| `prefix-day` | `escrow-2022-07-01.xlsx` |

```python
methods = {
    "rosstat.short_term_indicators": "month",
    "rosstat.socioeconomic_russia": "prefix-month",
    "rosstat.socioeconomic_regions": "prefix-month",
    "minfin.fedbud.annex3.monthly": "prefix-day",
}
prefixes = {
    "rosstat.socioeconomic_russia": "SEP",
    "rosstat.socioeconomic_regions": "SEP",
    "minfin.fedbud.annex3.monthly": "budget",
}
with DataSpace.open(root, mode="offline", original_naming=methods, original_prefix=prefixes) as space:
    space.admit("rosstat.short_term_indicators", issue="2026-09")
    space.admit("rosstat.socioeconomic_russia", asset_id="report")
    space.admit("rosstat.socioeconomic_regions", asset_id="regional_archive")
```

With a fixed KEP2 name, supply the month for each new workbook. For manual
budget files without a date, use a declared issue folder or call
`space.capture(target, "2026-11-12", path.resolve())` with the known release
date. For registered Ministry of Finance downloads, the attachment's dated
issue may be its modification date. A document ID alone does not establish
a calendar date. A method requiring more precision than the issue provides
raises an error. For undated endpoints choose `original`.

Choose a precision that separates issues. Two distinct dates mapped to
one month's name will cause a conflict. Corrections of the same issue
remain versioned. Changing the setting affects new publications. Existing
files stay in place. A renamed manual upload remains alongside its published
copy. The original source name is retained in `ref.metadata["filename"]`.
Extracted DBFs retain their names by default. When several issues contain
`NAMES.DBF`, open the space with `extracted_naming="dated"` and run
`dbf_csv` with `save_dbf=True` to obtain names such as
`2023-06-01__101__NAMES.DBF`. This setting leaves the name of the
downloaded archive unchanged.

For a shared collection, the declared physical slot or the publisher's name
disambiguates the file. A publication with multiple assets can require an
`asset_id`. Use `space.inspect(target)` for the bounded list of candidates
and `space.inventory(target, role="records")` for confirmed files.
Repeated deliveries of identical bytes reuse stored content. Within the
same issue, the last confirmed delivery wins. If a publisher restores its
first file after a correction, the next read returns that first revision
again. Existing snapshots still select the exact revision they pinned. Move conflicting
manual copies out of the scan scope after choosing the correct delivery.
Keep accepted files and receipts under store control. If an unrelated file
already occupies the destination, publication stops to protect it. Check the
conflict and move the unrelated file aside before retrying.

`ref.relative_path` is the public name. When the publisher corrects a file
under the same name, that path shows the current bytes. Earlier revisions
remain in `.stratbox/`. A reference's immutable `ref.key` identifies the exact
member in the catalog. Keep the reference or run ID and use `space.read(ref)`
or `space.open_result(task, run_id)` for reproducible reads. Opening
`root / ref.relative_path` directly reads the current file at that name.

### A folder with both population channels

Use `space.plan_population_import(directory)` to partition one folder by publisher
identity. Each plan binds the chosen relative paths and rechecks their hashes
at import. Inspect `unrecognized`, `ignored` and the plans' `unresolved` items.
A changed selected file invalidates its plan. Explicit `paths=` on
`space.plan_import` is available for other mixed deliveries too.

Select `regions`, `averages`, `municipalities` or `localities` for a reviewed issue.
Regional counts contain only `region,total,urban,rural`. The two detail roles add
one qualified local name. Import copied statistical CSVs independently with
`space.import_population_records(directory)`. The
[full example](rosstat-data-route.md#population-records) covers direct extraction,
historical selection, replay and conversion of older exports.

## Run and read

```python
with DataSpace.open(root, mode="offline") as space:
    plan = space.prepare("scenario.series.refresh", target="fns.sme",
                         issue="2026-11-10", product=True)
    result = space.run(plan)
    print(result.outcome, result.run_id)
    counters = result.table("counters")
    assert space.read(counters) == space.read(
        "fns.sme", role="records", issue="2026-11-10",
        table="counters", snapshot_id=result.snapshot_id)
    print(result.files())
    run_id = result.run_id

with DataSpace.open(root, create=False, mode="offline") as space:
    exact = space.open_result("scenario.series.refresh", run_id)
    print(exact.files(role=None))
```

Preparation binds the logical request to the current session, route catalog and
policy. Execution resolves the inputs, verifies bytes and records the exact
members. A run can be reopened in another session by task and run ID. A saved
reference or snapshot pins an edition. A fresh query by target selects from
the current confirmed inventory. Specify a table or member when a build has
several files. A missing member in a selected build is an error.

The default mode is `update` with `network="cbr"`. Other publishers require
local material. Choose `network="registered"` to permit the available registered
source methods to use their declared endpoints. Choose `network="offline"` or
`mode="offline"` to prohibit network access. The latter still accepts manual
deliveries. Use `mode="rebuild"` for retained inputs and `mode="refresh"` to
request fresh acquisition where the network policy permits it. A mode cannot
expand the network policy.

```python
with DataSpace.open(root) as space:
    capture = space.acquire("cbr.service_network.bank_offices")
    print(capture.table("offices").relative_path)
    form = space.run("scenario.series.refresh", target="cbr.reporting_forms.f101",
                     issue="2026-04-01")
    print(form.technical_refs, form.records_refs)
```

The purpose determines the role, including for online data. A literal form
acquisition with `space.acquire` retains the source. A form refresh defaults
to CSV plus preservation metadata and then records. Explicit
`retain_original=True` adds the original. The batch `dbf_csv` task accepts
`save_originals=True` and `save_dbf=True` independently. Already retained
originals keep their paths and receipts when the other members are added.
A managed batch defaults to strict conversion (`strict=True`) with partial
coverage allowed (`allow_partial=True`). If a publication is unavailable, the
batch can still return verified pairs from other issues. A conversion failure
blocks the selection unless `strict=False`. A damaged member always
disqualifies its entire issue. Use `allow_partial=False` to require complete
coverage over a closed inventory. The report distinguishes `blocked`,
`no_exports` and `eligible`. Verified issues remain reusable after rejection.
A complete verified conversion can serve subsequent batch and series requests.
Converting a missing or incompatible table still requires a source. See
[data reuse](data-reuse.md) for the selection and preflight rules.
The direct route is memory bounded. Use batch conversion for large deliveries.

For composite work, `space.run("sources_batch", members=[...])`
accepts logical source requests and analytical tasks. Each successful child
retains its confirmed data. A missing required issue fails the aggregate.
An optional gap yields a partial outcome. Inspect the manifest before using
a partial result. The analytical entry points are `frank_rg`, `cbr_originals`,
`dbf_csv`, `banking_forms`, `kep2`, `escrow_history`, `industry_apk` and
`regional_mart`. See [notebook task routes](notebook-task-routes.md) for
task parameters and progress. The regional mart accepts the native escrow
workbook, SME JSON and territorial workbook or a pinned set of prepared
regional observations. It verifies all three books and the index before
publishing the delivery marker.

## Verify a group of jobs

```python
with DataSpace.open(root, mode="offline") as space:
    plan = space.prepare("sources_batch", members=[
        {"target": "fns.sme"},
        {"action_id": "kep2", "required": False},
    ])
    review = space.preflight(plan)
    result = space.run(plan)
    print(result.manifest["outcome"])
    for child in result.children:
        print(child.run_id, child.snapshot_id, child.actions())
```

A managed request has a run ID. Its child receipts record the parent ID,
ordinal and plan digest. Use `space.open_result("sources_batch", run_id)` to
inspect a confirmed group after reopening the root. Call
`space.open_batch_child(run_id, ordinal)` with the original zero-based member
position to inspect one verified result. An interrupted batch exposes
`batch_run_id` on its exception. Recreate the same plan
in that session before calling `space.resume_batch(plan, run_id)`. This
validates prior receipts and checks today's inputs again. Reconcile any
unknown effect separately before attempting further work.

Use `StrategyBox` for the catalog action `cascade.sources.refresh`.
That action compiles one graph. The managed batch can also coordinate
independent analytical jobs. Reopen verified managed receipts
by their original task name and run ID. Earlier receipts without output-use proof
remain available for audit. Select their qualified members explicitly or rebuild.

## Integrate records

```python
with DataSpace.open(root, mode="offline") as space:
    result = space.open_result("scenario.series.refresh", run_id)
    economy = space.universe
    reference_editions = economy.install_references()
    snapshot = economy.integrate(result.records_refs)
    print(snapshot.snapshot_id, snapshot.rows, snapshot.unmapped)
    print(next(iter(economy.observations(snapshot.snapshot_id))))
```

The local engine uses `universe/economy/database/economy.sqlite3`.
Integration accepts confirmed source CSV members, retaining source row
identity and provenance. The first pass above preserves the source rows.
Promotion to common facts requires reviewed semantics. Register the
`dictionaries`, `mappings` and `models` with `economy.register(kind, name, document)`.
Pass the returned tokens as `dictionaries`, `mappings` and `model` to
`integrate`. A dictionary installs a reference edition. A mapping specifies
how source identities relate to an entity in time. A model specifies the
target, metric, measure, unit, scale and measure kind. Equal values on the same
coordinate share a fact with multiple contributors. Inspect
`economy.conflicts(snapshot_id)` for disagreements and
`economy.evidence(snapshot_id, fact_id)` for contributors. Strict integration
rejects partial inputs, unmapped rows and conflicts.
The [executable integration cases](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/tests/integration/space/test_universe.py)
include versioned mappings, changing definitions and competing sources.

## Download a selection

```python
with DataSpace.open(root, mode="offline") as space:
    selected = space.folder("records/russia/authorities/fns/sme")
    with space.export_zip(selected) as download:
        print(download.path, download.sha256)
        # Transfer the file to the caller while the context is open.
```

A folder freezes the registered files visible when selected. For an originals
collection, a fresh selection includes one current file per publisher name.
An explicit tuple of verified file references can replace the folder. When
two selected revisions share the same public path, only their ZIP entries
gain extra directories to distinguish them. The export expires on context
exit. Delivering an archive never adds a data role or changes a source revision.

## Operation and transfer

Use one writer per profile. Close the space before copying the entire root,
including hidden state, to a different absolute path. Reopen with
`create=False` and verify the saved run there. An uninitialized nonempty
directory is rejected. For old unregistered folders, initialize a separate
empty profile and inventory one publisher target at a time.

```python
with DataSpace.open(root, mode="offline") as space:
    migration = space.plan_import("fns.sme", "former-sme-deliveries")
    for item in migration.items:
        print(item.name, item.issue, item.status, item.sha256)
    if not migration.unresolved:
        report = space.import_originals(migration)
        print(report.manifest["reconciliation"])
```

The preview reads an independent tree of at most 10,000 entries and
16 GiB. Each supported original is limited to 256 MiB. Supply
`issues={"relative/old-name.xlsx": "2026-11-01"}` when an old file lacks
a date. Dates in the content still take precedence over a contradictory
claim. The import checks the inventory a second time, verifies each
admitted copy against its digest and preserves the former files. Exact
duplicates and known originals reuse content. Ambiguous or changed
revisions require review. With `allow_partial=True`, import only the
unambiguous set and retain the discrepancies in the partial run.
Recreate old conversions and products from qualified inputs. A file
extension alone cannot establish their provenance.

The profile records additive catalog updates when every earlier route,
coordinate and binding is preserved. Changes to existing routes require
explicit migration. Retain the managed route manifest unchanged.
This local profile relies on filesystem locks, stable
paths and SQLite transactions. Verify those properties on the actual volume
before using a shared mount. Separate profiles can operate independently.

The low-level `StrategyBox` action API remains available for explicitly
addressed work. Use `DataSpace` for automatic placement. A source route
defines an address. Each domain's actual interpretation, accepted formats
and analytical coverage still depend on the registered methods.

### January office density with an offline denominator

Use the territorial publication, never a bank capture. Select a January regional stock from
the bulletin or operational channel. The regional member can be retained independently.
The comparison matches a dated regional perimeter, rejects duplicate or absent components
and zero denominators, and excludes mobile units on both sides of 1 April 2022.

```python
method = "regional.stationary_offices_per_100k"
query = dict(scope={"coordinates": [{"date": "2024-01-01", "entity": region_id,
                                    "perimeter": perimeter_id}]},
             offices=territorial_ref, population=regional_ref)
result = space.stationary_offices_per_100k(**query)  # value only
saved, = space.build(method, output="records", **query).primary()
rows = space.open_records(saved)["rows"]
wiki = space.build(method + ".table", reference=saved)
```

A direct `space.build(method + ".table", **query)` omits derived file retention.
Alternatively supply the exact ID of a complete derivation via `snapshot_id`.
A saved derived CSV carries period, regional entity, perimeter, stationary count,
persons and rate. Its checked receipt pins the inputs and comparison scope.
