# Stratbox

© 2026 ForestTiger-GH. All rights reserved. See [LICENSE](LICENSE) for
terms and licensing inquiries.

Stratbox provides standard, composable actions for statistical publications and
numerical data. The same command contracts serve notebooks, applications and
machine clients. Domain records supply the methods and exact rules for each
continuing table series.

## Publisher groups

Use one catalog for all publishers. `russia` covers Russian institutions and
`world` covers other national and international institutions. Groups describe
the issuer, independently of the economy covered by a study. Publisher IDs and
data paths stay unchanged. See [publisher packages](src/stratbox/domains/).

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    domestic = box.domains.list(group="russia")
    international = box.publications.feeds(group="world")
```

With a persistent profile, use `box.publications.status(group="russia")` for
a local view and `box.publications.run(group="world", deliver=False)` for a
limited check. Omit the group for the complete selection. After replacing
the source tree, restart the interpreter and prepare plans again. Keep the
same profile and data roots to continue from retained publication state.

## Publisher monitoring

Use one persistent profile for repeated checks. The index-only feeds keep
one current status per family. Exchange results create verified Markdown
documents in a separate managed data space. The
[monitoring guide](src/stratbox/sdk/publication_monitoring.md) covers the
finite calls, local reads, subscriptions, retries and optional export.

## Economic workbooks

On data tabs the 36 pt return button sits above five 18 pt rows. The first six
rows stay visible while scrolling. Ordinary entries use 16.5 pt rows. All four
books use single-line labels with fixed font sizes, including the contents.

Use `stratbox.sdk.economic_originals.collect_originals` for the first stage alone.
Supply an existing originals folder and a separate empty staging folder. The default
preview inspects retained issues and the available publication indexes. With
`preview=False` the collector stages accepted publisher bytes and reports the previous
and proposed hashes. It never writes to the originals directory. Current workbooks
are rechecked each time. Use `refresh=True` to recheck dated issues too. A separate
host step controls installation. The default scope excludes the optional budget
extension, direct register observations and banking office snapshots.

The Excel stage is offline. `cascade.marts.build` calls `scenario.regional_mart.build`
once, then passes its resolved evidence to `scenario.macro_mart.build`. The national
scenario checks the snapshot, source and evidence digests before selecting Russia.
The diagnostic pilot is available as `scenario.regional_mart.pilot`.
The cascade reads selected records only. It never opens a remote endpoint or
initializes a data space in a plain corpus. Rendering requires XlsxWriter 3.2.5 or later.

```python
import json
from pathlib import Path
from stratbox.sdk.economic_marts import pin_records, build_marts, publish_marts

root = Path("data")
entries = json.loads(Path("approved-inputs.json").read_text(encoding="utf-8"))
snapshot = pin_records(root / "records", entries, through="2026-11", as_of="2026-12-23")
edition = build_marts(snapshot)
for role, product in edition.items():
    audit = json.loads(product["audit"])
    print(role, audit["snapshot"], audit["missing"])
if all(product["complete"] for product in edition.values()):
    paths = publish_marts(edition, root / "wiki" / "2026-11")
