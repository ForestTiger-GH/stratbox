# Current provider operation checks in the Python SDK

**A provider can be ready while the requested read is blocked.** Look for the row naming the exact operation the command needs. A second check of the same plan can reveal a missing operation once the execution service has opened, even if nobody has attempted the read.

This guide covers `StrategyBox.preflight` in Stratbox `26.1229.1437`, revision `16a6efaa`. It describes the expected results of sequential calls with trusted definitions and adapters. You can begin with a pair of existing reports. Leave the client in its present state while you inspect them. Accessing `box.session` can start the service.

## Contents

1. Check what each report assessed.
2. Find the role, operation and diagnostic.
3. Explain a second refusal on an unchanged request.
4. Distinguish a missing method from an unresolved check.
5. Decide what to do next.

## 1. Are the reports comparable?

A **role** names a service the command uses, such as `http`. An **adapter** supplies it. The adapter can offer some **operations**, such as receiving a whole response, without offering others, such as streaming the response into temporary storage. A preflight report records what the SDK can establish before execution.

Start with these checks on the two original reports.

- Compare `action_id`, `plan_identity`, `catalog_identity` and `build_identity`. With the original prepared plan, compare its `fingerprint` to `report.plan_identity`. A preparation failure can leave no plan or build identity in the report. Resolve a [catalogue mismatch](../../01-Stratbox/01-Discovery-and-preparation/01-Current-action-discovery.md#which-catalogue-does-the-report-describe) before comparing the operations.
- Check whether both assessments used the same options. For example, `resolve_methods=False` skips the check that resolves command methods. Record the options with the call. A report alone may leave them unknown.
- Check `truncated` and `truncation_reason`. With truncation, a missing row can belong to unassessed work. Even the last command counted in `assessed_commands` can have missing checks.
- Establish whether the reports came from the same client, execution profile and stage of startup. Matching plan identities do not record which adapter operations were already known.

A managed workspace has a different interface. An ordinary `space.preflight(plan, discover=False)` returns a workspace review. Inspect its `items`, `counts`, `closed` and `http_readiness` for the workspace question. The role status there cannot replace the operation rows below.

## 2. What does the operation row say?

For a `PreflightReport` already held in `report`, inspect the following fields locally. Repeat for the other report. The code only reads the report.

```python
print(report.action_id, report.plan_identity, report.catalog_identity, report.build_identity)
print(report.status, report.admissible, report.truncated, report.truncation_reason)
print(report.required_providers, report.assessed_commands)

for check in report.checks:
    if check.phase in ("provider", "provider_operation") or check.status == "blocked":
        print(check.task_id, check.phase, check.status, check.conditional, check.code)
        if check.phase in ("provider", "provider_operation"):
            print(check.detail)
        if check.diagnostic_id is not None:
            print(report.diagnostic(check.diagnostic_id).code)
```

Match rows by task, phase and detail. One role can occur in several tasks. In the `provider` phase, the detail names a required role. In `provider_operation` it can name `http.fetch_streamed`. The latter row can exist even for an optional role missing from `required_providers`.

| Operation row | Meaning in this assessment |
| --- | --- |
| `ready`, unconditional | A selected adapter offers an operation required here. |
| `blocked`, unconditional | The known offer lacks a required operation. Read the diagnostic for the precise failure. |
| `deferred`, unconditional | The operation is required. The report has no offer against which to check it. Check the role row as well. |
| `ready`, conditional | The adapter offers the operation. The command can be taking a different path. |
| `deferred`, conditional | The check can concern an optional role, an unselected operation, an unresolved choice or a conditional task. |

Here **conditional** in a row means `check.conditional` is true. It differs from `report.status == "conditional"`. Truncation or any unconditional blocked row makes the report inadmissible. A blocked row confined to a conditional task can leave it admissible. A completed plan assessment still defers output acceptance, so even successful provider checks can leave the overall report conditional.

## 3. Why did the second assessment block?

Consider a regular standalone `StrategyBox` with an explicitly supplied HTTP adapter. The effective HTTP policy is `auto`. The adapter has a normal `fetch` method and no streaming method. It is already supplied as an object, with no factory or wrapper to open. Assume the rest of the assessment has no blocking findings and enough capacity.

The prepared command is `command.material.fetch` for a valid GET request with `placement="staged"`. It needs `http.fetch_streamed`. The same command with `placement="buffered"` needs `http.fetch_buffered`. Both rows appear in the report.

For a new local comparison, the following prepares that staged request on the intended open client `box`. Supply an already validated `RequestSpec` as `request`. If you are investigating earlier reports, keep their original plan instead.

```python
plan = box.prepare(
    "command.material.fetch",
    inputs={"request": request},
    parameters={"placement": "staged"},
)
report = box.preflight(plan)
```

| Check on the staged plan | Before the service is attached | After ordinary service attachment |
| --- | --- | --- |
| Required role `http` | `ready` | `ready` |
| `http.fetch_buffered` | `deferred`, conditional | `ready`, conditional |
| `http.fetch_streamed` | `deferred`, unconditional | `blocked`, unconditional |
| Whole report | `conditional`, admissible | `blocked`, inadmissible |

Before attachment, the client can see the declared role. It lacks a recorded set of operations. Normal service attachment captures which methods the explicit adapter offers. This inspection can identify the missing method without sending the request. The buffered row becomes ready because the method is available and the placement is known. Its conditional flag is true because this plan selected the other method.

Look for **`http.streaming_provider_required`**. For this request the adapter would need streaming support through `exchange_into`. The ready buffered row cannot satisfy the requirement. Changing to buffered placement would change the request and its memory needs. For `command.material.receive`, which also commits retained material, the streaming requirement applies regardless of the placement label.

## 4. Which other cases look similar?

- **No offer yet.** An omitted role with discovery enabled or an adapter opened on demand can stay deferred even with a service. A local operating profile can already know a file adapter's operations before attaching a service. Check the startup path.
- **Disabled or missing role.** Explicit `None` makes the role unavailable. Omission can permit a default if policy allows it. A blocked role and a deferred operation can appear together. Investigate the role first.
- **Degraded selection.** A selected binding can be degraded. Its provider check can be deferred with code `readiness.provider_bound` even if a particular operation is present. Check the effective requirements, including any required route or scope.
- **Other operation missing.** A file adapter that can read a named file might lack directory enumeration. A required `filestore.enumerate` on a known offer can block with `provider.capability_missing`. Inspect the task and operation to distinguish this from a failure during selection.
- **Later choice.** Operations on optional roles or inside conditional branches can stay deferred until the relevant work is selected. If an earlier task chooses the placement, the actual access check can fail later with a diagnostic on the run.
- **Incomplete assessment.** For example, `max_checks=4` allows three ordinary rows and reserves the last place for a capacity finding if a fourth row is needed. Look for `readiness.capacity_exhausted`. The limits on commands, diagnostics, text and bytes can also stop the report.

## 5. What can the caller do next?

1. Save the original reports and call options with the plan and the known startup sequence. Keep sensitive details local. If only a status word survives, several explanations above remain possible.
2. For truncation, address the reported limit before relying on coverage. For an offer mismatch, check the selected adapter and policy against the required operation. Preserve the access restrictions when choosing an appropriate provider. For a changed binding, follow the [startup and recovery guide](01-Current-provider-discovery.md#6-recovery-after-a-conflict).
3. For a new assessment on the same open client with its original plan and catalogue still available, use `report = box.preflight(plan)` with the intended options. This can resolve trusted command methods. It does not submit the command. If the intended request, environment or catalogue changed, keep the earlier evidence and identify the new assessment separately.
4. Treat an admissible report as a preliminary result. At execution the route, actual input, permission and outcome can still fail their own checks. For example, the request type can represent a HEAD request while the fetch command accepts GET and read-only POST. If an invocation may already have run, check its result and any relevant effect receipts before considering a repeat.

## Related reading

[Provider discovery and source activation](01-Current-provider-discovery.md) · [Finding an action and inspecting a plan](../../01-Stratbox/01-Discovery-and-preparation/01-Current-action-discovery.md) · [Reading execution evidence](../../01-Stratbox/05-Execution-and-evidence/03-Current-execution-observations.md)
