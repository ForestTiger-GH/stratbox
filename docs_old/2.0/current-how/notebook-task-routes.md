# Explicit analytical tasks through the shared executor

Shared Jupyter binds its standard personal settings before loading host
providers. The kernel, file and directory identities stay pinned across the
Git read, host activation, preview and execution. The standard route assumes an isolated home and protects both the
personal file and the private work directory. In step 3 a preview
requires reading only. A new shared delivery checks the declared writing
capability before running and validates the receipt afterwards. Step 6 shows
saved diagnostics in the same kernel without opening another session.

The analytical catalog resolves one handler for each task. Its application
profiles use ordinary SDK Actions and the same preparation, acceptance and
execution service as other callers. Controlled verification distinguishes
complete task obligations from an individual primitive entrance.

Source competence, accepted input authority, product completeness and delivery
are separate obligations. A technical archive can preserve an unknown layout;
a scientific result requires the exact source and method qualifications for its
selected scope.

## Contents

1. Task selection — choose one complete application goal or primitive entrance.
2. Exact inputs — preserve acceptance across separate calls.
3. ZIP delivery — export a published selection or verify a separate technical package.
4. Verification limits — distinguish controlled routes from publisher coverage.
5. Run results — inspect coverage, delivered products and interrupted runs.

## 1. Source and calculation tasks

Use `stratbox.sdk.DataSpace` with a single data root. A generated notebook
uses `/content` in hosted Colab. Other environments supply one approved root.
A sixth, optional diagnostic step reports the last attempt in the same
kernel, even if source loading in the second step failed. Policy selection,
file discovery, location, permissions, reading, syntax and required settings
have separate results. A permission failure lists all available directory
and file findings before any file contents are read. The diagnostic cell
uses only the in-memory report. Shared access
depends on the resolved root and the intended action. Only a verified
receipt confirms publication.
The Workspace cell opens the catalog.
Data folders appear as the selected task writes files or prepares a manual
upload. A printed source path can be a preview. To create just one directory
for an upload, use `workspace.incoming(target)`. To view the same path without
creating it, use `workspace.incoming(target, create=False)`. Place the files
there before running the next cell. The SDK resolves both reads and writes
from the selected domain, source, issue and representation.

For a shared directory, the host calls
`stratbox.sdk.notebook.install_location_resolver(resolve)` once before starting
the kernel. The callable takes a RootRequest with the task, action and optional
run ID. It returns the admitted SharedRoot. The client freezes the selection
and checks the binding again before a new operation. Restart the kernel to
change the resolver. Approve unmanaged originals by relative path, byte count
and SHA-256 through MANUAL_INPUTS after preview. Verified releases remain
the normal source for subsequent tasks.

Run this example once to see the manual destination. Supply the form
at that location and repeat the example to convert it offline.

```python
from stratbox.sdk import DataSpace

with DataSpace.open("stratbox-data", create=True, mode="offline") as space:
    source = space.incoming("cbr.reporting_forms.f101") / "101-20260401.dbf"
    print(source)
    if source.is_file():
        result = space.run("dbf_csv", form_codes=("101",), dates_override=("2026-04-01",))
        print(result.run_id, result.manifest["outcome"])
        print(result.files(role="technical"))
```

The same `run()` accepts all eight task keys, including `regional_mart`. `submit()` returns a
handle for progress, cancellation and result retrieval. See
[Analytical parallelism](analytical-parallelism.md) for the shared execution
profile and notebook builder.

The [availability and reuse guide](data-reuse.md) covers local previews,
publisher checks, new editions and [DBF transfers](dbf-readables.md).

In Settings, choose `RUN_MODE` and edit the domain arguments in `OPTIONS`.
The source folders below come from the registry. A manual file becomes
eligible for data-space reads and downloads after validation and publication.
For a fresh network acquisition the task uses the registered source policy.

