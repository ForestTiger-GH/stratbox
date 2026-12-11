# Explicit analytical tasks through the shared executor

The seven original analytical goals have been reviewed. Their application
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
3. Original archives — compare retained bytes against independent inventory.
4. Verification limits — distinguish controlled routes from publisher coverage.
5. Run results — inspect coverage, delivered products and interrupted runs.

## 1. Seven task selections

The installed public entry is
`stratbox.sdk.analytical.AnalyticalWorkspace`. Its `run()` accepts the seven
task keys below and returns confirmed output paths and a run manifest.
[Analytical parallelism](analytical-parallelism.md) documents the shared
100-worker profile, phase boundaries, measurements and Colab builder.

`examples/notebook_tasks.py` supplies a primitive `task_request()` factory and
the finite `FULL_TASK_ROUTES` map to complete application functions under
`examples/tasks/`. An application chooses inputs and policy; the executor owns
pooling, resource limits, accepted evidence, effects and cancellation. The
application functions supply finite task selection and inspect exact outcomes;
they do not implement another scheduler, retry engine or acceptance authority.

| Role | Complete task entry | Explicit obligation |
| --- | --- | --- |
| `frank_rg` | `preview_frank_directory` / `apply_frank_directory` | Classify delivered report versions, review exact rename/copy/delete actions, preserve originals, then apply confirmed conditional transitions |
| `cbr_originals` | `archive_original_sources` | Independently requested sources/assets, exact originals, initial obligations, partial failures and confirmed ZIP/delivery |
| `dbf_csv` | `export_dbf_batch` | Discover actual form/date archives once, export every DBF with exact lexical/deletion/encoding evidence and per-coordinate manifests into one ZIP |
| `kep2` | `run_kep2_task` | Retain all-frequency numerical data and the monthly XLSX with 11 indicators in three ordered blocks; optional long CSV |
| `industry_apk` | `export_industry_histories` | Both debt and issuance across independent expected dates, published TOTAL kept separate from calculated APK, four regional workbooks |
| `banking_forms` | `export_banking_forms` | Explicit bank/group subjects, dates, source originals and reviewed financial models, one XLSX per supported form, unsupported models reported separately |
| `escrow_history` | `export_escrow_history` | Discover issues from a start date or reuse accepted inputs, resolve revisions, export ten measures across geographies and report source files/failures |

Industry and bank-form analytical functions accept exact selected originals.
Discovery/acquisition can precede them through the ordinary source Actions;
local cached originals are an explicit supported entrance. Independent expected
dates are supplied before processing. The bank date helper expands the caller's
cadence and anchor; it does not assert a publisher calendar. A date-window DBF
task uses each form's actual observed issue dates, while an explicit date list
requests its declared Cartesian form/date membership.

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

## 2. Carry exact accepted inputs between calls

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

## 3. Preserve originals against independent inventory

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
| `coverage.groups` and `coverage.units_by_group` | Which source units were expected, processed, missing, failed, or left unattempted? |
| `products` and `artifacts` | Which products were required, and which paths and byte identities were confirmed by the effect owner? |
| `physical_work` and `journal` | What did the execution service perform, and where are the underlying facts and diagnostics? |

`AnalyticalResult.downloads()` returns the available primary deliveries, with
confirmed standalone workbooks available when a primary package is missing.
`files(role="report")` selects confirmed auxiliary reports. Reopen a run with
`workspace.open_result(task, run_id)`. Opening verifies the current delivery
against its recorded effect and byte identity. The reopened result reports
current availability, and the published manifest preserves the original
execution record. An interrupted run can settle an already recorded uncertain
effect and reconstruct the result. Unstarted
preparation or calculation begins in a new run.

| Mode | Input and computation policy |
| --- | --- |
| `update` | Use qualified retained inputs and check the publisher where the selected source supports it. |
| `refresh` | Request the chosen originals again and rebuild dependent work. |
| `offline` | Use explicitly supplied or previously confirmed originals and qualified durable results. |
| `rebuild` | Work offline and recompute derived results from the selected originals. |

Retain the workspace directory across Colab sessions to reuse accepted inputs
and prior results. Each submission receives a fresh run ID and output directory.
