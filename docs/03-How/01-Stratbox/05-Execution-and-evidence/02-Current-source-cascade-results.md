# Which issue supplied the second dataset?

**If October failed, the second dataset can belong to November.** In `cascade.sources.refresh`, the ordinary `results` tuple packs the values that qualified for collection. The `outcomes` tuple records individual positions, including failures. Match those records to the original request before labelling any value.

This is a guide to the local Python SDK in Stratbox `26.1229.1437` at revision `e082529b`. It describes the implemented controls and uses a hypothetical omission. It covers a direct cascade of supplied materials or explicit `scenario.series.refresh` requests, each for a single known issue and its ordinary `dataset` output. No example submits work. The guide cannot establish the state of a running installation.

## Contents

1. Recognize which request the SDK prepared.
2. Locate both outputs of the original run.
3. Match datasets to requested positions.
4. Decide whether the months can be combined.
5. Explain a failed member.
6. Recover after interruption or closure.

## 1. Which request did the SDK prepare?

For an existing run, use the original ordered list, its plan and its separate record of expected sources and issues. Keep repeated entries. The following **preparation example** explains the fields. It assumes an open `StrategyBox` called `box` and three already available, identified materials in `by_issue`, keyed by their issue dates. Do not prepare a replacement to identify an old run.

```python
expected = tuple(("fns.sme", day) for day in
                 ("2026-09-10", "2026-10-10", "2026-11-10"))
members = tuple(
    {"action_id": "scenario.series.refresh", "target": source,
     "inputs": {"material": by_issue[day], "issue": day},
     "outputs": ("dataset",), "required": i != 1}
    for i, (source, day) in enumerate(expected)
)
plan = box.prepare("cascade.sources.refresh", inputs={"members": members},
                   outputs=("results", "outcomes"))
```

Here September and November are required. October alone is optional. A member supplied as an `InvocationRequest` is required. A mapping can set the Boolean `required` to `False`. Each scenario selects one declared port. If you name its outputs explicitly, specify just the selected port. A separate member time anchor or a change to its execution constraints can cause preparation to fail.

Use `box.describe_plan(plan)` with the original box and check the build, selected catalogue and identity. The description is paged. It can still say `admission="pending"` and `execution="not_observed"`. Inspect the prepared object for details such as optional positions.

```python
data_ref = plan.outputs["results"]
report_ref = plan.outputs["outcomes"]
if data_ref.task_id != report_ref.task_id or (
    data_ref.port, report_ref.port, data_ref.path, report_ref.path
) != ("items", "outcomes", "", ""):
    raise ValueError("Check the output selection")
task, = (t for t in plan.tasks if t.task_id == data_ref.task_id)
print(task.task_id, task.kind, task.completion)
if task.kind == "collect":
    print(len(task.items), sorted(task.optional_items), task.min_items)
elif task.kind == "map":
    print(task.template.action_id, task.item_output, task.window, task.max_items)
```

This inspection assumes a nonempty direct request with both outputs. Read the original inputs alongside the task.

| Members | Expected control | Meaning |
| --- | --- | --- |
| Scenario requests as above | `root/results`, `collect`, `all_selected` | Three members, optional position `[1]`, minimum one. Both required members still have to qualify. |
| A tuple of materials for a common target | `root/refresh`, `map` | One scenario template, output `dataset`. The window bounds the number of active members. Check the effective maximum count and completion rule. |
| Explicitly empty tuple with `allow_empty=True` | No tasks, two literal empty tuples in the plan | Skip the reference inspection. The plan itself requests no issues. |

Mixing materials and requests produces `cascade.mixed_members`. Without explicit permission, empty input produces `cascade.members_required`. The count must fit the effective `max_items` limit, at most 10,000. For a nonempty group of explicit requests, allowing an empty answer lowers the minimum to zero. Required members remain required.

A material map with `eligible_subset` can accept a nonempty subset after other members fail. Unknown outcomes, cancellation or failed expansion can still prevent success. With `all_selected`, every member must qualify. For explicit scenarios the outer collection keeps its own rule. Passing `completion="eligible_subset"` to the cascade cannot turn a required scenario into an optional one. A window on a child operation does not limit the number of explicit scenarios in this collection. Neither form selects the first member to finish.

## 2. Locate both outputs of the original run

Use the existing result from `box.run` or `box.invoke`. If you submitted asynchronously, take `expected_run_id` from the original `handle.run_id` and use `handle.result()` when ready to wait. For a synchronous call retain the returned object and the run ID recorded with it. If the owner discarded the plan or the original selection, limit your claim to what the surviving record says.

```python
if not (plan.action_id == result.action_id == "cascade.sources.refresh"
        and plan.fingerprint == result.plan_identity
        and plan.catalog_identity == result.catalog_identity
        and plan.intent_id == result.intent_id
        and result.run_id == expected_run_id):
    raise ValueError("Different plan or run")
names = tuple(result.outputs)
print(result.outcome, names)
```

Two runs of the same plan can have different `run_id` and `binding_id`. Keep both with any observations. Check `result.scopes` for the root and, with explicit requests, entries such as `root/member1`. The outer `result.require()` accepts a succeeded run even when an optional member failed.

| Returned names on an open result | What you can inspect |
| --- | --- |
| Both `outcomes` and `results` | Check membership and attribution below. Inspect the run decision independently. |
| `outcomes` alone | The report can survive a failed collection. Look for each recorded failure. The amounts remain unavailable through this result. |
| `results` alone | Inspect individual dataset labels. Leave the correspondence to requested occurrences open. |
| Neither | Check the original output selection, run diagnostics and lifetime. Even completed work can lose its outputs during final recording or retention. |