| Task | Selection and input | Published output |
| --- | --- | --- |
| `frank_rg` | Put publisher files in their displayed report-family folders. Select all 14 families by default or set `expected_families=("frg.express.issuance",)`. | Selected reports in `originals/`. Manually supplied files remain in place. |
| `cbr_originals` | `source_ids=None` selects fixed workbook URLs. Use `source_ids=("cbr.household_lending.mortgage_debt",)` to download one workbook. | Exact publisher workbooks directly in their collections, for example `originals/russia/authorities/cbr/household-lending/02_14_Debt_mortgage.xlsx`. |
| `dbf_csv` | A nonempty `dates_override` supersedes both bounds. Pair `form_codes=("101",)` with `dates_override=("2026-04-01",)`. For local files use names such as `101-20260401.dbf`, `.zip` or `.rar`. Exact pairs and reviewed calendars define the expected grid. Enable `probe_missing_selected_forms` to try unlisted expected issues. | Technical CSV and preservation evidence in `.stratbox/technical/`. Enable `save_originals` to retain the publisher delivery or `save_dbf` to retain DBF members. |
| `kep2` | Put a KEP2 workbook such as `2026-09.xlsx` in the displayed Rosstat folder. Set `issue="2026-09"` to replay a retained issue. Use `ORIGINAL_NAMING = "month"` for an issue-based name. | Monthly workbook with eleven indicators and an optional long CSV (`include_csv=True`) in `wiki/`. |
| `industry_apk` | Set a date tuple per family in `issues`. A missing or empty tuple uses discovery for that family. Preserve the publisher names `01_05_A_Debt_corp_YYYYMMDD.xlsx` and `01_04_A_New_loans_corp_YYYYMMDD.xlsx`. | Four regional workbooks in `wiki/` for the default debt and issuance selections. Each series has a published total and calculated APK. |
| `banking_forms` | Map each selected form to `(namespace, registration_id, display_label)` triples in `subjects_by_form`. Use matching date bounds for one issue. Local form files follow the DBF naming rule above. | Source tables under `records/` and one workbook per supported form in `wiki/`. |
| `escrow_history` | Select `issues=("2026-06-01",)` and use the publisher name `01062026.xlsx` for local input. `issues=()` requests discovery. | One CSV per issue in `records/russia/authorities/cbr/project-finance/YYYY/` and ten measures across territories in a `wiki/` workbook. |

These seven notebooks have the same two settings. `ORIGINAL_NAMING = "original"`
keeps publisher names. Choose `year`, `month`, `day` or a prefixed variant
such as `prefix-month`. With a prefixed method, `ORIGINAL_PREFIX = None` uses
the slot. A custom prefix such as `"escrow"` yields `escrow-2022-07.xlsx`.
The [operator guide](data-space.md) lists per-source settings and date rules.
Leave undated fixed URLs on `original`. An ambiguous date or unrelated file
at the destination blocks publication.

For example, the escrow input `01072022.xlsx` produces
`records/russia/authorities/cbr/project-finance/2022/2022-07-01.csv`.
Use `ZIP_FOLDER = "records/russia/authorities/cbr/project-finance/2022"` with
`DOWNLOAD_ZIP = True` to export the year's registered files.

For `cbr_originals`, leave `ZIP_FOLDER = None` to export the selected run.
The SDK equivalent, `space.export_zip(result)`, includes
`collection_report.json` with expected and processed counts, exact member
paths, hashes and reasons for gaps. When `allow_partial=False`, any missing
workbook blocks run export. To recover independently verified files from
a failed run, select `space.export_zip(result.original_refs)` explicitly.
This produces a file selection without a collection report.

When checking or refreshing the publisher, the preview lists manual
admission before the network action. A newer workbook can replace the
visible copy. The registry retains both revisions. A rejected local file
still allows the publisher check and blocks replacement at the occupied
path. Check the source row's `manual` and `stage` fields for the reason.

For escrow, discovery within inclusive bounds gives an observed index window.
With `regions_mode="latest"`, the latest requested issue supplies geography
even for a partial workbook. `custom_regions` accepts unique publication names.
For industry books `geography_policy="as_of"` requires `geography_date`.

Forms 101, 102, 123 and 135 use `cbr.bank.registration`. Form 802 uses
`cbr.banking_group.registration` and form 805 accepts both namespaces.

Physical fields for forms
134 and 803 remain available independently of their unsupported financial
models. DBF export preserves technical fields and deletion evidence without
asserting their economic interpretation.

