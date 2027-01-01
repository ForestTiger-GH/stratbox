# Current Frank RG directory archives

**A successful run can deliver the ZIP and fail to copy a workbook in the input directory.** For an existing result, check the available files, the selected issues and the source actions separately. If the task stopped responding, start with section 6 before submitting anything else.

This guide covers the standalone Python task `frank_rg` in Stratbox `26.1229.1437`, revision `3f4eed66`, with local files. It describes the implementation and uses illustrative inputs. The task accepts reports you already have. It can preserve a file whose contents cannot be interpreted as a workbook.

## Contents

1. Inspect the result of a run.
2. Collect one family without changing the source files.
3. Diagnose missing, conflicting or unexpected files.
4. Verify the archive against the intended issue.
5. Review the changes to the input directory.
6. Reopen a run after an interruption.
7. Choose the right inquiry for a managed workbook or an earlier copy.

## 1. What did this run deliver?

Use the returned `AnalyticalResult` as `result`. Confirm the task and save its run ID along with the state directory and output root used by the caller. A second request with the same options gets its own ID.

```python
m = result.manifest
task = m["task"]
if task["name"] != "frank_rg":
    raise ValueError("Different task")
run_id = task["run_id"]
print(run_id, task["stratbox_version"], m["outcome"])
print(m["coverage"]["groups"].get("report_families"))
print(m["metrics"].get("phase"), m["metrics"].get("maintenance_status"))
for item in m["products"]:
    print(item["name"], item["required"], item["delivery"])
results = {p.name: p for p in result.files()}
reports = {p.name: p for p in result.files(role="report")}
print(sorted(results), sorted(reports))
```

| Evidence | What to read |
| --- | --- |
| `m["outcome"]["coverage"]` | Coverage of required groups. For the standalone route compare expected, processed, failed and missing in `report_families`. |
| `result.outcome` | Execution of the task including required deliveries. A confirmed output can survive a later failure. |
| `results` | Look for `FRG_latest.zip`. The current file check uses the recorded size and digest. |
| `reports` | Start with `selection_report.json`. Look for the optional catalogue and, if changes were attempted, the two reports in section 5. |
| `m["metrics"]["maintenance_status"]` when present | What the task reports about changes in the source directory. A missing status leaves the question open. |

The two calls to `files` read currently available confirmed files of different roles. Neither changes the source files. A previously confirmed file can disappear from the returned paths. The returned manifest and the current file checks can then disagree. Keep evidence of the original request and of any later discrepancy. Use a settled local copy for comparisons across files. The calls do not freeze other writers.

## 2. Collect one family without changing the source files

Start with a working SDK and three different locations. Set `incoming` to an existing directory of delivered reports. Choose `state_dir` for the working profile and retained bytes and `output_root` for run outputs. Keep both outside the input directory. The caller must be able to read the inputs and write state and output. A new archive run writes files even in offline mode.

Suppose the intended delivery is the volumes report with a Q marker. An example supplier filename is `FRG. Retail banking market. Volumes Q. 2026-05-01.xlsx`. Save an independent record of the intended issue and the exact source file before comparing the result.

```python
from stratbox.sdk.analytical import AnalyticalWorkspace

workspace = AnalyticalWorkspace(state_dir, output_root=output_root, mode="offline")
family = "frg.rbm.volumes_q"
result = workspace.run(
    "frank_rg",
    input_dir=incoming,
    expected_families=[family],
    allow_partial=False,
    cleanup_mode="archive_only",
    zip_compression="stored",
    include_report_in_zip=True,
    show_catalog=True,
)
```

Use section 1 on this result. This request selects the latest eligible delivery of the family in the directory. **It does not pin May 1.** If the issue matters, compare it afterwards or use a separate input directory containing the reviewed delivery. Keep its exact bytes. The issue date describes the report. The Q marker alone cannot establish what period a cell covers.

### Which families can I request?