```

The selection can be an in-memory list. The example uses a caller-owned manifest.
Each entry names a CSV under `records`. Use its verified availability date, source
identifier, source issue and optional expected SHA-256 digest. These example
coordinates illustrate a small partial selection.

```json
[
  {"path":"national/2026-08.csv","target":"rosstat.short_term_indicators","issue":"2026-08","available_on":"2026-09-10"},
  {"path":"russia/authorities/fns/sme/2025-12-10_SME-REG.csv","target":"fns.sme","issue":"2025-12-10","available_on":"2025-12-11","schema":"regional-archive.v1"}
]
```

| Input | Admission |
| --- | --- |
| Source observations | Default `source-observations.v1`, one full release per target and issue. Use `rolling` for current bank workbooks. Use ISO dates for bank survey and register issues, calendar months for industrial and national releases. |
| Direct FNS captures | `regional-archive.v1` through the dated register rules. |
| Population | Select a single January release per year with the bulletin taking priority. Supply the actual filename, year, `rosstat.population_municipalities` and `rosstat.population.regions.compact`. Historical wide evidence tables require a separate rebuild from the corresponding originals. |
| Managed bank sheets and registers | Use `pin_space_records(space, [(ref, availability_date), ...], through=..., as_of=...)`. Each selected records reference needs a verified receipt. Choose full native worksheets or approved agricultural calculations from one edition. |

The national catalogue combines 31 Rosstat indicators and nine Ministry of Finance
indicators when those sources are selected. Fiscal intervals run from January,
including the reported signed balance. Regional series with a numeric Russia
value in any displayed period join this catalogue. The country row retains its
resolved observations, calculated periods, zeros and gaps. No regions are summed
to create a national total. All frequencies use the same rows, with small and
medium business sections last. The national audit includes the ordered layout,
excluded series and their reasons, native values and reporting units.
The first tab, **Оглавление**, opens with collapsed sections.
Expand a section to see the last populated period and jump directly to a series.
The three national tabs repeat the same sections with expanded rows.

Each data tab reserves hidden A, puts the yellow return link and its matching
clickable rectangle in B1 and freezes rows 1–6. Regional observations start
at C7. National section headings start at B7 and values at E8. Monetary totals
are expressed in billions of roubles. Counts, physical quantities and wages
keep their own units. Number formats show whole absolute values and one decimal
for percentages. Small nonzero values can display as zero. Select the cell to
inspect its underlying number. A blank represents no value.

Use `compress=True` in
`pin_records` for large corpora. Every digest covers the original CSV bytes.
Monthly investment after the change in frequency stays blank. A later selected
release supersedes an earlier value for the same interval. Keep the revision and
cell evidence in the returned audit. The regional edition covers 92 monthly,
90 quarterly and 91 annual measures. The regional evidence includes
`observations.jsonl.gz` and `gaps.jsonl.gz`. Each gap identifies the frequency,
sheet, metric, territorial slot, eligible rows, period, reason and input evidence.

For standalone inspection pass `scenario="macro"` or `scenario="regional"` to
`build_marts`. A standalone national run resolves selected regional records in
temporary storage without opening or writing regional workbooks.
Publication requires both results and a new destination. A partial set
requires explicit `allow_partial=True`. The four Excel files appear together after
readback and digest checks. Audits remain available separately to the caller.

## One notebook per task

Use [a clean notebook](examples/notebooks/) with Python 3.11+ and the libraries
available to its interpreter. In Jupyter choose **Run All**. The host supplies one
confirmed data space. The notebook submits the task, action and optional run ID.
Use a separate kernel for each task. After editing a selection, repeat the
workspace review. A change to the host binding requires a fresh session.

The host can supply trusted HTTPS project URLs in `STRATBOX_GIT_CORE` and
`STRATBOX_GIT_HOST`. For a combined checkout set only the first variable.
Each project follows its default branch unless `STRATBOX_GIT_CORE_BRANCH` or
`STRATBOX_GIT_HOST_BRANCH` selects a branch. Git must be available to Python.
For authenticated access use a read-only personal access token supplied
privately through `GITLAB_PAT_TOKEN` with Git credential-cache available.
Never include credentials in a URL. Each kernel fetches its own source tree
and verifies the Git revisions. A repeat run checks for changes. If a revision
has changed, restart that kernel and run all cells. An explicit `STRATBOX_HOME`
can select a trusted local workspace only when no Git source is configured.
Alternatively place Git options together in an owner-only UTF-8 settings file
selected with an absolute `STRATBOX_SETTINGS_FILE`. Otherwise the preferred
file is `~/keys/stratbox.env`. Only if absent, a unique alternative may be
selected from the documented [search locations](examples/SHARED_DATA.md).
Use mode `0600` for personal settings. In shared Jupyter the exact
`~/keys/stratbox.env` path uses the host's isolation of HOME by default.
Keep `keys` under your ownership with no group or other writes. The notebook
reports HOME and higher owners and modes for information. Direct SDK calls
and alternate paths retain strict checks. A host with managed directories can
install a [launch policy](examples/SHARED_DATA.md#managed-home-directories)
before the kernel starts. The notebook verifies it before reading credentials.
Settings from different files are never combined. An optional pair of
`STRATBOX_GIT_CORE_COMMIT` and `STRATBOX_GIT_HOST_COMMIT` restricts the allowed
branch heads. For a combined tree, pin only the core. Git runs with isolated
configuration and uses the system trust store or the host's GIT_SSL_CAINFO.

For a local host directory use `STRATBOX_LAUNCH=local` with `STRATBOX_HOME`
and an existing absolute `STRATBOX_DATA_ROOT`. A named resource with limited
operations cannot authorize a directory. See [host admission](examples/SHARED_DATA.md).

After any startup failure, execute step 6 in the same kernel. Its report
includes the available permission findings and checks for the selected packages.
Resolve the reported causes first. Blocked checks depend on those packages.
After updating a package, restart the kernel and repeat steps 1–3. A successful
access check does not create a remote file. Only a verified receipt confirms delivery.

Preview with `PREFLIGHT_ONLY = True`. Check the publication status, run ID and
`PUBLISHED_PATHS`. Private working copies support verification and recovery.
A restart is needed if the session has already imported a different source.
Keep addresses and saved output out of the clean templates.

Hosted Colab uses the temporary directory `/content`. A fresh online session can
fetch the pinned public sources. Export results before closing the session.
The notebook does not install or update packages.

## Portable source packages

Use only a trusted workspace. One regular Python package is the portable
unit. For an example package called `stratbox_sample`, choose **one** location.

| Layout | Package path relative to the workspace |
| --- | --- |
| Independent checkout | `stratbox-sample/src/stratbox_sample/` |
| Package copied into the core source tree | `stratbox/src/stratbox_sample/` |
| Whole checkout under the source tree | `stratbox/src/stratbox-sample/src/stratbox_sample/` |

The package includes `__init__.py`, its modules and its resources. Use
package-relative imports and resources. README, tests, docs and project metadata may remain alongside
the source directory in independent and nested repositories. The package is
self-contained and its identity excludes those repository files. One package may supply a host through the existing
`_stratbox_runtime.py` convention with `activate()` and `create_providers()`.
Additional packages remain unloaded until explicitly imported. Duplicates
and ambiguous hosts block startup. Restart the session after moving code.

Jupyter binds the workspace automatically. For a Python application running
from a source checkout, call `stratbox.extensions.activate_sources()` before
creating the first runtime. The application must already import the intended
core checkout. Hosted notebooks skip local source discovery. Core builds and
source exports exclude neighboring packages. Keep separate repositories for
independently developed code.

## One data root

See [Build, verify and deliver a data selection](docs_old/2.0/current-how/operation-transitions.md) for goal planning, result roles, model snapshots, transient files and ZIP delivery.

Use [DataSpace](docs_old/2.0/current-how/data-space.md) for managed source operations,
analytical jobs and products. Opening an empty root creates the catalog and
local control state. Data folders appear on demand. By default only
registered Bank of Russia requests can use the network.

```python
from stratbox.sdk import DataSpace