A tuple of two values inside a failed collection need never reach the caller. The outer data port can reject such a result while the diagnostic report is still available. A missing named output on an open result raises `KeyError`. This differs from a present output containing an empty tuple.

## 3. Match datasets to requested positions

For this check use the complete original `expected` sequence, the verified direct request in section 1 and its open result in section 2. Require the ordinary single-issue dataset selection throughout. Do not apply the rule to a diagnostic collection, a different selected port, a merged issue or a nested delivery report. A report can contain a failed value or a whole tuple as one item.

```python
def match_issues(result, expected):
    if not {"outcomes", "results"}.issubset(tuple(result.outputs)):
        raise ValueError("Need both returned ports")
    report = result.output("outcomes")
    if tuple(m.ordinal for m in report) != tuple(range(len(expected))):
        raise ValueError("Incomplete or reordered report")
    contributing = [m for m in report if m.outcome in ("succeeded", "partial")]
    values = result.output("results")
    if len(contributing) != len(values):
        raise ValueError("Value count disagrees with member outcomes")
    matches = []
    for m, dataset in zip(contributing, values, strict=True):
        source, issue = expected[m.ordinal]
        if not source or not issue or (dataset.source_id, dataset.issue_id) != (source, issue):
            raise ValueError(f"Check the issue at position {m.ordinal}")
        matches.append((m.ordinal, m.outcome, dataset))
    return report, tuple(matches)

report, matches = match_issues(result, expected)
```

The position of a contributing member in `results` equals the count of earlier contributing members, starting at zero. Collection visits positions in declaration order. A map sorts its results by original position before returning them. A partial member can occupy a position even if you later decide to withhold its value. Keep the entire report alongside the matches.

| Original ordinal | Issue | Hypothetical outcome | Where to look |
| --- | --- | --- | --- |
| 0 | 10 September | `succeeded` | `results[0]` |
| 1 | 10 October | `failed` | `outcomes[1]`, no dataset |
| 2 | 10 November | `succeeded` | `results[1]` |

Pairing both tuples from the start would label November as October and drop the final report entry. The example instead returns matches for 0 and 2. If the October request had been required, its failure would also defeat the collection. Check which outputs actually survived before attempting any match.

## 4. Can the three months be combined?

The example identifies two issues. It cannot supply an October observation, a zero for October or three complete months. An issue date identifies the release. Read the observation period from the data before assigning it to a statistical month.

1. For a complete answer require a successful run, the expected population, a successful member for **every** required analytical position and a matching dataset. An optional request can still be essential to your calculation. Investigate `partial`, `failed`, `unknown`, `cancelled` or any other exception separately.
2. Keep the ordinal as well as `member_key`. The same material can occur twice. Equal labels can also conceal a correction. For a specific revision compare `dataset.identity` to an independently retained identity of that dataset. Check the applicable `dataset.source_uses` against the selected material, including `use.coordinate.material_identity` where present. The whole dataset and its input bytes have different identities. If the evidence is absent or conflicting, leave the revision open.
3. Inspect `dataset.assessment`, actual rows and their units, coverage and definitions for the intended use. A matching issue can have a missing row. A balance on each of three dates and a flow during each of three periods require different calculations.

## 5. Why did one member fail?

Start with the exact ordinal in a complete report. For the October example use the following inspection with the original open box. With a shorter report locate a recorded position by its `ordinal` and leave unreported positions unresolved.

```python
member = report[1]
print(member.outcome, member.available_stages, member.effect_state)
print(member.diagnostics_omitted_count, result.diagnostics_omitted_count)
for ref in member.diagnostic_refs:
    try:
        occurrence = result.diagnostic(ref)
    except KeyError:
        print("Occurrence unavailable")
        continue
    detail = box.describe_diagnostic(result, ref)
    print(occurrence.code, detail.get("title"))
```

A member lists up to 256 distinct diagnostic references. Its omission count and the run's count cover different losses. Check `result.failure_refs` and `result.diagnostic_codes` too, especially if the report is absent. An empty list cannot clear a failure. The description uses the result's catalogue and can itself be bounded.

A member can retain earlier `references` and `available_stages` even though its final checks failed. Optionality changes the parent's requirement. The child's own checks and effects still apply. In a request with a destination even asking for a dataset alone can leave a retention obligation. Check `result.effect_ids`, `result.effects` and `result.unresolved_effect_ids` before considering another operation. Reconcile an unknown effect with its owner.

## 6. What survives interruption or release?

- **Wait interrupted.** Check `handle.done()` on the same handle. A wait timeout establishes no final outcome. Waiting again can return the same result. A new submission creates a separate attempt.
- **Cancellation or failed expansion.** A known membership can include cancelled entries that never started. If the map could not establish membership, look for `map.membership_unavailable`. A failure while expanding can leave only an initial segment. Compare against the original count even when all reported ordinals are consecutive.
- **Closed result.** A normal `result.close()` or leaving its context releases the outputs. A later `result.output("results")` raises `value.result_closed`. The same object still has its run and diagnostic metadata. An empty list of names after closure cannot tell you which outputs were previously present.
- **Lost session.** Use an independently retained, authorized copy of the selection, issue evidence and results if available. A run ID and work counts alone cannot recover the months. Record the gap if no adequate evidence survives.

## Related reading

- [Inspect a prepared request](../01-Discovery-and-preparation/01-Current-action-discovery.md#5-inspect-a-prepared-request) to check a short plan description.
- [Read one action](01-Current-work-accounting.md#2-read-one-action) to separate a retained count from an available output.
- [Check the quarterly inputs](../04-Integration-and-calculation/01-Current-quarterly-workflows.md#1-direct-quarterly-conversion) when you have selected comparable observations.