Escrow issues from 2026-08-01 identify released-account counts and amounts as
monthly. Earlier issues provide cumulative values with an unspecified starting
date. The ten-sheet workbook carries that change in its period labels and
preserves the published average and weighted interest-rate distinctions.

KEP2 prepares the monthly view once in `scenario.kep2.render`. Bind an exact
accepted dataset and declare an `ExpectationSet` for the requested
representations. The scenario runs each format in its own branch and records
retained representation coverage. The analytical task's source indicator
coverage and named delivery receipts answer separate questions. Direct
callers can also request named destinations in the scenario.

A bank form and a consolidated group form keep different subject namespaces.
Select bank and group registration numbers independently in a mixed run. Equal
numeric registration tokens remain distinct in interpretation and output.

### 1.1. Regional workbooks

The eighth client, `Stratbox_Regional_Mart.ipynb`, combines source families.
In Jupyter select one persistent data root. In Colab save the closed root,
including hidden state, before ending the session if the history must survive.
The regional client previews the manual input folders without creating them.
Supply historical CSVs through the separate import cell. A local corpus root
or an unpacked CSV directory can be selected in `ARCHIVE_FOLDER`.

```python
from pathlib import Path
from stratbox.sdk import DataSpace

root = Path("stratbox-data")
folder = None  # Set this to a local archive directory only when importing history.
if folder is not None:
    with DataSpace.open(root, mode="offline", network="offline") as space:
        space.import_regional_archive(folder)

with DataSpace.open(root, network="cbr") as space:
    result = space.run("regional_mart", profile="ru-macro", prepare="missing", allow_partial=True)
    books = result.downloads()
    print(result.outcome, result.run_id, books)
```

`cbr` limits source requests to the Bank of Russia. Set `NETWORK="offline"`
to use local files only. In an environment with broader data access,
`registered` permits other registered publishers. The notebook runs the
build synchronously. Review coverage and outstanding inputs in the workbook
index or the warnings in the run manifest. Missing historical bank observations
remain blank in the standard projection.

To rebuild a delivered selection from the same root, use its snapshot.

```python
if books:
    with DataSpace.open(root, create=False, mode="offline", network="offline") as space:
        replay = space.run("regional_mart", profile="ru-macro",
                           snapshot_id=result.snapshot_id, allow_partial=True)
        print(replay.outcome, replay.downloads())
```

For the existing output alone, call `space.open_result("regional_mart", result.run_id)`.
See [Regional mart](regional-mart.md) for profile definitions and the separate
fixed-interval diagnostic route.

## 2. Carry exact accepted inputs between calls

The standalone examples in `examples/notebook_tasks.py` expose
`task_request()` and `FULL_TASK_ROUTES` for callers composing primitive
Actions or testing individual application functions. These examples allow
explicit inputs and destinations. The data-space API supplies the paths
internally for the generated notebooks.

Select the exact accepted occurrence when reusing scientific evidence across
calls. Equal content alone does not establish authority. A caller can keep the
accepted reference after closing its result and bind it as an ordinary input:

```python
from stratbox.shared.data.history import RevisionPolicy

with box.invoke("scenario.series.refresh", target=source_id,
                inputs={"material": original, "issue": issue}) as extracted:
    accepted_issue = extracted.accepted_use("dataset")

request = task_request("escrow_history", inputs={
    "datasets": (box.evidence.bind(accepted_issue),),
    "policy": RevisionPolicy(),
})
with box.run(box.prepare(request)) as history:
    print(history.outcome)
```

The snippet assumes an active box, supplied original material, a supported
source/issue and a successful extraction. For several issues, supply their exact
accepted references in the `datasets` tuple. Revision resolution already
constructs the history; the route validates that result directly and does not
merge its own singleton output again. Conflicting revisions require a policy
with an explicit competent ordering basis.

## 3. Download a published selection

A ZIP is a temporary delivery. The notebook keeps `DOWNLOAD_ZIP = False`
by default. Set it to `True` for the run's primary selection. To download a
folder, set `ZIP_FOLDER` to its path relative to the data root. Use
`ZIP_MEMBER_IDS` for an explicit subset of full relative paths. The Results
cell holds the temporary file open for the browser. Run
`download_session.close()` after the transfer finishes.