with DataSpace.open("stratbox-data") as space:
    print(space.incoming("fns.sme"))
```

The call to `incoming` creates just the requested collection. Use
`space.incoming("fns.sme", create=False)` to preview its path. Place the SME
JSON directly in the printed directory. Run the following block with the same
root. The JSON determines its issue date.

```python
with DataSpace.open("stratbox-data", mode="offline") as space:
    result = space.run("scenario.series.refresh", target="fns.sme", product=True)
    print(result.original_ref.relative_path)
    print(result.table("counters").relative_path)
    print(result.files())
```

Logical collections remain stable across source roles. Rolling originals and
readables go directly in the publisher folder. Only a series of separately
dated releases gets one child folder, with the issue in the filename.
For example, the household lending workbook is stored at
`originals/russia/authorities/cbr/02_14_Debt_mortgage.xlsx`.
Choose `original_naming="month"` or `"prefix-day"` for dated sources. The
[operator guide](docs_old/2.0/current-how/data-space.md) lists the available methods
and per-source options.

Dated records use a year directory with the date in the filename, for example
`records/russia/authorities/cbr/project-finance/2022/2022-07-01.csv`.
Series sharing a collection have distinct filename prefixes.
The visible `ref.relative_path` may
serve several revisions. The immutable `ref.key` identifies one. Keep
`.stratbox/` when copying a space to preserve its history.

Reference editions live in `_registry/`, integrated economic
snapshots in `universe/` and derived releases in `wiki/`. The
[notebook guide](docs_old/2.0/current-how/notebook-task-routes.md) covers local
delivery, Colab, network policy and reopening a run.

## Action contracts and package ownership

The package has six owners:

- `actions`: standard commands, operations, scenarios, cascades, preparation
  and plans.
- `core`: direct execution, bounded resources, technical providers, effects,
  journals and notification delivery.
- `domains`: explicit immutable publisher catalogs and narrow scientific methods.
- `forecasting`: forecast documents, economic rules, local revisions and exports.
- `shared`: values, identity, dates, qualifications and reference contents.
- `sdk`: one public discovery and invocation facade.

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    commands = box.discover(kind="command", limit=20)
    escrow = box.sources.source("cbr.project_finance.escrow")
```

