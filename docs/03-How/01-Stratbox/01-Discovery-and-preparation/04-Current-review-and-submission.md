# Can I submit this DataSpace review?

**Look at `review.witness` before choosing what to submit.** A complete-looking review can be ineligible for exact submission. A review that records a missing input can be eligible and still lead to a failed result.

This is the current managed Python interface in Stratbox `26.1229.1437`. Use a trusted open `DataSpace` named `space` with the intended root, routes, catalogue, mode and access policy. A [direct SDK refresh](03-Current-series-refresh-writes.md) uses different controls.

## Contents

1. Recover the actual request.
2. Choose between the plan and the review.
3. Identify access during discovery and the life of an observation.
4. Decide what to do when submission or execution changes the answer.

## 1. Recover the actual request

Start with `plan = space.prepare(task, **options)` for a task, or `plan = space.prepare(request)` for a named request. Preparation fixes logical choices. It does not reserve a publication. Keep the original arguments and the live space. Do not pass amendments with a prepared plan or named request.

```python
review = space.preflight(plan, discover=False)
print(plan.task, plan.digest, len(plan.goals), len(plan.children))
print(review.summary(), len(review.resolutions), bool(review.witness))
for item in review.items:
    print(item.target, item.issue, item.action, item.reason)
```

Compare the intended source, periods, retained roles and output with the plan. Check the actual task even when the caller said `build`. A recognised analytical task name can select a task alias. A dated source build can become a named request. Others can carry explicit normalised goals. In the registered series adaptation the choice of `wiki`, `records` or `originals` as the result adds that role to retention. Offline operation can still write.

Keep the [catalogue options](02-Current-analytical-task-catalogue.md#3-check-what-survives-in-a-managed-plan) for the actual caller. On reopening a space, prepare again. A new live binding can differ even with the same logical digest. Changing a root, routing table, catalogue, policy or member order calls for a new check.

## 2. Choose between the plan and the review

A witness represents the resolved choices that execution will compare again. The review needs **exactly one resolution** and either nonempty `plan.goals` or the task `statistical.goals`. Check the returned witness itself. One resolution can contain several issues or many related goals.

| What you prepared | What to check | What may be submitted after authorisation |
| --- | --- | --- |
| Ordinary analytical task such as the [period books](../06-Edition-and-delivery/04-Current-regional-period-books.md#2-review-a-closed-month) | Required inputs, permitted gaps, reuse and writes | The plan, if current resolution at execution is acceptable |
| Explicit goals | Ordered occurrences, candidate problems, alternatives, shared work and required validation | The review with its witness for the represented choice, or the plan for fresh resolution |
| Named request, such as the [register panel](../06-Edition-and-delivery/03-Current-register-panel-and-file-offers.md#2-check-the-request-before-submission) | Selected and rejected routes, dependencies, pending checks, outputs and retained roles | The witnessed review for the compared graph, or the plan for fresh resolution |
| Ordinary [source batch](../07-Monitoring-and-recovery/05-Current-source-batch-recovery.md) | Every child in order with its required flag | The parent plan. Even one visible child resolution gives no parent witness. |

`review.closed`, `review.counts` and `review.gaps` help explain coverage. None establishes permission, exactness or eventual success. For instance, an unchanged `historical_input_required` decision can survive comparison and still leave no coverage. Obtain the historical observation if it exists. Today's live page cannot establish an absent earlier capture.

If the choice must remain as reviewed, stop when the witness is missing. Where it is present and the work has been approved, use **one** of `space.run(review)` and `space.submit(review)`. Passing `plan` instead permits fresh resolution without the comparison to that review. The same two verbs start work with a plan. The asynchronous call returns a handle. Keep its run ID and inspect its eventual result or exception. The worker rechecks the plan after entering the execution gate.

## 3. Identify access during discovery and the life of an observation

An ordinary listing review with `discover=True` can contact a publisher for an index. Decide whether that access is permitted before asking. Named inspection and the explicit goal resolution use their own paths. Adding the flag to a named request does not start the ordinary listing procedure. A preview is no proof of a later download, a valid body or a free observation.

For the ordinary index pool, the open binding and the plan digest must still match. A stored preview entry expires **60 seconds after observation**, checked at the start of the next pool use. A simple hit leaves the deadline alone. For example, observe A at elapsed second 10. Another discovery beginning at 69 can reuse A. If that discovery observes B at 71, it need not remove A in mid-review. A new start at 72 drops A. B expires at a start at or after 131. Changing the plan can clear both sooner. Finishing a run closes the pool. These times concern index reuse only. They give no lifetime for approval or guarantee of source freshness.

Two series can share a final address failure. A selection problem specific to one query can spare the other. Even a usable index may need extra pages. If both series show a denial, check `manifest["publisher_index_failures"]` when available. One failure under `preflight`, two affected decisions and zero new calls at execution are compatible. Compare [what the work counts measure](../05-Execution-and-evidence/01-Current-work-accounting.md) before attributing cost.

## 4. Decide what to do when submission or execution changes the answer

| Signal | Decision |
| --- | --- |
| `space.exact_goal_review_required` | Check §2. Use a plan only with permission to resolve again. |
| `space.preview_changed` | An explicit resolution changed. Compare newly arrived files, selected issues, actions and validation. Review again. |
| `space.binding_changed` | Inspect the live space and the unchanged plan first. A named graph can also have changed, including its access identity or a newly available record. Recreate the request from the original choices and compare. |
| A valid comparison followed by failure | Check pending validation, the actual input, selected provider, effects and coverage. Keep the run ID. Review does not freeze all future external bytes. |
| `unknown` or `reconcile_before_retry` | Identify each unsettled write. Resolve it with its owner before any repeat. Keep partial evidence separate. |

For example, suppose a technical form was missing at review. Its archive arrives before execution. An exact review can now stop before conversion. A fresh plan can use the new file. That is a changed input decision even if the request text stayed the same.

For a second example, compare two apparently equal HTTP readiness labels. The route or scope actually selected can differ. The named binding includes the access digest. An explicit resolution uses it for a fetch, revalidation or follow-up source decision. When all unit choices stay local, a change to that term alone need not change the explicit witness. Compare the actual request and decisions again before drawing a conclusion from a short summary.
