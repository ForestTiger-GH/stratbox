# Reading work counts in the current SDK and notebooks

**Three requests can give three accepted results from one physical call.** The first starts the call, the second joins it and the third uses the completed result. A notebook that opens a saved workbook can take yet another route. Start by identifying the record you have.

This guide covers the local Python SDK in Stratbox `26.1229.1437` at revision `e082529b` and the corresponding `Stratbox_CBR_Forms_Semantics_Colab.ipynb` notebook. It reconstructs the counting rules from the code. The numbers below are worked examples. They measure neither the speed of an installation nor the time a user saved.

## Contents

1. Choose the record for the question.
2. Read a running action or a final result.
3. Reconcile calls, joins, hits and failures.
4. Check a page, a group or a retry.
5. Explain the figures in a notebook.
6. Trace an earlier product without starting another run.

## 1. Which record do you have?

| Starting point | First inspection | Scope |
| --- | --- | --- |
| Action handle returned by `box.submit` | `handle.work_accounting(group_by=None)` | One action run. Also use `handle.progress(group_by=None)` for the logical outcome. |
| Action result from `box.run`, `box.invoke` or `handle.result()` | `result.work_accounting` | Final run total, without grouped rows |
| The same open execution service | `box.session.physical_work_accounting()` | Physical calls across the lifetime of that service, including other runs |
| An explicit `ProgressGroup` | `group.progress()` | Selected slots with earlier attempts included in physical effort |
| Analytical task handle | `task_handle.progress()` | Task progress including measured child actions |
| Saved managed form result | `saved.manifest` | A receipt for an identified task in one data space |

A **logical command** is a unit registered in a run. A **producer** supplies physical work, potentially for several commands. The physical call is the invocation of the execution backend. A task may register many commands, and one invocation can make several lower-level requests. Counting HTTP exchanges, workbook files or rows requires other evidence.