Managed products have independent scope and completeness requirements. Build an
immutable qualified edition, conditionally publish it into a logical slot, and
deliver its exact members to explicit destinations. The `products` facade exposes
bounded editions, publication history, suitability and delivery evidence; writes
use the same prepared Actions as every other route.

Run the complete offline example with actual local storage:

```sh
python examples/product_lifecycle.py --workspace ./product-workspace
```

For a one-shot export, `operation.product.retain` and
`operation.archive.retain` preserve the representation's existing assessment.
Managed publication is an explicit additional request.

## Documentation archive

The next knowledge consolidation will use `docs/`. Both earlier collections
retain their original files and directory structure.

- [1.0 — legacy documents](docs_old/1.0/)
- [2.0 — previous knowledge collection](docs_old/2.0/)

For links that lead outside either collection, browse the
[original repository layout](https://github.com/ForestTiger-GH/stratbox/tree/563156da0f9a42b5f925eb2a5f38d3642fb757bc).
It preserves the relative paths to the source files and tests of that revision.

### Guides from the 2.0 archive

- [Actions, catalogs, typed parameters and sealed plans](docs_old/2.0/current-how/actions-and-fundamental-contracts.md)
- [Data lifecycle and qualified selective work](docs_old/2.0/current-how/data-lifecycle.md)
- [Product editions, conditional publication and exact delivery](docs_old/2.0/current-how/product-lifecycle.md)
- [Current storage format cutover](docs_old/2.0/current-how/data-lifecycle.md#7-storage-transition-and-qualification)
- [Core 0.31 State & Evidence](docs_old/2.0/current-how/core-0-31-state-and-evidence.md)
- [Core 0.34 domain adaptation and qualification](docs_old/2.0/current-how/core-0-34-qualification.md)
- [Core 0.30 functional owners and qualification](docs_old/2.0/current-how/core-0-30-qualification.md)
- [Core 0.29 Wave I closure and measured costs](docs_old/2.0/current-how/core-0-29-qualification.md)
- [Core 0.28 historical qualification](docs_old/2.0/current-how/core-0-28-qualification.md)
- [Standard definitions and execution ownership](docs_old/2.0/architecture/action-execution.md)
- [Direct calls, prepared plans and result lifetime](docs_old/2.0/current-how/action-session.md)
- [Independent typed processing stages](docs_old/2.0/current-how/standard-data-stages.md)
- [Selective processing, retained state and a finite collector](docs_old/2.0/current-how/selective-processing-and-restart.md)
- [Persistent operation, readiness and verified recovery](docs_old/2.0/current-how/persistent-operating-profile.md)
- [Static domain catalogs and scientific coverage](docs_old/2.0/current-how/independent-domain-data-routes.md)
- [Authored definitions and scoped readiness](docs_old/2.0/current-how/domain-definitions-and-readiness.md)
- [Notebook task routes and retained inputs](docs_old/2.0/current-how/notebook-task-routes.md)
- [Preview a selection, reuse validated files and resume work](docs_old/2.0/current-how/data-reuse.md)
- [Typed month, quarter and year conversion](docs_old/2.0/current-how/period-conversion.md)
- [Regional workbooks, historical archives and offline replay](docs_old/2.0/current-how/regional-mart.md)
- [Forecast authoring, editions and XLSX export](docs_old/2.0/current-how/forecasting.md)
- [Shared parallelism, analytical phases and Colab clients](docs_old/2.0/current-how/analytical-parallelism.md)
- [Installation and local verification](docs_old/2.0/how/install-and-run-core.md)
- [Analytical knowledge index](docs_old/2.0/README.md)

## Local verification

```sh
python -m pip install -e ".[test]" build
python scripts/check_release_integrity.py
python scripts/check_internal_imports.py
python scripts/check_readme_links.py
python scripts/reference_assets.py --reference all
python -m pytest -q
python scripts/local_release_check.py
```
