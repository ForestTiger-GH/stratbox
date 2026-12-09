# Direct calls, prepared plans and result lifetime

`stratbox.sdk.StrategyBox` provides one entry for commands, operations, scenarios
and cascades. Discovery reads standard metadata; preparation selects exact
methods/settings and required work; the execution service owns a multicall
session backed by one runtime activation. Catalog discovery, preparation and
preflight are available before a temporary service opens.

This page describes the common call path. Source and numerical methods still
apply their explicit format, semantic and provider requirements.

## Contents

1. Discovery — inspect standard definitions and continuing source records.
2. Invocation — prepare, run and submit through the same service.
3. Results — named accepted values and independent outcomes.
4. Providers — explicit infrastructure and caller ownership.

## 1. Discovery

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    page = box.discover(kind="command", limit=20)
    definition = box.describe("command.table.interpret")
    source = box.sources.source("fns.sme")
```

The page contains an offset, total and optional next offset. Source records are
continuing table declarations, not downloaded issues or individual numerical
histories. `box.sources.list(domain_id="fns")` returns the selected source records.

## 2. Preparation and execution

`box.prepare(action_id, inputs=..., parameters=..., target=..., outputs=...)`
normalizes an `ActionIntent` and returns a validated, sealed plan.
`box.intent(...)` exposes the normalized goal when it needs a separate lifetime. `box.run(plan)` executes it. `box.invoke(...)` performs
the same preparation and run. `box.submit(...)` returns a handle with result,
status and cancellation controls. A caller-authored root definition can be
prepared against a catalog containing its dependencies.

`run()` and `invoke()` interpret `timeout` as an execution deadline and wait for
physical settlement. For an independently bounded caller wait, use
`box.submit(...).result(timeout=...)` and retain the handle. Asynchronous
`box.close(wait=False)` starts draining; a subsequent `box.close(wait=True)`
waits for the same service to finish. A caller that retains `service = box.session`
can use `service.wait_closed(timeout=...)` to wait for both settlement and
resource cleanup after initiating the drain. Already admitted commands can
open their needed providers during the drain. A close initiated from a command
returns control so the command can settle.

The target can identify a source series, calculation model or product. Input
values are supplied explicitly. Unsupported layouts and source contradictions
are diagnosed; a parser does not silently substitute other material.

## 3. Accepted outputs and lifetime

`RunResult.outcome` describes the task result. `outputs` contains named available
values, `scopes` preserves logical composition outcomes, and diagnostics retain
typed `Diagnostic` occurrences with safe context and causal references.
`result.diagnostic_codes` projects their stable codes. `result.output(name)` reads a selected
output; a single output can be read using the default name.

An output port can explicitly retain a reported diagnostic from a failed,
unknown or cancelled producer. Its presence does not establish successful
analytical completion. Collection member outcomes and journal output-use facts
preserve this distinction through wrappers and maps. See
[output use and member completion](core-execution-and-admission.md#output-use-and-member-completion).

The caller closes retained results after use and closes the client to release
its service resources. A completed result keeps its owned outputs available
until `result.close()`, even after the execution service closes. Accepted values and required effects have separate
outcomes. An optional delivery failure does not invalidate the accepted data.
Shared producer cancellation follows the remaining logical demand.
Reading a supported mutable output returns a private copy. Closing a result
releases its retained ownership; an independently admitted consumer or cache
keeps its own pin. An open completed result does not extend the deadline of a
new physical generation.

`RunHandle.snapshot()` returns a fresh dictionary with `run_id`, `action_id`,
`intent_id`, `plan_identity`, `catalog_identity`, `binding_id`, `tasks`,
`scopes`, `resources`, `waiting_tickets` and `done`. The tasks map contains
the string stage or terminal outcome of each registered task in registration
order. The `scopes` map records scope outcomes, `resources` reports current run
usage, and `waiting_tickets` maps queued task IDs to their tickets. These fields
come from the same observation of the run. `ExecutionService.status(run_id)`
uses the same snapshot. Editing the dictionaries leaves the run and other
snapshots unaffected.

`done` becomes true when the result is available, after finalization. While
the run is finishing, all registered tasks may be terminal, `handle.cancel()`
returns false and `done` stays false. After `RunResult.close()`, the handle
still returns its final status dictionary and service status lookup by run ID
raises `KeyError`. Result closure releases output values, and reading one then
raises `value.result_closed`.

`RunHandle.workload_snapshot()` reads a fixed-size, immutable snapshot of the
run's logical command workload. It groups registered commands into `pending`,
`active` and `settled`, with a count for each terminal outcome. Each logical
command has its own count even when it shares physical work with another
command. Structural nodes account for map members, selected dispatch branches
and repeat passes separately.

A reusable command may join a live worker or take an eligible completed
result. Both routes produce a separate logical result with its own acceptance
checks. A live join contributes active demand to the worker. A completion hit
does not add demand to a finished worker.

`workload.known_commands` includes registered commands and known positions
that are waiting for registration or closed without registration. Closed
unregistered positions have no command outcome. `workload.total_status` is
`open` while more of the volume can be determined, `incomplete` when expansion
ends with an unresolved portion, and `exact` when the entire volume is known.
Only `exact` supplies `workload.total_commands`. A run can reach an exact total
before it settles, and a cancelled run can retain its exact total.

```python
handle = box.submit(plan)
live = handle.workload_snapshot()

