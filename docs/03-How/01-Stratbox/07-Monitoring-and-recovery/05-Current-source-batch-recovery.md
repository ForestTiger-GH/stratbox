# Recover a current DataSpace source batch

**Find the parent run ID and the original position of each member before resuming.** A skipped member can leave a gap in the receipt list. Resuming can create a new run for the very first child, even when its original file is reused.

This guide covers `sources_batch` in the managed `DataSpace` interface of Stratbox `26.1229.1437`. For `StrategyBox` use [the direct cascade guide](../05-Execution-and-evidence/02-Current-source-cascade-results.md). For an `AnalyticalWorkspace` see [standalone result recovery](06-Current-workspace-result-recovery.md). Opening that result can write a new manifest.

## Contents

1. Recover the request and its parent.
2. Match the original positions to child receipts.
3. Separate execution, coverage and useful files.
4. Decide whether to resume the same request.

## 1. Recover the request and its parent

Use the original authorised data space, here called `space`. Retain the ordered `members`, options, parent plan digest and routes, plus the run ID from the handle or the result. An exception after a recorded stop can carry `batch_run_id`. Keep that value and the diagnostic. An arbitrary exception need not leave a usable parent receipt.

A batch takes one list or tuple of 1 through 10,000 members. A string names a target. A mapping can supply the action, target, issue and applicable arguments. The default `action_id` is `scenario.series.refresh`, and `required` defaults to true. Use a Boolean, including for an optional member. A nested batch is excluded. A new managed request uses `sources_batch` even if an old receipt is readable under `cascade.sources.refresh`.

Read the parent by its exact ID. A list of successful saved runs can omit precisely the interruption you want.

```python
parent = space.open_result("sources_batch", parent_id)
doc = parent.manifest
print(parent.run_id, doc["outcome"], doc.get("retry"))
for pos, member in enumerate(doc["space_request"]["members"]):
    print(pos, member["action_id"], member["required"], member["digest"])
for row in doc["children"]:
    print(row["ordinal"], row["task"], row["run_id"], row["snapshot"])
for gap in doc["failures"]:
    print(gap["ordinal"], gap["required"], gap["error"], gap.get("run_id"))
```

Check the actual member file identities, outcome, action inventory and lineage if opening is refused. A different space, altered attachment, changed file or inconsistent snapshot can prevent verification. Preserve both the original evidence and any conflict. A list of digests cannot reconstruct the arguments of lost requests.

## 2. Match the original positions to child receipts

Positions start at **zero**. Consider three requests A, B and C, with B optional. A and C succeed. B has a handled absence without a child receipt. The two rows have ordinals 0 and 2. The second row describes C.

Use `child = space.open_batch_child(parent_id, 2)` for C. Compare `child.run_id` and `child.snapshot_id` with that row. In `child.manifest["space_lineage"]` compare the parent ID, ordinal and request digest to the corresponding parent and prepared member. Use `child.actions()` for recorded actions. A reused selection can have none.

- At position 1 in this example, expect `LookupError` because there is no unique child receipt. Inspect the corresponding failure. A different failed member **can** have a receipt.
- An invalid ordinal, including a negative one, or a child with the wrong task, snapshot, parent or digest cannot be used. Keep the original positions even for two identical requests.
- A handled publication or data problem can permit later work. A file error naming a filesystem path can propagate instead of leaving a gap. A critical failure can also escape. For cancellation or an unknown outcome, check where admission stopped before interpreting absent later rows.

## 3. Separate execution, coverage and useful files

Use both fields of `doc["outcome"]`. For this batch, a successful or partial child is useful if it has a selection, a value proof or a dataset. A failed child with a diagnostic alone cannot supply that evidence.

| Situation with ordinary complete deliveries or handled absences | Execution | Coverage |
| --- | --- | --- |
| All three deliver useful complete results | `succeeded` | `complete` |
| A and C deliver, B is absent and optional | `partial` | `partial` |
| Same files, B required | `failed` | `partial` |
| All absent, even if all optional | `failed` | `none` |

A partial child also counts among the failures, so check its required flag. A stop sets execution to the stopping state. For coverage, a conflict takes precedence, then an unknown stop or unknown coverage with useful work. Otherwise no useful delivery gives `none`. With useful work, a failure, stop or partial or absent child coverage can leave `partial`. Verification of a single file leaves all other positions to be accounted for. The deduplicated `batch_result_keys` list cannot count fulfilled occurrences.

## 4. Decide whether to resume the same request

First distinguish a request to **inspect** earlier work from permission to **start** another execution. For an inspection, stop after §§1–3. Prepare the same logical selection on the current open space for a possible resumption.

```python
plan = space.prepare("sources_batch", members=members)
print(plan.digest, doc["space_lineage"]["request_digest"])
print(space.routes.digest, doc["routes_digest"])
review = space.preflight(plan)
print(review.summary())
```

These comparisons can rule out resumption. They cannot approve it by themselves. Check all of the following.

1. The previous parent was `cancelled`, `failed` or `partial`. A successful parent has no interrupted work to resume. An `unknown` parent or recorded child requires the responsible owner to resolve the effect first. If it stays unknown, stop.
2. The plan is current and the logical request and routes match. Changing only order or a required flag can invalidate the match. A changed request needs a separate decision.
3. Each recorded ordinal is unique and in range. The verified child refers to the same parent, position, request and snapshot. Resolve any conflict on the child's selected files. A missing row is different from a row whose evidence cannot be verified.
4. Current inputs, publication policy and possible repeated effects are acceptable. A [batch review](../01-Discovery-and-preparation/04-Current-review-and-submission.md#2-choose-between-the-plan-and-the-review) cannot require a frozen choice inside each child.

Only with renewed authority call `next_result = space.resume_batch(plan, parent_id)`. The call validates the prior receipts and executes the plan again under the active policy. Keep both parent IDs and compare every position, including earlier successes. A new child ID over the same original is possible. If the reply is lost, seek the new receipt and any destination evidence before considering another call. For a lost shared publication from a notebook, use [the saved run handoff](../05-Execution-and-evidence/04-Current-notebook-steps.md#5-recover-the-same-run-after-a-failed-handoff) instead.
