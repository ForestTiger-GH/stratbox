# What will a current series refresh write?

**Supplying `destination` requests a saved copy even with `retain=False`.** Asking to receive just the dataset still leaves that write in the plan. With alignment enabled, the returned dataset can differ from the one sent to storage.

This guide covers a direct `StrategyBox` call to `scenario.series.refresh` in Stratbox `26.1229.1437`. For a managed data space, [check the prepared task and its review](04-Current-review-and-submission.md) instead. Managed actions can compute their own addresses.

Before choosing the target, [look up its exact identifier](08-Current-source-identifiers.md) and [check the supported actions](07-Current-publisher-sources.md#4-can-the-selected-source-perform-the-operation).

## Contents

1. Identify the dataset at each step.
2. Choose the destinations and returned references.
3. Inspect the request before any write.
4. Recover evidence after a missing result.

## 1. Identify the dataset at each step

Start with the exact source, issue, catalogue and values you supplied. The recipe checks which input keys are present. Follow the first applicable row. A failed check is a reason to stop and examine the input. Supplying several possible inputs gives no assurance of fallback.

| First applicable input | How the dataset is obtained |
| --- | --- |
| `dataset` | Validate the supplied dataset. |
| `tables`, then `physical`, then `material` | Extract from the first of these present, with the applicable issue. |
| A fixed URL source with none of `index`, `listing`, `location` supplied | Check the source and use the evidence from the check for extraction. |
| Other source lookup | Check the selection, acquire the selected material, extract the members and merge. |

These choices still depend on a compatible source and accepted inputs. In particular a shorter route can still require validation of the source, layout or coordinates. Check that the selected issue and assessment answer your question before using a number.

Call the result of that stage **X**. With `align=True`, call the aligned result **Y**. Otherwise Y is X. The return ports `dataset` and `assessment` describe Y. The following writers have separate instructions.

## 2. Choose the destinations and returned references

| Requested work | Input to the writer | Destination input | Output to ask for |
| --- | --- | --- | --- |
| `retain=True` or the presence of `destination` | Encoded X | `destination` | `retained_reference` |
| `ingest=True` | X | `dataset_destination` when present, otherwise `destination` | `dataset_snapshot_ref` |
| `product=True` | Product prepared from Y | `product_destination` | `product` and `product_reference` |

Read the first column as parameters and input presence. The destination alone triggers the first row. The other two rows need their switches. Each selected row adds required work even if you leave its reference out of `outputs`. A missing or unsuitable location can still prevent completion.

Suppose you want a snapshot of X and an aligned dataset for inspection. Use `align=True`, `ingest=True`, `retain=False`, no product, and supply **only** `dataset_destination` among those addresses. Request `dataset`, `assessment` and `dataset_snapshot_ref`. If you change just that input name to `destination`, the recipe asks both the file store and the dataset writer to use it. Those providers can interpret a name differently. Stop and separate the destinations if you want both. Neither variant gives the dataset writer Y when alignment changes X.

The short name `reference` selects the retained artifact when that row is active. Only in its absence does ingestion supply the alias. A product alone supplies no such alias. Ask for the two specific references when you need to prove both writes.

## 3. Inspect the request before any write

With a trusted open `box`, a supported `source` and its typed `data` already available, this inspection deliberately combines a file destination and a prohibition on effects. It stops before submission. The destination is illustrative.

```python
from stratbox.actions.model.invocation import ExecutionConstraints

plan = box.prepare(
    "scenario.series.refresh", target=source,
    inputs={"dataset": data, "destination": "copy.json"},
    parameters={"retain": False}, outputs=("dataset",),
    constraints=ExecutionConstraints(allowed_effects=frozenset()),
)
view = box.describe_plan(plan)
report = box.preflight(plan)
print(view.get("effects"), report.admissible, report.truncated)
for check in report.checks:
    print(check.code, check.status, check.conditional)
```

If preparation succeeds and assessment reaches the effect check, expect `admission.effect_constraint`. The artifact commit declares `storage.write`. Ingestion declares `dataset.write`. Remove unintended work and prepare again with the original restriction. An empty `destination_scopes` adds no location restriction. It cannot express a prohibition on writes.

[Check the catalogue, plan and scope details](01-Current-action-discovery.md#5-inspect-a-prepared-request). A declared forbidden effect on an alternative can block the whole plan even when a missing conditional provider alone would leave it admissible. A truncated assessment is blocking. Actual destination, replacement and deletion checks can still stop a permitted kind of work later. Check `admission.destination_constraint`, `admission.replacement_constraint` and `admission.deletion_constraint` against the specific operation.

Only an authorised execution should reach `box.run(plan)` or `box.submit(plan)`. Both start work. A direct `box.invoke(...)` also prepares and starts work. Review changes in a fresh plan. In a [direct cascade](../05-Execution-and-evidence/02-Current-source-cascade-results.md) a nested request can retain its required commit even with just one projected dataset. If `cascade.member_policy_unsupported` identifies a member constraint, keep that protection and handle the request separately.

## 4. Recover evidence after a missing result

Save the run identity, intended destinations, selected outputs, diagnostic codes and any effect IDs. Check each writer separately. A type or acceptance failure can hide the output after a successful write. A missing run record alone cannot rule out preparation or provider selection.

- For a file, [find the matching effect and verify the actual bytes](../07-Monitoring-and-recovery/04-Current-file-repair.md#1-identify-the-original-file-operation). Check the product separately if requested.
- For ingestion, compare the snapshot identity and the dataset writer's evidence for that destination and X. A retained file reference proves neither the snapshot nor a write of Y.
- For `effect.acknowledgement_persistence_failed` or another uncertain outcome, keep the same owner, resource and intended work. A matching confirmed claim can return the earlier receipt. An unknown claim can stay unresolved after inspection. Hold any replacement or fresh attempt until the owner settles it. A rejection can permit a new claim after the cause and permissions have been checked.

If only the visible aligned result survives, you cannot infer the bytes of X, a successful write or the absence of one from that result.
