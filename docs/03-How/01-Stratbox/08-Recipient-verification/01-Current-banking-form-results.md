# Current banking form results

**Use the saved run to check which banks or groups the workbook covers.** A form can have status `complete_requested_scope` even though one of the selected banks has no observation on a requested date. Check the form's numerical coverage and the individual dates before using the series.

This guide describes the local `banking_forms` task in Stratbox `26.1229.1437`, SDK at revision `e082529b`, and the corresponding `Stratbox_CBR_Forms_Semantics_Colab.ipynb` notebook. It assumes an available library, permission to read the run and its original local data space. The example identifiers and labels are illustrative. The instructions cover inspection and local preparation. They imply no access to a publisher or permission to distribute a workbook.

## Contents

1. Open a saved run and identify its products.
2. Check which subjects were requested.
3. Find out why a bank or a date is missing.
4. Verify the selected workbook after a replacement.
5. Review a new request and recognise reuse.
6. Reopen or revise the request in the notebook.

## 1. Open a saved run

Recover the **run ID** from the original output and the root of the data space used for that run. If available, bring the original snapshot ID as a separate check. A workbook name, the current notebook settings and the latest run in another space cannot identify the original result.

Close the writer cleanly before using this reader. In Python, set `root` to the existing local data directory and `run_id` to the exact saved string. The following example asks about form 805. Use the actual three-digit code for your question.

```python
from stratbox.sdk import DataSpace

task = "banking_forms"
code = "805"
with DataSpace.read_only(root) as reader:
    saved = reader.open_result(task, run_id)
    print(saved.run_id, saved.snapshot_id, saved.outcome)
    manifest = saved.manifest
    print(manifest.get("reused_from"), manifest.get("space_request"))
    print([(ref.member, ref.key, ref.size) for ref in saved.product_refs])
    print([path.name for path in saved.reports()])
    form = manifest.get("metrics", {}).get("forms", {}).get(code)
```

Check the identifiers against your record. Stop on a mismatch. The reader needs an idle, consistent catalogue. If the root is busy, finish or close the owning session before trying again. For `space.recovery_required`, preserve the run and use the owning workspace's recovery process. This reader cannot initialise or repair the space. A missing run, a different space or a changed inventory also requires investigation. Starting a new calculation cannot reconstruct the old receipt.

Opening the receipt checks the stored task, run, space, inventory and output associations. It does **not** read and verify every product's bytes in this mode. Section 4 covers that step. The list from `reports()` is separate. It includes confirmed reports that still pass the file check, such as `forms.json` when available. It can contain diagnostics even for a failed attempt. An omitted or damaged report can leave findings unresolved.

Inspect the overall outcome. For `partial`, determine which requested products and observations exist. For `failed`, `cancelled` or `unknown`, preserve the diagnostics and resolve the attempt before relying on any apparent delivery. If `form` is absent, check the saved request and failure details. The task may have stopped before recording form metrics or may have requested other forms. Do not infer a zero balance.

### Did the example receive every original?

For the `export_banking_forms` example in Stratbox `26.1229.1437`, inspect `BankingTaskResult`. Compare the selected forms and strictly increasing `expected_issues` to the request and the same dates in the revision policy. The optional cadence helper takes inclusive first-day bounds, steps of 1–12 months and an optional anchor. With a January anchor, a three-month step and February through November bounds, expect April, July and October. That choice defines the caller's dates. A publisher deadline needs its own basis.

Require one supplied original per date for each selected form among 101, 102, 123, 135, 802 and 805. The helper checks the source when identified and compares the extracted issue with the supplied date. Check `originals` for the material identities that entered the calculation. Forms 134 and 803 go to `unsupported` even with raw files. The helper does not manufacture a financial model from those fields.

For every supported form and date compare the requested namespace and subject ID against the projection. A missing subject stops this helper. A present subject can still lack a numerical operand. Review the returned history with its source and model references. The example renders one `form_<code>.xlsx` per supported form in subject order. With no destination there is a product without a named receipt. When a later form fails, inspect any earlier destinations before retrying.