```python
from zipfile import ZipFile
from stratbox.sdk import DataSpace

with DataSpace.open("stratbox-data", mode="offline") as space:
    folder = space.folder("technical/russia/authorities/cbr/reporting-forms")
    print(len(folder.members), folder.size)
    ids = [ref.relative_path for ref in folder.members if ref.member.endswith(".csv")]
    if ids:
        with space.export_zip(folder.select(member_ids=ids)) as download:
            with ZipFile(download.path) as archive:
                print(archive.namelist(), download.sha256)
```

A folder freezes the files visible at selection time. An originals collection
includes the current revision of each registered publisher name. Passing
the whole folder preserves paths relative to it. Passing a run's
`result.selection` includes the precise members pinned by that run, including
its published inputs. Only explicitly selected revisions sharing the same
public path require extra directories inside the ZIP. An export verifies
ownership and file identities, then removes its temporary file on context
exit. Source revisions and wiki editions
remain unchanged.

### 3.1. Independent inventory for an explicit technical package

The following standalone Action checks an authored package obligation.
Its `destination` is a storage provider key supplied to the underlying Action.
Generated notebooks use the optional delivery described above.

`scenario.archive.originals` accepts either explicit `members`, a qualified
publication `selection`, or the supported source-check entrances. A direct URL
uses the original obtained by source check once. An index source checks and
acquires its selected assets. Neither route interprets scientific tables.

The required `expected` input is an `ExpectationSet` authored independently of
the successful physical members. Its keys use kind `archive_member` with a
single `name` coordinate. Optional members and alternatives retain their normal
coverage semantics. For original names that repeat across issues, supply
explicit safe names such as `2026-01/table.xlsx`.

```python
from stratbox.shared.data.expectations import ExpectationSet, MemberKey

expected = ExpectationSet("selected-originals", "independent-request", required=(
    MemberKey("archive_member", "selected-originals", (("name", "original.xlsx"),)),
), closed=True)
request = task_request("cbr_originals", inputs={
    "members": ({"name": "original.xlsx", "material": original},),
    "expected": expected,
    "destination": "archives",
})
with box.invoke(request) as archived:
    print(archived.outcome, archived.output("assessment").status)
```

The archive manifest binds each original byte identity. Its `coverage` compares
the independent expected names with the composed archive. A missing required
member remains partial; an open expectation remains unknown. Successfully
retained originals and their confirmed receipt survive that limited coverage.
The scope of a complete archive is its requested inventory, not the publisher's
unobserved universe. Optional named delivery produces a separate receipt.

## 4. Controlled and publisher verification remain separate

`tests/integration/notebook_tasks/` verifies the complete application obligations,
including actual output artifacts, initial membership, version conflicts,
different publication cadences, accepted reuse and explicit partial outcomes.
`tests/integration/standard_routes/test_notebook_task_equivalents.py` separately
checks the seven primitive entrances. Passing a single formula, DBF export or
form refresh does not establish its larger analytical task.

`scripts/installed_examples_smoke.py` qualifies these full task cases against
both installed distribution routes, verifies module origins and keeps a separate
outcome per task profile. Controlled data establish the stated mechanics and
artifact semantics; they do not establish every publisher's historical layout
or a complete production workload. The standalone 20-example runner preserves
its earlier limited profile evidence. The SORS CLI uses `--as-of` to select
the native corporate observations required from each eligible workbook before
building the model. `corporate_model_period` returns the qualified native model
input with the available-period inventory, exact source coordinates and formula
evidence. The standard extraction route builds the generic observation history.
The standalone 01_05_A interpreter owns its independent legacy grid. The SORS CLI check is distinct from the
successful strict numerical and crosswalk/product checks in the installed gate.

`sources.describe()` reports the authored calendar, revision competence,
scientific limits, qualification rules and retained entrances.
`sources.readiness()` pages declaration and exact engineering verification
scopes. These declarations do not establish accepted scientific authority;
`preflight()` separately checks the actual runtime providers and selected plan.


## 5. Inspect a run result and its deliveries

A version 3 manifest records the request, its normalized identity, the build,
the covered source units, the required products and the retained effect proof
for each confirmed delivery. A group has a named source and a closed or open
inventory. Closed groups report an expected count and remaining units. Open
groups report their known units and keep the total unknown. Scientific and
technical processing failures remain attached to their own units.

