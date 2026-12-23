# Stratbox

Stratbox provides standard, composable actions for statistical publications and
numerical data. The same command contracts serve notebooks, applications and
machine clients. Domain records supply the methods and exact rules for each
continuing table series.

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

See [Build, verify and deliver a data selection](docs/current-how/operation-transitions.md) for goal planning, result roles, model snapshots, transient files and ZIP delivery.

Use [DataSpace](docs/current-how/data-space.md) for managed source operations,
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
[operator guide](docs/current-how/data-space.md) lists the available methods
and per-source options.

Dated records use a year directory with the date in the filename, for example
`records/russia/authorities/cbr/project-finance/2022/2022-07-01.csv`.
Series sharing a collection have distinct filename prefixes.
The visible `ref.relative_path` may
serve several revisions. The immutable `ref.key` identifies one. Keep
`.stratbox/` when copying a space to preserve its history.

Reference editions live in `_registry/`, integrated economic
snapshots in `universe/` and derived releases in `wiki/`. The
[notebook guide](docs/current-how/notebook-task-routes.md) covers local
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

- [Actions, catalogs, typed parameters and sealed plans](docs/current-how/actions-and-fundamental-contracts.md)
- [Data lifecycle and qualified selective work](docs/current-how/data-lifecycle.md)
- [Product editions, conditional publication and exact delivery](docs/current-how/product-lifecycle.md)
- [Current storage format cutover](docs/current-how/data-lifecycle.md#7-storage-transition-and-qualification)
- [Core 0.31 State & Evidence](docs/current-how/core-0-31-state-and-evidence.md)
- [Core 0.34 domain adaptation and qualification](docs/current-how/core-0-34-qualification.md)
- [Core 0.30 functional owners and qualification](docs/current-how/core-0-30-qualification.md)
- [Core 0.29 Wave I closure and measured costs](docs/current-how/core-0-29-qualification.md)
- [Core 0.28 historical qualification](docs/current-how/core-0-28-qualification.md)
- [Standard definitions and execution ownership](docs/architecture/action-execution.md)
- [Direct calls, prepared plans and result lifetime](docs/current-how/action-session.md)
- [Independent typed processing stages](docs/current-how/standard-data-stages.md)
- [Selective processing, retained state and a finite collector](docs/current-how/selective-processing-and-restart.md)
- [Persistent operation, readiness and verified recovery](docs/current-how/persistent-operating-profile.md)
- [Static domain catalogs and scientific coverage](docs/current-how/independent-domain-data-routes.md)
- [Authored definitions and scoped readiness](docs/current-how/domain-definitions-and-readiness.md)
- [Notebook task routes and retained inputs](docs/current-how/notebook-task-routes.md)
- [Preview a selection, reuse validated files and resume work](docs/current-how/data-reuse.md)
- [Typed month, quarter and year conversion](docs/current-how/period-conversion.md)
- [Regional workbooks, historical archives and offline replay](docs/current-how/regional-mart.md)
- [Forecast authoring, editions and XLSX export](docs/current-how/forecasting.md)
- [Shared parallelism, analytical phases and Colab clients](docs/current-how/analytical-parallelism.md)
- [Installation and local verification](docs/how/install-and-run-core.md)
- [Maintained analytical knowledge](docs/README.md)

```sh
python -m pip install -e ".[test]" build
python scripts/check_release_integrity.py
python scripts/check_internal_imports.py
python scripts/check_readme_links.py
python scripts/reference_assets.py --reference all
python -m pytest -q
python scripts/local_release_check.py
```
