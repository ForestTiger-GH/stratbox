# Explicit analytical tasks through the shared executor

The maintained task equivalents use ordinary immutable invocation requests and
the same preparation, acceptance and execution service as other callers. They
cover seven notebook roles with controlled examples; the original notebook
files have not been supplied and their compatibility remains unverified.

Source competence, accepted input authority, product completeness and delivery
are separate obligations. A technical archive can preserve an unknown layout;
a scientific result requires the exact source and method qualifications for its
selected scope.

## Contents

1. Task selection — choose one bounded application goal.
2. Exact inputs — preserve acceptance across separate calls.
3. Original archives — compare retained bytes against independent inventory.
4. Verification limits — distinguish controlled routes from publisher coverage.

## 1. Seven task selections

`examples/notebook_tasks.py` supplies `task_request()` and a finite `ROLES`
mapping. An application chooses inputs and policy; the executor owns pooling,
resource limits, accepted evidence, effects and cancellation.

| Role | Action | Explicit entrance and obligation |
| --- | --- | --- |
| `frank_rg` | `scenario.series.refresh` | Delivered material and exact-material reviewed table rules |
| `cbr_originals` | `scenario.archive.originals` | Selected source or supplied members, independent inventory and destination |
| `dbf_csv` | `operation.dbf.export_csv` | Original DBF, explicit preservation/encoding policy and destination |
| `kep2` | `scenario.analysis.prepare` | Interpreted KEP2 dataset, monthly product profile and destination |
| `industry_apk` | `scenario.analysis.prepare` | Published same-period component operands and the declared APK formula |
| `banking_forms` | `scenario.series.refresh` | Selected form, issue and supported original representation |
| `escrow_history` | `operation.observations.history` | Exact accepted issue inputs and explicit revision policy |

The selected form target can be changed explicitly. Physical fields for forms
134 and 803 remain available independently of their unsupported financial
models. DBF export preserves technical fields and deletion evidence without
asserting their economic interpretation.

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

`scripts/qualification_wave_vi_examples.py` executes the 20 maintained example
profiles, records individual outcomes and identifies limited profiles explicitly.
The SORS command-line contract check does not establish numerical source
admission; the coupled numerical and publisher routes have their separate tests.
`tests/integration/standard_routes/test_notebook_task_equivalents.py` exercises
the seven task selections through ordinary preparation and execution.

`sources.describe()` reports the authored calendar, revision competence,
scientific limits, qualification rules and retained entrances.
`sources.readiness()` pages declaration and exact engineering verification
scopes. These declarations do not establish accepted scientific authority;
`preflight()` separately checks the actual runtime providers and selected plan.