Use distinct IDs in a nonempty list or tuple. The order follows the catalogue. Omitting `expected_families` requests all fourteen. The following entries are full IDs.

| Group | IDs |
| --- | --- |
| Express | `frg.express.issuance_weekly`, `frg.express.passives`, `frg.express.issuance_cards`, `frg.express.issuance`, `frg.express.portfolios` |
| Regional | `frg.regional.issuance_mortgage`, `frg.regional.portfolios_mortgage`, `frg.regional.issuance_cards`, `frg.regional.issuance`, `frg.regional.portfolios` |
| Retail Banking Market | `frg.rbm.volumes_q`, `frg.rbm.portfolios_q`, `frg.rbm.volumes_cards_q` |
| Special | `frg.special.mortgage_refinancing` |

### Why is there no ZIP?

A standalone run requires the selection report and the archive. With one usable family out of fourteen, the default `allow_partial=True` permits a partial ZIP. With `False`, the same input can leave the report listing the intended member but fail the archive. With only that one family requested, the selection can be complete. An empty selection cannot deliver the ZIP. Narrowing the request changes its meaning.

If the families are complete, inspect `m.get("failure")`, `m.get("diagnostics")`, the individual products and the limits. The group count can be complete when packing or writing failed. A failure during discovery can leave no selection report.

| Limit | Scope |
| --- | --- |
| `max_files` | Integer 1 to 10,000, default 1,000. The local task lists regular files directly inside the directory. Even an unrecognized file can take a place. Files in nested directories are outside this listing. |
| `max_archive_gib` | Positive integer, default 16. Bounds the encoded ZIP including packaging overhead. |
| `max_member_bytes` | Positive integer in bytes. An oversized newest input can leave its family in conflict. The embedded report also has to fit. |
| `max_unpacked_bytes` | Positive integer in bytes across members. A package can exceed this even when each file fits. |

Both byte limits default to the archive limit converted to bytes. Account for the report when included. `stored` is the default compression setting. `deflated` can change encoded size. It cannot reduce the uncompressed total. Other profile and resource limits still apply.

## 3. Which issue won?

Use the paths from section 1. Read the report locally. It can disclose the directory, original filenames, other deliveries and proposed changes. The ZIP normally includes this report too. Review its audience before sharing. Setting `include_report_in_zip=False` on a new run omits only the embedded report. The separate report remains required.

```python
import json

report_path = reports["selection_report.json"]
selection = json.loads(report_path.read_bytes())
print(selection["validation_scope"], selection["coverage"])
print(selection["expected_families"], selection["missing_families"])
print(selection["family_conflicts"], selection["duplicate_resolutions"])
for row in selection["selected"]:
    print(row["source_id"], row["issue_id"], row["canonical_filename"],
          row["bytes"], row["sha256"])
```

Check `input_directory` and the selected `path` against your independently recorded input. The normalized request digest can be the same for two directories. For this task expect `validation_scope` of `inventory_and_transfer_only`.

- **Missing.** Inspect `unknown_files` and `recognition_findings`. Check the supplier or canonical spelling, date and suffix. The recognized formats are XLSX, XLSM, XLS and XLSB. Regional name recognition starts at 1 April 2026. A weekly issue uses the month and a week number from 1 to 6. June week 1 comes after May week 6.
- **Two newest files.** Compare all files tied for the newest issue in that family. If their bytes agree, the exact canonical spelling has priority, then path order. If the bytes differ, the family has a conflict. An unreadable newest candidate can also prevent selection. Inspect the reported code and paths before changing the scope. The standalone selector does not silently take an older file to get around it. Confirm the right revision from independent evidence and prepare a reviewed selection separately.
- **Extra rows.** `FRG_catalog.csv`, written by default, includes recognized files outside the requested families. A row with `selected=False` might be outside scope, older, redundant or in conflict. That flag alone cannot tell you which. `show_catalog=False` suppresses the CSV.

## 4. Does the ZIP contain the intended file?