| Manifest field | Question answered |
| --- | --- |
| `outcome.execution` | Did the requested task succeed, produce a qualified partial result, fail, leave an uncertain effect, or stop after cancellation? |
| `outcome.coverage` | Did the inputs cover the declared inventories independently of delivery? |
| `products[].delivery` | What is the recorded local delivery status of each product? Results also checks whether its file is currently available. |
| `coverage.groups` and `coverage.units_by_group` | Which source units were expected, processed, missing, failed, or left unattempted? |
| `products` and `artifacts` | Which products were required, and which paths and byte identities were confirmed by the effect owner? |
| `physical_work` and `journal` | What did the execution service perform, and where are the underlying facts and diagnostics? |

Each `ref.relative_path` gives the public path relative to the root. Several
revisions may share that path. The immutable `ref.key` identifies one exact
member. Keep `.stratbox/` to retain older copies when a publisher updates an
original under the same name. The manifest's `space_snapshot` identifies
the saved selection. Use `result.downloads()`
for verified main deliveries and `result.files(role=None)` for the complete
published selection. Source and product roles such as `readables` and `wiki`
can also be requested individually. Check execution and coverage before
using a partial result.

Save `result.run_id` as returned. To reopen a completed run, set
`OPEN_RUN_ID` in Settings and run the cells in order. In Python, use
`space.open_result(task, run_id)`. Opening checks the space, the request's
saved selection and the pinned files. Opening a saved run skips calculation,
regional replay and publication. To publish the verified result to an allowed
shared directory, set `RESUME_PUBLICATION = True` with that exact
`OPEN_RUN_ID` and rerun Workspace before Run. `PREFLIGHT_ONLY = True`
verifies the saved run without publishing or exporting it. To start a new
calculation, set `OPEN_RUN_ID = None` and `RESUME_PUBLICATION = False`.

| Mode | Input and computation policy |
| --- | --- |
| `update` | Use qualified retained inputs and check the publisher where the selected source supports it. |
| `refresh` | Request the chosen originals again under the active network policy. |
| `offline` | Use supplied or previously confirmed local inputs with network access disabled. |
| `rebuild` | Recompute offline from retained inputs. |

### 5.1. Move completed state between sessions

Colab's runtime storage is temporary. Preserve the full space before closing
the runtime.

1. Wait for writes and browser transfers to finish. Close an active
   `download_session` and call `workspace.close()`. Record the task, run ID
   and installed revision.
2. Copy the closed local space to durable storage outside the active tree.
   Include hidden `.stratbox/` state, `_registry/`, source files, `universe/`
   and `wiki/`. Verify the copy's checksums. A ZIP of selected products
   contains only those files.
3. Restore the complete space in an empty location, bind the restored
   directory through the host and use the matching core.
4. Set `OPEN_RUN_ID`, run the cells in order and compare the run ID,
   published relative paths and file checksums with the original session.

## Pairing notebooks with a qualified source revision

Run `python scripts/local_release_check.py --report /path/to/check.json --wheel-directory /path/to/dist`
from a clean source revision. Use the resulting report and wheel together.

```shell
python scripts/package_analytical_release.py --report /path/to/check.json \
  --wheel /path/to/dist/qualified.whl --archive /path/to/new-release.zip
```


Use the wheel filename recorded in the report. The output ZIP contains only
the eight portable clients. The adjacent release record and checksums are
for the operator. Publish the exact client bytes that passed qualification.
An ordinary index installation can lack direct URL metadata. Interface
compatibility determines admission. Exact archive hashes are checked
independently when qualifying the release.

Preview releases the root automatically. In normal use the last cell
offers the verified output and releases the root. Repeating Results
reopens the saved selection without acquisition. For interactive inspection
set `KEEP_OPEN=True` and call `close_workspace()` when finished.
A temporary ZIP has a separate lifetime. Close `download_session` after
the browser has finished reading. The next attempt retires the previous offer.
The regional client always closes the root after the run. Use `OPEN_RUN_ID`
for a saved edition. Select `REPLAY` before reviewing a new run to recompute its snapshot offline.