with handle.result() as result:
    finished = box.session.workload_snapshot(result.run_id)
    assert finished.finalization_status == "finished"

assert handle.workload_snapshot() == finished
```

Use `as_dict()` for a detached serialization view. A snapshot can report
`finalization_status="in_progress"` after all commands settle. After result
closure the handle still reads the final workload, and lookup by run ID raises
`KeyError`. The workload snapshot belongs to the process executing the run.

Detached diagnostics, accepted-use references and observed effect receipts
remain readable on a closed result. Confirmed effects have a separate
lifetime in their effect owner. Restarts can recover durable receipts and
reconcile unresolved effects when durable effect state is configured.

## 4. Infrastructure providers

`StrategyBox(providers={...})` takes a snapshot of the supplied role mapping.
Explicit roles take precedence and supplied adapters are borrowed from the
caller. An explicit `None` makes its role unavailable. For unspecified technical
roles, the activation uses the configured factory when available or opens a
built-in adapter for the requested role. `provider_discovery=False` restricts
selection to the explicit roles and built-in defaults. `LocalProfile` and
direct `ExecutionService` accept the same flag.

```python
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox

files = LocalFileStore("retained")
with StrategyBox(providers={"filestore": files}, provider_discovery=False) as box:
    commands = box.discover(kind="command", limit=20)
```

An installed factory may expose `create_providers` under the entry point
`[project.entry-points."stratbox.runtime"]` with `default = "fixture_runtime:create_providers"`.
It returns a fresh `Providers` bundle for each activation. This offline fixture
owns a temporary directory and releases it on partial opening failure or when
the activation closes.

```python
from contextlib import ExitStack
from datetime import datetime, timezone
from tempfile import TemporaryDirectory

from stratbox.core.network import HttpResponse
from stratbox.core.runtime import Providers
from stratbox.core.runtime.secrets import EnvSecretProvider
from stratbox.core.storage.filestore import LocalFileStore


class FixtureTransport:
    def exchange(self, request, *, cancelled=None):
        return HttpResponse(200, b"value\n12\n", {"content-type": "text/csv"},
                            datetime.now(timezone.utc), "https://fixture.example/table.csv")


def create_providers():
    with ExitStack() as opening:
        directory = opening.enter_context(TemporaryDirectory())
        files = LocalFileStore(directory)
        http = FixtureTransport()
        secrets = EnvSecretProvider(prefix="STRATBOX_FIXTURE_")
        return Providers(files, http, secrets, close=opening.pop_all().close)
```

Direct Excel calls use the built-in style registry or an explicit one supplied
as `style_registry=` to the workbook writer. Standard financial form rendering
selects the optional `excel_styles` role from the command's runtime.

The resulting `ExecutionBinding` records the runtime activation ID and actual
provider references. A deferred role enters the binding when execution selects
it. The `run.admitted` journal fact records the activation alongside the binding.

Inside an invocation, the context returns a scoped provider view. Its file
operations are limited to the command's declared `access_requirements` and the
selected adapter's offer. For example, a reader can receive a binary stream
through `open_read` and an inventory command can receive directory entries.
An operation that may be absent can be queried through `supports_read`.
Mutations require the matching live effect intent and resource. A staged
writer's byte identity and conditional commit policy are checked before
publication. Captured methods and streams carry the same revocable occurrence
authority for trusted command code.

The library owns the common meaning and controls. A platform host owns actual
schedules, protocol-server transport and its durable application lifecycle.

## 5. Inspecting contracts

`box.describe(action_id)` returns bounded explicit metadata for ports, parameter
contracts, effects, providers, command file access, owned/transitive/system
errors and finite recipe bounds. `box.describe_error(code)` and
`box.discover_errors(...)` expose error definitions from the same snapshot.
`box.describe_plan(plan, offset=0, limit=100)` pages prepared work and reports
the bound access declarations for command tasks.
`box.preflight(plan)` reports which declared operations are confirmed by already
selected adapters and which remain deferred. A missing required operation on a
selected static command blocks preflight. This assessment keeps provider and
execution-session startup lazy. Sensitive parameter values are redacted by their
declared contract.
See [the fundamental contracts guide](actions-and-fundamental-contracts.md).