The report's `archive_members` describes the intended names. Check the actual ZIP from `results`. Its recorded digest identifies the whole package. The digest on a selected row identifies the original workbook. Comparing those two digests with each other would test the wrong objects.

The following check is for the single-family request in section 2 with the embedded report. Use it on the small, trusted local result of that task, with no concurrent changes. Supply `reviewed_file` as a path to the exact independently preserved input. The example limits the report to 1 MiB and the workbook to 32 MiB. These are local reading limits for this comparison. A larger file calls for a separately bounded check.

```python
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile
import json

def checked_bytes(stream, limit):
    body = stream.read(limit + 1)
    if len(body) > limit:
        raise ValueError("Check a larger file separately")
    return body

def verify_may(results, reports, reviewed_file):
    with reports["selection_report.json"].open("rb") as source:
        report = checked_bytes(source, 1024**2)
    info = json.loads(report)
    family = "frg.rbm.volumes_q"
    row, = info["selected"]
    if (info["expected_families"] != [family] or info["coverage"] != "complete"
            or info["cleanup_mode"] != "archive_only"
            or info["validation_scope"] != "inventory_and_transfer_only"
            or row["source_id"] != family or row["issue_id"] != "2026-05-01"):
        raise ValueError("Check the selection and issue")
    name = row["canonical_filename"]
    names = {name, "selection_report.json"}
    planned = info["archive_members"]
    if len(names) != 2 or len(planned) != 2 or set(planned) != names:
        raise ValueError("Unexpected planned members")
    limit = 32 * 1024**2
    with Path(reviewed_file).open("rb") as source:
        original = checked_bytes(source, limit)
    if len(original) != row["bytes"] or sha256(original).hexdigest() != row["sha256"]:
        raise ValueError("Different source bytes")
    with ZipFile(results["FRG_latest.zip"]) as package:
        found = package.namelist()
        if len(found) != 2 or set(found) != names:
            raise ValueError("Unexpected archive members")
        with package.open(name) as member:
            if checked_bytes(member, limit) != original:
                raise ValueError("Different archived workbook")
        with package.open("selection_report.json") as member:
            if checked_bytes(member, 1024**2) != report:
                raise ValueError("Different archived report")
    return row["issue_id"], row["sha256"]
```

Call `verify_may(results, reports, reviewed_file)` after section 1. Treat a missing path, read error or failed comparison as an unresolved check. The comparison reads members in place. It establishes agreement with your chosen input under the reported name. It cannot certify the publisher, the actual workbook layout or numerical content. If the external report is missing, keep any verified package. An embedded copy alone cannot establish that the separate report is still available.

## 5. Did the input directory change?

Read `cleanup_mode`, `planned_actions`, `maintenance_conflicts` and `confirmation` from the selection report. The report is written **before** the source operations. Even the copy inside a verified ZIP describes that earlier stage.

| Requested mode | What can happen |
| --- | --- |
| `archive_only` | The default. No source maintenance. A normal summary reads `not_requested`. |
| `copy_latest` | A new run can copy the latest winners under canonical names after ZIP delivery. The original names stay. There is no confirmation round. A partial selection can lead to copies for part of the request. |
| `rename_remove_old` | The task can move a winner and delete other recognized files in the requested families. Incomplete selection or a maintenance conflict blocks this plan. A nonempty plan requires a matching confirmation. |

An already canonical winner needs no move or copy. A different winner with an occupied destination can leave a maintenance conflict. In copy mode other eligible actions can still proceed. A strict incomplete request can show `ready` for planned copies even though the archive failed and those copies never began. Inspect the products and action report.

### Can a different revision of the same issue be removed?

**Yes. Check the caller and every proposed action before agreeing to any change.** A preferred file can leave a different version of the very same issue on a deletion list. If the review covers only a winner or the latest ZIP, stop there. Establish permission for the individual changes and recoverability of the versions that must survive.

The source examples in this library edition have distinct rules. Identify which one produced your evidence.