If the starting point is a [physical DBF archive](../06-Edition-and-delivery/06-Current-selected-archives.md#3-match-each-physical-table-to-two-files), verify each pair first. Its conversion receipts cannot settle subject presence or operand completeness.

## 2. Which subjects were requested?

For a recorded form, inspect `form["subjects"]`. Each entry gives the kind of registration, number and display label, in order. Compare all three with the intended request. Bank numbers belong to `cbr.bank.registration`. Group numbers belong to `cbr.banking_group.registration`. The two default lists in this version contain the same 15 numbers in the same order. Their meanings differ. The digits alone cannot establish group membership.

The following table applies when there is no override for the form. A supplied list here is nonempty and valid.

| Form | Neither list supplied | Banks supplied | Groups supplied | Both supplied |
| --- | --- | --- | --- | --- |
| 101, 102, 123, 135 | Default banks | Supplied banks | Default banks | Supplied banks |
| 802 | Default groups | Default groups | Supplied groups | Supplied groups |
| 805 | Default groups | Supplied banks | Supplied groups | Supplied groups followed by supplied banks |

A non-null entry in `subjects_by_form` replaces that form's choice. Its key must be a selected form code. For ordinary input tuples the selector converts positive decimal registration numbers to canonical digits. For example, `"007"` and `7` refer to the same number within one kind. A prebuilt subject choice needs canonical digits already. Use distinct labels and distinct pairs of registration kind and number within a form. An empty resulting selection is an error. Use `None` to leave a list unspecified.

Here is a local check for a proposed request. It selects two forms, specifies both lists and then restricts 805 to a single bank. The helper is the version-specific selector used by the notebook. It needs no publication to report the choices.

```python
from stratbox.sdk.analytical.forms.banking import selected_subjects

options = {
    "form_codes": ("802", "805"),
    "date_from": "2026-04-01",
    "date_to": "2026-04-01",
    "banks": (("7", "Bank Seven"),),
    "banking_groups": (("7", "Group Seven"),),
    "subjects_by_form": {
        "805": (("cbr.bank.registration", "007", "Bank Seven"),)
    },
    "allow_partial": False,
}
proposed = selected_subjects(**options)
print(proposed)
```

Expect group 7 alone for 802 and bank 7 alone for 805. Remove the override and 805 takes the group first and then the bank. Remove both lists as well and it takes the default groups. If the bank list is omitted, the selector reads the packaged legacy bank CSV before it resolves the form choices. A missing file can block even a group-only selection. Check the loaded package and its resources before interpreting this as missing publisher data.

A name ending in `_SELECTED.xlsx` reflects settings for the request as a whole. An override for 805 alone can give 802 this suffix while 802 still uses the default groups. A proposed choice made today is only a comparison with the saved triples. Neither one proves that a particular subject was observed.

## 3. Why is a date missing from the workbook?

Start with the exact code from section 1. For a form with recorded metrics, inspect the following fields together.

```python
if form is None:
    raise ValueError("Check the saved request and task diagnostics.")
for key in ("subjects", "calendar", "expected", "included_issues",
            "absent_subject_issues", "status", "publication_coverage",
            "analytical_coverage", "numerical_coverage"):
    print(key, form.get(key))
for day, issue in form.get("issues", {}).items():
    print(day, issue.get("status"), issue.get("absent_subjects"),
          issue.get("numerical_model"), issue.get("diagnostics"))
```

Read a missing field as an open question. The stage that would set it may never have finished.

| Check | What to look for |
| --- | --- |
| Which dates did the form require? | `expected` combines the declared issues and observed dates. Compare with the requested interval and the relevant publication schedule. Different forms can have different calendars. |
| Is the interval closed? | Inside `calendar`, inspect `closed`, `calendar_closed`, `requested_date_to`, `date_to`, `index_checked` and `observed_outside_calendar`. With no fixed end, a closed reviewed segment alone is insufficient. The window also needs an index witness for the form, coverage through the requested day and no observed date outside the declaration. |
| Did the source arrive and pass processing? | For each expected day inspect its issue status. A missing publication, a failed reader and an unattempted issue call for different investigations. With an open interval publication coverage is unknown. A closed interval with an unprocessed issue is partial. |
| Did this bank contribute? | Compare `absent_subjects` with the scoped keys for that day. `no_selected_subjects` means the issue was processed but supplied no model for the chosen subjects. A date with some subjects missing can still contribute a model for the others. |
| What entered the history? | Compare `included_issues` and `absent_subject_issues` with `expected`. Inspect the history assessment and its findings. A workbook needs complete publication coverage, no recorded subject absence and a complete analytical assessment for complete numerical coverage. |

Suppose April and May are both required. The April issue contains the selected bank. A replacement May issue contains only another bank. Both issues can be processed. If the calendar is closed and the April history renders successfully, the form can report `complete_requested_scope` and `publication_coverage = complete` with **partial numerical coverage**. Only April contributes a model. Setting `allow_partial=False` still allows this case. It enforces the publication condition at the workbook step.

If neither issue has a selected observation, both can be processed while `numerical_coverage` is `unavailable`. With no model and no processing failure the form returns `no_selected_observations`. Do not fill the missing amount with a zero or copy it from the previous issue.

If a file could not be read, check the format, the available archive reader and the issue diagnostics. If the form status is `incomplete_requested_scope`, check the calendar and missing issues before changing the partial policy. For `workbook_failed`, inspect `workbook_error` and any associated run and diagnostic references. A failing renderer can leave earlier analytical work intact. An early failure can also leave no form report at all.

### Were sixteen issues already due?

For form 102, the local calendar declares quarterly starts during 2024 and monthly starts during 2025. The inclusive interval below has sixteen positions. Check the declaration separately from the form's recorded observations. This example reads catalogue data only.

```python
from datetime import date, datetime, timezone
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    window = box.sources.expectations(
        "cbr.reporting_forms.f102",
        date_from=date(2024, 1, 1), date_to=date(2025, 12, 1),
        evaluated_at=datetime(2026, 12, 1, tzinfo=timezone.utc),
        max_items=100,
    )
    due = window.membership(due_only=True)
    print(len(window.issues), window.closed)
    print(len(due.required), due.closed, due.limitations)
```

Expect 16 and true for the declared interval, then zero and false for the due selection. Each due time is unknown. The empty selection cannot show that no issues were due or that any publication was late. Compare the original index, observed files and actual coverage independently.

For a smaller example suppose the request requires two issues and only the first has been observed. With observation still open, the second is unobserved. After a complete check of the agreed population, its absence counts as missing. Encoding and decoding that expectation exactly supplies no further observation and no proof of current source data.

## 4. Verify the selected workbook

A more recent issue can use the same filename. A historical reference can be readable even when its visible path now belongs to a newer result. Use the original run and its exact product member. After sections 1 and 3, continue only if the selected form produced a workbook and its outcome and limitations suit your use.

```python
if form is None or saved.outcome not in {"succeeded", "partial"} or not form.get("workbook"):
    raise ValueError("No qualified workbook identified for inspection.")
with DataSpace.read_only(root) as reader:
    again = reader.open_result(task, run_id)
    if again.snapshot_id != saved.snapshot_id:
        raise ValueError("The saved selection differs.")
    matches = [ref for ref in again.product_refs
               if ref.member == form["workbook"]]
    if len(matches) != 1:
        raise ValueError("Expected one workbook in this run.")
    member = matches[0]
    content = reader.read(member)
    print(member.key, len(content), member.sha256)
```

Check the size from section 1 before loading a large file into memory. The read checks the byte count and digest for that reference. A historical read can use the retained object. A present but changed file can fail verification. Preserve the reference and investigate missing or conflicting material. A similarly named workbook from another run is a different candidate. This check covers one member. Inspect each additional member required for the intended comparison. Even an intact workbook cannot supply an observation excluded from the history.

### Which model supplied a form?

For the package at `9340d34e`, the six model files contain 128 ordered positions. Forms 101, 102 and 123 have 11, 8 and 3 formula rows. Forms 135, 802 and 805 have 13, 86 and 7 direct rows. Check the file for the selected form. A catalogue built from the files found can pass with a missing form.

For a calculation claim, inspect the retained input lineage, model bytes and selection. Where the calculation supplies a qualification, compare `model_identity` and `selection_identity` with that evidence. Check row counts, absent subjects and the axes actually examined. Complete input coverage can still leave the calculation unknown when the operands lack the required support. A workbook digest alone cannot resolve this.

### Which source field explains a blank in form 802?

For form 802, `REGN` in the workbook identifies a **banking group**. The amount is a stock on the exact reporting date. Two such stocks cannot tell you gross lending during the quarter. Follow these steps for total assets of group 7 on 1 April 2026. Substitute the actual selection and day throughout.

1. Repeat sections 1–4 with `code = "802"`. Check the group in `subjects`, the day in `included_issues`, the issue status and `absent_subjects`. If the group is absent, investigate that gap first. Use the verified workbook from this run.
2. Open the **third sheet**. In columns A–F match form `802`, date `01.04.2026`, `REGN` of `7`, the saved group label, `IndicatorId` of `f802.14` and code `14`. In columns L–N check `Measure` of `total`, the amount and `thousand_rub`. Expect one row. The first two sheets omit the indicator ID. The 86 indicators have only 74 distinct names. For example, `f802.4.3` and `f802.5.4` share a name.
3. For the source of the amount, check the selected **observation table**. The model reads `VSEGO` at `STR` equal to `14` for the group in `REGN_GKO`. With a total of 100 and an optional `KORR_P` of 20, use 100 thousand RUB. The adjustment is a separate field. A blank model amount can mean that the field was blank or that the group supplied other codes only.

Here is a read-only check for the example. It uses the SDK helper in this version. Set `day` and `group` to the exact strings from the saved issue and selection. Check the printed size and row count before proceeding. The entire table must fit in memory along with the decoded rows. A row limit can reject a large table but cannot cap the bytes read.

```python
day, group = "2026-04-01", "7"
namespace = "cbr.banking_group.registration"
target = "cbr.reporting_forms.f802"
if code != "802" or form is None or day not in form["included_issues"]:
    raise ValueError("Check the saved form and issue.")
issue = form["issues"][day]
if (issue["status"] != "processed" or
        (namespace, group) in map(tuple, issue["absent_subjects"]) or
        not any((ns, key) == (namespace, group) for ns, key, label in form["subjects"])):
    raise ValueError("Check group coverage before inspecting a field.")
tables = [r for r in saved.records_refs
          if r.member == "form-observations/part-0001.csv"
          and r.metadata["target"] == target and r.metadata["issue"] == day]
if len(tables) != 1:
    raise ValueError("Expected one source table for this form and date.")
ref = tables[0]
meta = ref.metadata
if (meta["schema"] != "source-observations.v1" or
        meta["writer"] != "observations.csv.2" or
        meta["source_sha256"] != issue["sha256"] or
        (namespace, group) not in map(tuple, meta["subjects"])):
    raise ValueError("Check the source edition, profile and selection.")
print(ref.key, ref.size, meta["row_count"])
```

For this example the whole member must exist and pass verification. If the size is suitable, reopen the same run and use its selected reference. This example allows up to 100,000 rows. Choose a lower limit if needed. Even a small requested page would require checking the last row.

```python
from stratbox.sdk.space.acquisition.records import read_records

with DataSpace.read_only(root) as reader:
    current = reader.open_result(task, run_id)
    if current.snapshot_id != saved.snapshot_id:
        raise ValueError("The selection changed.")
    chosen, = (r for r in current.records_refs if r.key == ref.key)
    rows = read_records(reader, chosen, use="source", max_rows=100_000)

group_rows = [r for r in rows if r["subject_namespace"] == namespace
              and r["subject"] == group and r["reporting_date"] == day]
hits = [r for r in group_rows if r["source_dataset"] == "main"
        and r["source_code"] == "14" and r["measure"] == "total"]
print(len(group_rows), len(hits))
for row in hits:
    print(row["value_status"], row["raw_token"], row["value"],
          row["unit"], row["scale"], row["evidence_ref"])
```

Stop on any read error, unexpected profile or conflicting match. For one hit, check `RUB` and scale `1000`. Confirm `measure_kind` is `stock`, `period_kind` is `as_of`, `period` equals `day` and `perimeter` is `consolidated_group`. A `reported` zero is an observed zero. The statuses `blank`, `dash` and `missing` preserve distinct source tokens. If there are group rows but no hit, this table lacks the exact input. Keep codes as text. If even the group rows are absent despite the saved coverage, resolve the discrepancy before using the amount. Investigate any disagreement with the workbook, including display precision.

The source `evidence_ref` identifies the table material, record and field. Its digest can differ from the digest of the enclosing archive. You still need that material to inspect the physical field. A saved `form-model/part-0001.csv` contains calculated rows. Saving these is optional with `save_models=True` and off by default. Where present, compare the model reference's digest with the issue's `model_table_sha256`, its metadata `operand_identity` with `meta["dataset_identity"]` and `operand_sha256` with `ref.sha256`. A model row alone cannot recover the source token.

## 5. Review a new request

Use a separate session after the reader closes. The example assumes an existing writable local space with the necessary inputs and dependencies. It uses the proposed options from section 2. The normal session takes the writer role even when offline. This example stops at review.

```python
with DataSpace.open(root, create=False, mode="offline", network="offline") as space:
    plan = space.prepare("banking_forms", **options)
    review = space.preflight(plan)
    print(review.summary())
    for item in review.gaps:
        print(item.target, item.issue, item.action, item.reason)
```

Check the full `review.items` list, including any reuse decision. Resolve a conflict between deliveries for one issue, a missing input or an unavailable reader before depending on the proposed result. A review does not certify numerical coverage. For an authorised new calculation, call `space.run(plan)` inside the same open session after reviewing it. If the session has ended or the selection changes, prepare and review a new plan. The run can store new records and publish local products. Save its returned `run_id` and `snapshot_id`.

The managed task chooses its own input locations. Leave `originals_dir` and `index` out of this request. It also forces `zip_output=False`. Look for individual workbooks and a separate report. An optional later download archive is a different operation.

Distinguish three ways an old result can appear.

- **Open a run by ID.** The same request and its original outcome remain in view, even if a newer run is more complete.
- **Reuse a product on a new run.** The new result can point to the earlier producer in `manifest["reused_from"]`. Reuse depends on the request, inputs, current products, build, appearance and relevant calendar or index checks. Read the retained coverage even when no calculation was repeated.
- **Reuse rows in a new calculation.** Inspect the issue's `records_reused` and the form's `history_cache_hit` and `workbook_cache_hit` when present. New labels or ordering can leave the numerical selection unchanged but require a different workbook. A new source revision can invalidate the rows even if its date is unchanged.

## 6. Return to the notebook

For a saved run, preserve the original root and set `OPEN_RUN_ID` to the exact ID in Settings. Leave `RESUME_PUBLICATION=False` for inspection. Use the existing compatible source and complete the environment check. A fresh session without the required local code or previously verified source may stop before opening the data. A run ID alone cannot restore a lost data space.

1. Repeat **Workspace** and **Run or reopen**. With `PREFLIGHT_ONLY=True` the saved-run path checks the run and returns no result to present. To inspect the result in the notebook, set it to `False`, repeat the settings and checks, then use **Results**. The notebook opens a normal offline workspace for this path. For a strictly read-only inventory use section 1.
2. For a different selection, clear `OPEN_RUN_ID`, keep publication resumption off, edit `OPTIONS` and review again. Use preview first if you only want the plan. The printed selection counts separate banks and groups by form. Replacing bank 7 with bank 8 leaves the count unchanged. Check the triples before a new run. Editing `OPTIONS` while reopening an old ID cannot change the saved request.
3. If progress display stops, check the submitted task. An interrupt during the managed progress wait requests cancellation. A request to cancel is not a terminal result. Where the handle is still available, obtain `task_handle.result()` before deciding whether work finished. Preserve the run ID and resolve any uncertainty before another submission.
4. A reused run may omit the detailed form summary on screen. Check the saved metrics. Results can close the workspace. After it closes, use the same local root and run ID for a fresh reader. If an earlier cell failed, use the diagnostics for that attempt and verify the run identifiers before trusting any value left in the notebook.

## Related reading

[Check an earlier DBF conversion](../02-Collection-and-decoding/01-Current-DBF-conversions.md) when technical tables exist but the requested issue is unavailable for interpretation.