Keep the run ID and the original session or data space. Opening a new box cannot recreate the old service total. Two boxes using the same local profile can share that total. If preparation failed before submission, there may be no handle or run record. Go back to [the prepared request](../01-Discovery-and-preparation/01-Current-action-discovery.md#5-inspect-a-prepared-request) and the original error.

## 2. Read one action

For an action already submitted, use its existing `handle`. This example observes it without waiting for completion.

```python
sample = handle.work_accounting(group_by=None)
print(sample.run_id, sample.revision, sample.state_revision)
print(sample.phase, sample.run_outcome, sample.cancel_requested)
print(sample.total.counts.as_dict())
print(sample.elapsed_ns, sample.total.phases.invocation.sum_ns)
```

A cancellation request and a final outcome are separate fields. A timeout in the notebook's progress display ends polling. Use the same handle to check again. A new submission can repeat work or an effect.

If you already hold the action result, use `final = result.work_accounting` directly. Otherwise, when you want to wait for this action and own the result, the following block also releases its outputs on exit. Finish any authorized use of the outputs before leaving the block.

```python
with handle.result() as result:
    final = result.work_accounting
    print(final.run_id, result.outcome, result.diagnostic_codes)
    print(final.total.counts.as_dict())
```

The final summary survives a normal close. The live handle can still read final grouped pages for that run. The service removes the released result from its run index, so a later lookup with `box.session.work_accounting(final.run_id)` can raise `KeyError`. A retained summary does not reopen released outputs. After a kernel restart use a previously saved summary or the managed receipt if one exists. A run ID alone cannot restore the live handle.

Phase sums are measured in nanoseconds over **closed intervals**. Inspect `sample.total.phases.invocation.active` for current intervals. Calls can overlap. A zero sum with one active interval is possible, as is a sum greater than elapsed time. Submitting an action directly includes its implicit SDK preparation. Preparing a plan separately puts that compilation outside the execution of the prepared plan.

## 3. Why was a call counted as avoided?

Read these fields from the same `total.counts` object.

| Field | Counting event |
| --- | --- |
| `logical_commands_registered` | A command has entered the run's logical inventory. Later expansion can register more. |
| `producer_handoffs` | A producer has taken responsibility for physical work. Input preparation can still fail before invocation. |
| `invocations_started`, `invocations_finished` | The backend call starts and leaves its measured interval. The difference is `invocations_active`. |
| `backend_raised` | An exception leaves the measured call. Subtract from finished to get `backend_returned`. A normal return can still fail a later check. |
| `joined_consumers` | Another command attaches to unfinished work. |
| `joined_with_invocation` | A shared wait observes completion with evidence that the invocation took place. |
| `cache_hits` | A completed physical result is attached for this command. Acceptance still follows. |

**Avoided calls** equal `joined_with_invocation + cache_hits`. The fraction `avoided_fraction` divides this count by `invocations_started + invocations_avoided`. If both are zero, the fraction is `None`. Do not add all joins to the numerator.

Take three one-command runs with matching work and a reusable completion. Assume the first call succeeds and all three uses pass their own acceptance checks.

| Run | Started | Joined consumers | Joined with invocation | Cache hits | Avoided | Fraction |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Producer | 1 | 0 | 0 | 0 | 0 | 0 |
| Follower, after completion | 0 | 1 | 1 | 0 | 1 | 1 |
| Later consumer | 0 | 0 | 0 | 1 | 1 | 1 |

The service has one invocation in this example. Across these three runs the fraction is 2 / (1 + 2). For different run sizes, add the raw counts first. For example, nine starts in one run and one hit in a second give 1 / 10, even though the two individual fractions are zero and one.

Now vary the failure point. A follower waiting while the producer prepares inputs has one join and no observed invocation. If preparation fails before the call, these counts can be final. If the backend raises instead, the producer can record one finished call and one exception. The follower can then record one avoided invocation **even though both runs failed**. Check each outcome and its diagnostics.

Check the full command description with `box.describe` in the same catalogue if the counts surprise you. In the standard declarations, `command.material.fetch` permits a live observation to be shared. It gives no permission to reuse the completed response through this execution cache. `command.json.decode` and `command.calculate.formula` allow completed reuse. A different binding, changed inputs or dependencies, a different observation, missing authority or a retention limit can defeat the expected saving. A definition alone cannot predict a hit.

## 4. Check pages and earlier attempts

On a retained action handle, read grouped rows with `group_by="command"`. Use `"stage"`, `"family"` or `"scope"` for other views. A command can appear in more than one scope. Take the overall total once from the snapshot.

```python
def command_counts(handle):
    page = handle.work_accounting(group_by="command", limit=50)
    identity = (page.run_id, page.revision, page.state_revision)
    rows = []
    while True:
        if (page.run_id, page.revision, page.state_revision) != identity:
            raise RuntimeError("The run changed. Read again from the first page.")
        rows.extend((row.key, row.counts.as_dict()) for row in page.rows)
        if page.next_offset is None:
            return identity, page.total.counts.as_dict(), rows
        page = handle.work_accounting(
            group_by="command", offset=page.next_offset, limit=50
        )

identity, total, rows = command_counts(handle)
print(identity, total, len(rows))
```

Use a limit from 1 through 200 and a nonnegative integer offset. To select a single group, pass its exact string as `key` with the grouping and offset zero. A missing key can raise `KeyError`. Use offset zero without a key for the ungrouped total. Elapsed time can grow while both revisions stay unchanged. If pages keep moving, wait for the final result and read the pages from the retained handle.

For a separate `ProgressGroup`, read the slot records as well as the group totals.

```python
view = group.progress(offset=0, limit=20)
print(view.get("revision"), view.get("composition_revision"),
      view.get("same_composition_revision"))
print(view.get("logical"), view.get("physical"))
page = view.get("hierarchy", {})
for slot in page.get("items", ()):
    print(slot.get("slot_id"), slot.get("attempt"), slot.get("run_id"),
          slot.get("source_revision"), slot.get("history_truncated"))
print(page.get("next_offset"))
```

Use the next offset for more slots. Start over if `same_composition_revision` is false or the composition or group revision changes. Check the source revision of a slot before relating it to another observation of that member. A stable list of members alone cannot freeze their progress. For exact attribution prefer final individual records. If fields are missing or marked `truncated` or `__truncated__`, request a smaller page or a larger permitted `max_bytes` and inspect the original handles. A group can supply zero for an absent member counter. Such a zero needs confirmation.

Suppose a slot failed after starting one call and its replacement has yet to start a call. Current logical progress describes the replacement. Physical effort still includes the first start. The page limits the displayed slots, while the totals already span the group. Adding page totals repeats the same work. Only the last 20 previous attempt summaries are retained per slot. If `history_truncated` is true, the visible history cannot assign every earlier call to an attempt.

## 5. What did the notebook count?

On an existing analytical handle, inspect `task_handle.progress().physical`. In standard analytical progress, “shared calls” uses `joined_with_invocation`. The Results summary can instead show `joined_consumers`. In a standard action display the physical line can disappear altogether when the action has zero starts, even with a cache hit. Compact detail also omits that line.

In a completed local forms run, use the existing `result.manifest` or the read-only example in section 6. The printed figures come from different sections.

| Entry in the manifest | How to read it |
| --- | --- |
| `physical_work.service` | Calls counted by the workspace execution service. A missing or empty measurement is unavailable. |
| `physical_work.actions` | Settled measurements grouped by action, with plan counts and sums of intervals |
| `progress_work.logical` | Known commands, their states and the status of the total. Check for an open or incomplete inventory. |
| `progress_work.physical` | Raw counts combined from tracked actions and derived totals. The scope can read `selected_group_producers` even without an explicit user-created group. |
| `progress_work.units` | Unit milestones. A publication can reach several stages. Adding the stages can count it more than once. |

When child accounting could not be collected, a task total can be incomplete. Compare the original action record where available. To challenge a printed summary with two avoided calls, zero hits and only one joined consumer, subtract hits from avoided calls. Two joins with invocation would be needed. That exceeds the single join. Check the scope, revision and complete underlying record before drawing a conclusion.

In the forms notebook a preview can end without a result object. Repeating the Results cell after presentation can print only the run ID and outcome. File presentation can also initiate a configured transfer. For inspection alone, use the receipt below.

## 6. Which run produced this workbook?

Use the original idle local data space and exact saved run ID, with permission to inspect both runs. Close its writer cleanly first. Set `root` and `run_id` to the values for the managed forms run. This example reads metadata without requesting a new calculation or download.

```python
from stratbox.sdk import DataSpace

def inspect_receipt(reader, key):
    saved = reader.open_result("banking_forms", key)
    doc = saved.manifest
    print(doc["task"]["name"], saved.run_id, saved.snapshot_id, saved.outcome)
    print(doc.get("reused_from"), doc.get("reuse"))
    print((doc.get("progress_work") or {}).get("physical"))
    print((doc.get("physical_work") or {}).get("service"))
    print(doc.get("publisher_access"), doc.get("publisher_index_failures"))
    return doc

with DataSpace.read_only(root) as reader:
    current = inspect_receipt(reader, run_id)
    origin = current.get("reused_from")
    if origin and origin != run_id:
        earlier = inspect_receipt(reader, origin)
```

Compare the task, run and snapshot against the saved record for each. If the space is busy, recovery is required, the identifiers disagree or a receipt fails to open, stop at the records you can verify. Do not assign missing producer counts to the later run. A read-only opening checks the recorded associations. To verify actual files, follow [the selected workbook](../08-Recipient-verification/01-Current-banking-form-results.md#4-verify-the-selected-workbook).

**Reopening** returns the saved run. **Reusing a product** gives a new run ID and points back through `reused_from` to the originating run. For example, a later receipt can report two products, `computed=0` and no service figures. That is compatible with checks on the existing products. The `requests` field inside `reuse` counts newly obtained index observations on the relevant check path. It can be zero when an index was already available. It cannot settle the number of HTTP exchanges.

On this reuse path the later receipt carries forward coverage and domain metrics, with an existing elapsed time updated for the reuse check. It records reused units instead of copying the producer's physical counters. The notebook announces the reused edition and skips its usual measurement lines.

Treat the access summary separately. A heading about a saved run can be selected simply because `reused_from` is present. The later receipt's `publisher_access` and `publisher_index_failures` can come from the plan that checked reuse, including related work or a retained preflight observation. Compare both receipts and their scope. An old workbook beside a refusal does not establish that the refusal occurred when that workbook was calculated.

## Related reading

- [Reading a comparison report](07-Current-comparison-reports.md#4-which-number-belongs-to-which-attempt) separates the timed calls from the allocation check and the result shown.
- [Finding an action](../01-Discovery-and-preparation/01-Current-action-discovery.md) explains how to recover a command description and check its catalogue.
- [Saved banking form results](../08-Recipient-verification/01-Current-banking-form-results.md) covers the original request, numerical coverage and return to the notebook.