| Evidence | What it covers |
| --- | --- |
| Output from `frg_scan_example.py` | Name-based candidates and selection status. A locator cannot settle a same-issue content conflict or establish an [economic observation](../08-Recipient-verification/03-Current-Frank-RG-observations.md#4-value-scale-and-interval). |
| Digest printed by `frg_cleanup_example.py` | The resolved root and the normalized actions requested by the caller. The script prints a plan even when a supplied digest will request application. It contains no automatic report selection or mandatory archive step. |
| `FrankDirectoryPlan` from `preview_frank_directory` | A read of recognized candidates grouped by family and issue, with proposed actions and a preservation set. The example defaults to a limit of 200 and permits 1 through 1,000. Preview itself makes no changes. |
| A `frank_rg` selection report | The standalone analytical task in this guide. Start with §3 for newest candidates and continue below for removal review. Its default is `archive_only`. |

For the directory helper, suppose C has the canonical name and P has a supplier name. They are the only two candidates for the same family and issue. Their bytes differ.

- With no preferred path, the conflict prevents application. A preference must identify one observed path in that exact group.
- Prefer C and inspect the plan with `delete_others=True`. C needs no move. P can be selected for deletion even though its bytes differ from C. With `archive_latest=False`, the preservation set in this case contains P alone.
- Prefer P. The occupied destination C blocks replacement without explicit permission in the plan. With `replace_existing=True`, inspect a conditional copy over C and a deletion of P dependent on that copy. The dependent deletion is present even with `delete_others=False`. The preservation set contains both versions.
- If C was absent and P was the only candidate, the helper can propose a move even with the default flags. This differs from the analytical task's archive-only default.

The helper considers conflicts in older issue groups too. Add a later uncontested issue while leaving C and P unresolved. The helper can still block application. For the standalone task, inspect the different older-file rule below.

Keep the reviewed plan, root, source identities and intended archive destination. The helper takes the archive destination separately at application. It checks the reviewed digest and rejects outstanding conflicts. When preservation is required it first archives reviewed materials, checks completeness and confirmation and requires preservation of the action sources. A preservation archive can exist even if no action follows. Verify its exact members and bytes against the proposed changes. Check current file identities again.

A failed or uncertain copy blocks its dependent deletion. An unrelated action can still succeed. Preserve the command evidence if available even when the helper raised. Inspect each receipt, dependency, destination and current source. A missing source alone cannot prove which move or removal happened. Keep an unresolved transition open pending evidence from the original owner. Never transfer confirmation between the three plans.

### Before confirming removal

For a review, use a separate authorized run with `cleanup_mode="rename_remove_old"` and omit `confirmation`. This still writes state, reports and potentially a ZIP. With proposed changes expect `awaiting_confirmation`. A blocked plan or `no_changes` needs no confirmation. An empty plan can reflect a conflict.

Consider two different May files for the same issue. When May is newest, the conflict stops selection of that family. Add one clear June issue and both May files can now appear as proposed deletions. An identical second copy of the winning June file can also be listed for deletion. **The latest ZIP alone cannot restore the two different May files.**

Inspect every proposed source, operation, destination where present, `source_sha256`, expected revision and dependencies. Establish independent recoverability of the versions you must keep and permission for the exact changes before deciding. If those conditions are unresolved, stop at the review.

Only for an approved plan, a further run with the same reviewed inputs and options can pass the exact `confirmation` value from that review. The task recomputes the plan. A changed older file can require new review even with unchanged winners. The value also reflects the directory, family scope, mode, compression, report inclusion and partial policy. File and byte limits and the catalogue switch are separate settings to check. A matching value establishes neither the actor's permission nor successful application.

### After a successful ZIP and a failed copy

Look for two files in `reports`. Inspect them in the original authorized environment.

```python
if "FRG_maintenance_backups.json" in reports:
    preserved = json.loads(reports["FRG_maintenance_backups.json"].read_bytes())
    if preserved["confirmation"] != selection["confirmation"]:
        raise ValueError("Different plan")
    print(len(preserved["backups"]))

if "FRG_maintenance_report.json" in reports:
    actions = json.loads(reports["FRG_maintenance_report.json"].read_bytes())
    archive, = [p for p in m["products"] if p["product_key"] == "archive"]
    if (actions["archive"] != archive["name"]
            or actions["archive_sha256"] != archive["sha256"]):
        raise ValueError("Different archive")
    print(actions["outcome"], actions["diagnostics"])
    for step in actions["actions"]:
        print(step["action_id"], step["operation"], step["outcome"],
              step["effect_id"], step["effect_state"], step["blocked_by"])
```

Use section 3 first. If the confirmation differs, stop and resolve the mismatch. The backup report maps each proposed source path to retained `location`, `effect_id` and `sha256`. Equal bytes can share one retained object. The report can exist even if a subsequent check of the source directory blocks the work. Verify the retained bytes before relying on them.

The later report links the archive to the source actions. Match the action IDs and paths back to the plan. Check `findings`, `diagnostic_refs` and the current source and destination for each affected entry. A failed move can block dependent deletions in that family while another family succeeds. A confirmed effect can coexist with a failed action when its result has already changed. An exception can leave no action rows.

The summary phase can still be `archived` with `maintenance_status="failed"`. Keep the verified ZIP. Do not infer success or absence of changes from the overall task outcome, a missing report or an empty list. When an effect is unknown, preserve its ID and evidence before considering another operation. Even if a source path is now absent, that observation cannot tell you who removed it.

## 6. Reopen a run after an interruption

Use the original task name, exact `run_id`, state directory and output root. Obtain the ID from the earlier result, submitted handle or run record. Do not substitute the newest directory. Ensure the original run has stopped and the profile is available to this caller.

**Reopening can write.** The workspace may reconcile delivery effects, update product checkpoints or reconstruct the manifest. For an inspection that must leave the evidence untouched, preserve the original state and restrict the inquiry to separately available records and files.

```python
from stratbox.sdk.analytical import AnalyticalWorkspace

workspace = AnalyticalWorkspace(state_dir, output_root=output_root, mode="offline")
result = workspace.open_result("frank_rg", run_id)
```

This example assumes the same local setup as section 2. Repeat section 1 using the returned object. If a location, run binding, lock or checkpoint fails verification, stop and resolve the conflict. A fresh run cannot recover the history of this one.

- A reconstructed manifest can have empty `metrics` and lack detailed unit rows. Look for the verified reports. Keep any available action IDs and the distinction between an earlier report and a later check.
- A changed required file can turn the reopened execution into `failed`. Earlier `cancelled` or `unknown` can remain. A report can still be readable when there is no verified ZIP.
- Reopening checks output files and their delivery evidence. It does not repeat the source changes, reconstruct missing maintenance evidence or verify all the retained May originals. A routine check can return an updated assessment without rewriting the existing manifest on disk.

## 7. Which inquiry comes next?

For a managed data space, `space.preflight("frank_rg")` and `space.run("frank_rg")` use registered and incoming reports. They can reject an unreadable newer workbook while keeping a prior one available. The managed check `container_and_preview.v1` includes a bounded workbook preview. The managed task selects originals and does not produce this standalone ZIP or offer these source changes. The example functions `preview_frank_directory` and `apply_frank_directory` also have their own plan and preservation rules. Their digest is specific to that plan.

For a missing earlier workbook, distinguish the action that moved or deleted a source from the effect that retained its bytes. The latter is the one named in `backups`. Preserve its location, digest, exact source association and owning profile. If the profile or its history cannot be identified, a file with the same name is insufficient evidence.

## Related reading

- [Check regional observations](../08-Recipient-verification/03-Current-Frank-RG-observations.md) for a separate named records goal, including units and the dates inside a workbook.
- [Check a retained file](../07-Monitoring-and-recovery/04-Current-file-repair.md#1-identify-the-original-file-operation) when the retention effect ID and its authorized local profile are available.
