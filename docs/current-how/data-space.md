# DataSpace operator guide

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

Open a new empty directory or an existing initialized profile. A first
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
| `readables/` | Technical conversions preserving source semantics | Same source address, then build |
| `records/` | Source-specific observations and evidence | Same source address, build and table |
| `universe/` | Shared database and economic integration snapshots | Pinned records, model, mappings and dictionaries |
| `wiki/` | Derived workbooks, views, marts and rendered reports | Product, scope and edition |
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
| Reopen the extracted table | `records/russia/authorities/fns/sme/2026/2026-11-10/statistics/r000001/b000001/counters/part-0001.csv` |

The common collection prefix also anchors technical conversions and records.
For these roles, date partitions carry the publisher's date semantics. Rolling workbooks
use a rolling slot, timestamped captures use UTC, and opaque issue identifiers
have a portable encoded partition. The original issue identifier remains in
the receipt. Ask the SDK for a path instead of building these strings in a client.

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
| FNS 1-YUR | Place the workbook or publication archive in the dated `fns/1yur/2026/2026-11-01/` directory. The issue is the first day of the month. |
| Rosstat KEP2 | Place `KEP2.xlsx` in `rosstat/short-term-indicators/` and set `issue="2026-09"`, or supply `2026-09.xlsx`. |
| Reporting form 101 | Place `101-20260401.zip`, `.rar` or `.dbf` in `cbr/reporting-forms/`, or request the date online. |
| Bank offices | The online capture goes directly to records. An offline HTML or CSV needs a UTC capture such as `c20261012t231112z.html` or an explicit `observed_at`. |
| Territorial offices | Place `territorial-offices.xlsx` under the issue returned for `cbr.service_network.territorial_offices`. The workbook date must agree. |
| Escrow | Preserve the publisher name, for example `01112026.xlsx`, under `cbr/project-finance/`. |
| Ministry of Finance | Preserve publisher names such as `Prilozhenie_3_dannye_109-111_demo_mes.xlsx` in `minfin/fedbud/`. The domain distinguishes monthly, quarterly and annual attachments. A document identifier can stand in for a missing publication date. |
| Frank RG | Use the original report names in the folder for the selected family, for example `space.incoming("frg.express.issuance")`. |

To name the primary Rosstat KEP2 workbook by issue, choose
`DataSpace.open(root, rename_kep=True)` before accepting the workbook.
For example, the September 2026 workbook can be published as `2026-09.xlsx`.
The default preserves the supplied name. The switch leaves Bank of Russia
workbooks and all other sources alone. With the switch enabled, a manual
upload remains intact next to its dated copy. An unchanged upload cannot
implicitly become next month's release.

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
    print(form.readable_refs, form.records_refs)
```

The purpose determines the role, including for online data. A literal form
acquisition with `space.acquire` retains the source. A form refresh defaults
to CSV plus preservation metadata and then records. Explicit
`retain_original=True` adds the original. The batch `dbf_csv` task accepts
`save_originals=True` and `save_dbf=True` independently. Already retained
originals keep their paths and receipts when the other members are added.
A convertible retained pair can be replayed by the series route. The batch
conversion task itself requires the source when it performs a new conversion.
The direct route is memory bounded. Use batch conversion for large deliveries.

For composite work, `space.run("cascade.sources.refresh", members=[...])`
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
The [executable integration cases](../../tests/integration/space/test_universe.py)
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

Do not hand-edit a route manifest. A changed route catalog requires an
explicit migration. This local profile relies on filesystem locks, stable
paths and SQLite transactions. Verify those properties on the actual volume
before using a shared mount. Separate profiles can operate independently.

The low-level `StrategyBox` action API remains available for explicitly
addressed work. Use `DataSpace` for automatic placement. A source route
defines an address. Each domain's actual interpretation, accepted formats
and analytical coverage still depend on the registered methods.
