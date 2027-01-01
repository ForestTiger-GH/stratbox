# Can opening a standalone result change the files?

**Yes. `AnalyticalWorkspace.open_result` can reconcile a delivery, update a product checkpoint and write a manifest.** A handle that failed while publishing the manifest can belong to a run with a usable workbook. A recovered workbook can still lack the original work measurements.

This guide is for the current standalone `AnalyticalWorkspace` in Stratbox `26.1229.1437`. For a managed `DataSpace` see [source batch recovery](05-Current-source-batch-recovery.md), [a saved regional edition](../06-Edition-and-delivery/04-Current-regional-period-books.md#4-reopen-the-exact-result) or [a notebook handoff](../05-Execution-and-evidence/04-Current-notebook-steps.md#5-recover-the-same-run-after-a-failed-handoff). Those callers have their own recovery rules.

For a managed shared directory, [identify the publication attempt](../06-Edition-and-delivery/05-Current-shared-publication.md#2-recover-the-selected-files-and-the-attempt) before considering another transfer.

For an exchange release, [inspect the saved key before calling the publication audit](07-Current-exchange-reports.md#1-was-the-file-there). The audit can restore a missing file.

## Contents

1. Decide whether to open the result at all.
2. Recover the exact task and read the delivery evidence.
3. Distinguish invalid files from uncertain writes.
4. Identify what a reconstructed manifest lost.

## 1. Decide whether to open the result at all

Start with the exact task key, run ID and the original workspace and output roots. If the asynchronous task is still active, keep its handle and obtain the terminal result or exception. A polling timeout is not a terminal result. Preserve the first diagnostic and any record of a cancellation. A file can be confirmed before a later stop.

| Evidence | Registered location | What to keep |
| --- | --- | --- |
| Run state | `<directory>/<task>/runs/<run_id>/run.json` | Task, run, recorded output location, request identity, status and available totals |
| Individual product checkpoints | `products/` under that run state directory | Product key, file name, effect, identity, role and delivery state |
| Published manifest, if present | `<output_root>/<task>/<run_id>/manifest.json` | Outcome, coverage, products and original observations |
| Actual files | That run's output directory | Current bytes and membership, including any separate reports |

If the job is strictly to preserve the original evidence, capture the available records under the applicable access rules and stop here. Reopening takes a lock and can change those records. A new task invocation would create a different run. Moving files to a guessed location, removing a conflicting manifest or editing the checkpoint would destroy evidence needed for comparison.

## 2. Recover the exact task and read the delivery evidence

Use an authorised workspace with the original roots and provider scope. Use the actual ID, for example `handle.run_id`, or `manifest["task"]["run_id"]` from the saved result. The accepted shape is eight digits, `T`, six digits, `Z-` and twelve lowercase hexadecimal digits. A matching shape alone cannot identify the task.

Only with permission for recovery, open that exact pair. Here `workspace`, `task` and `run_id` refer to the objects and identities above.

```python
saved = workspace.open_result(task, run_id)
doc = saved.manifest
print(doc["task"]["name"], doc["task"]["run_id"], doc["outcome"])
print(doc.get("failure"), doc.get("coverage", {}).get("groups"))
for product in doc["products"]:
    print(product["role"], product["name"], product["delivery"],
          product.get("effect_id"), product.get("diagnostic"))
print(saved.downloads())
print(saved.files(role="report"))
```

A missing state file, redirected run directory or mismatching identity stops the check. When a manifest exists the reader checks its schema, run, task and request digest. It compares product bindings by key, including destination name, effect ID, digest, size, role and required flag. A managed selection requires its applicable space. Keep the refusal and seek the corresponding original state if anything disagrees.

## 3. Distinguish invalid files from uncertain writes

Read the returned product rows even when the outcome looks familiar. For a tracked copy, confirmation joins an effect receipt for the same provider scope, destination and byte identity to the current file check. Where ZIP membership is recorded, the count and set of names must match too.

| Finding | What to do next |
| --- | --- |
| `confirmed` | Check role and coverage for your use. `downloads()` takes available result files, falling back to workbooks. A report stays a report. |
| `initiated` or `unknown` in the old records | Reopening can try to reconcile an unsettled effect. If still unknown, keep its ID and seek evidence from that owner before another action. |
| `delivery.effect_not_confirmed` | A pending, uncertain or failed copy lacks a receipt or has a rejected one. Inspect the recorded attempt before deciding if a new copy is warranted. |
| `delivery.postcondition_changed` | The current proof, bytes or membership failed verification. Preserve the discrepancy and [check the file operation](04-Current-file-repair.md#2-check-what-survives). |

For example, the only primary file changes while an independent report remains intact. Reopening can show failed execution, no primary downloads and one report. A required invalid product can lower execution to failed except when cancellation or uncertainty already governs it. With an existing manifest and no initiated or unknown products, the returned check can differ from the manifest still on disk. Keep the time and result of the check.

## 4. Identify what a reconstructed manifest lost

Suppose the task reached finalisation with a complete group and a confirmed primary. Publishing `manifest.json` then failed. Keep the failed handle as evidence of that failure. Reopening can use the checkpoints and current proof to write a manifest with successful execution and the interruption marker `analytical.interrupted`. An earlier stop, an invalid product or an unsettled effect can give a different result.

In the missing-manifest branch, pending group positions move to `not_attempted`. The available group totals and any recorded fulfilment can survive. The new `coverage.units`, `coverage.units_by_group` and `metrics` mappings are empty. The original timing, parallelism and physical work breakdown are absent. An empty mapping cannot establish zero calls, zero cost or individual success. The saved stream and starting position can help [look for journal facts](../05-Execution-and-evidence/03-Current-execution-observations.md#4-how-far-back-should-i-read), subject to retention.

Report separately what happened to the original attempt, what the recovery verified, which files are usable and which measurements are unavailable. A verified workbook answers only part of that inquiry.
