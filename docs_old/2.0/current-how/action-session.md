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
4. Progress and work accounting — logical command counts, grouped timing and notebook display.
5. Providers — explicit infrastructure and caller ownership.
6. Contracts — bounded descriptions for actions and prepared plans.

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

## 4. Execution progress

`RunHandle.progress()` returns an immutable `ProgressSnapshot` for one run and
one revision. The unit is `logical_commands`. Each registered command counts
once, including commands that join shared physical work or reuse a completed
result. Structural nodes contribute through the commands they declare or
register. `snapshot.total` covers the whole run, and `snapshot.rows` contains
the requested slice. `snapshot.as_dict()` produces a detached JSON-ready view.

| `group_by` | Rows |
| --- | --- |
| `None` | Summary only, with no group rows. |
| `"stage"` (default) | Author-defined Action Stage, with `None` for commands without a stage. |
| `"family"` | Command namespace, such as `table` for `command.table.interpret` or `source.state` for `command.source.state.read`. A command such as `command.foo` has family `None`. |
| `"command"` | Full command ID. |
| `"scope"` | Concrete execution scopes from prepared scopes and registered tasks. |

A scope row counts commands in that scope and its descendants. Membership
includes parent scope IDs at `/` boundaries and the scope chain inherited
from the structure that created a dynamic task. A map's declared commands
count in the map's scope while they await registration. Registration exposes
the new commands' concrete scopes. Scope rows overlap, so use `snapshot.total`
for the run count. A scope can establish its total while an unrelated scope
is still expanding. Stage, family and command rows use the run's total status.

```python
summary = handle.progress(group_by=None)
first = handle.progress(group_by="command", limit=50)
if first.next_offset is not None:
    second = handle.progress(group_by="command", offset=first.next_offset, limit=50)
    if first.revision == second.revision:
        rows = first.rows + second.rows

command = handle.progress(group_by="command", key="command.table.interpret")
same_view = box.session.progress(
    handle.run_id, group_by="command", key="command.table.interpret",
)
```

Pages follow the order each key first appears. Use a nonnegative `offset`, a
`limit` from 1 to 200, and `next_offset` to continue. `group_count` reports the
number of keys in the group. Pages can come from different revisions while the
run changes, so refresh the selection before combining pages from different
revisions. To read a single row, supply its exact string `key` with `offset=0`.
An unknown key raises `KeyError`. A synthetic scope prefix with known counts
can be selected by key. The empty string is a valid scope key. `None` selects
the unfiltered page, which includes any unclassified rows.

Each `ProgressCounts` contains the underlying `workload`, plus
`remaining_known_commands` and the optional `settled_fraction` and
`succeeded_fraction`. Remaining known work includes pending commands, active
commands and known positions awaiting registration. Commands are settled after
their terminal outcome, including failure, cancellation or an unknown outcome.
Acceptance can keep a logical command active after its method returns.

| Workload status | Example | Fractions |
| --- | --- | --- |
| `exact` | 420 of 600 commands settled, 416 succeeded. | `420 / 600` settled and `416 / 600` succeeded. An exact total of zero yields `None` for both. |
| `open` | 40 known commands settled and a repeat can still add more. | `None` while the total can grow through expansion. |
| `incomplete` | Execution closed before selecting a dispatch branch, leaving that branch's volume unresolved. | `None` even when the run has finished. |

For example, cancellation can settle the 40 registered commands of an exact
240-command map and close the remaining 200 positions before registration.
That run has a settled fraction of `40 / 240`, zero remaining known commands
and a run outcome of `cancelled`. A running operation can report a settled
fraction of 100% in phase `finishing` while finalization determines its
outcome. Read `finalization_status` and `run_outcome` for that result.
`cancel_requested` records the request, and the final outcome records how the
run ended.

The final progress is available after `handle.result()` returns. After result
closure the handle continues to read the final progress, and service lookup
by run ID raises `KeyError`. Use `workload_snapshot()` for expansion counters
and `snapshot()` for individual task states.

`RunHandle.activity(limit=50)` describes active physical command stages. A
joined command shows the same `activity_id` and the shared consumer count in
each participating run. Each row has its own phase, attempt, unit and optional
total. The estimate applies to that stage after repeated positive progress
measurements. It expires during a pause and has no value for unknown totals.
The handle returns an empty activity page after settlement.

`stratbox.sdk.machine.progress_view(handle)` returns `stratbox.progress/2`.
Logical command counts, hierarchy, obligations, physical calls, activity,
timing, delivery and outcome are independent sections. `parent_id` selects
the direct children of one scope. Read `next_offset` to page within a
revision. Separately captured sections carry their own revisions, and
`same_state_revision` identifies when the state sections align. A physical
stage can finish while its logical result awaits acceptance or finalization.

### 4.1. Live display in Colab or Jupyter

Run this cell with a local FNS SME JSON publication and its matching issue date.

```python
from pathlib import Path

from stratbox.actions.preparation import InvocationRequest
from stratbox.sdk import StrategyBox, format_result
from stratbox.sdk.notebook import display_progress
from stratbox.shared.data.materials.carriers import Material

issue = "2026-11-10"
source = "fns.sme"
material = Material(
    Path("fns_sme_2026-11-10.json").read_bytes(),
    "application/json",
    source,
    metadata={"issue_id": issue},
)
request = InvocationRequest(
    "scenario.series.refresh", {"material": material, "issue": issue}, target=source,
)

with StrategyBox() as box:
    plan = box.prepare("cascade.sources.refresh", inputs={"members": (request,)})
    handle = box.submit(plan)
    final = display_progress(handle, poll_interval=0.5, detail="standard")
    with handle.result() as result:
        print(format_result(result))
        assert final.run_outcome == result.outcome
```

The adapter updates one notebook output and prints changes in a plain Python
session. Select `compact` for the overall phase and volume, `standard` for
the immediate scopes and their progress, or `detailed` to page through a
branch with `parent_id`, `offset` and `limit`. The detail view also accepts
the same grouping arguments as `progress()`. The optional `timeout` returns the
latest logical snapshot within the display's wait limit. Use the same handle
to wait for a result or request cancellation through `handle.cancel()`.

The same regular refresh route is available from the command line.

```sh
python examples/action_session.py fns_sme_2026-11-10.json --issue 2026-11-10 --progress
```

Use `--progress-json` for the final machine-readable view.

When a notebook owns several independent submissions, declare a group
explicitly and attach each run to its own intended slot.

```python
from stratbox.sdk.notebook import display_group_progress
from stratbox.sdk.progress_group import ProgressGroup

group = ProgressGroup()
group.declare("june", "June publication")
group.declare("july", "July publication")
group.attach("june", june_handle)
group.attach("july", july_handle)
group.seal()
display_group_progress(group, timeout=30)
```

Declared slots represent expected work before a handle is attached. Each
handle continues to own cancellation and result retrieval. Declare an
ordered relationship with `depends_on` and submit later stages once the
application has accepted the inputs they need.

### 4.2. Physical work accounting

`RunHandle.work_accounting()` captures logical command and physical invocation
counts, plus elapsed time and the measured execution phases. Use the same
grouping and page arguments as `progress()`. `group_by=None` reads the run
total. An exact string `key` selects one row. SDK-prepared plans use `"root"`
for the top-level scope. Pages follow first appearance and provide a
`next_offset` when more rows are available. Compare both `revision` and
`state_revision` before joining pages. Over the lifetime of a live revision,
`elapsed_ns` can increase while the measured totals stay fixed.

The following cell uses the `request` prepared in the notebook example above.
Submitting an action compiles it as part of this run and records one
`preparation.sdk_compile` sample.

```python
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    handle = box.submit("cascade.sources.refresh", inputs={"members": (request,)})
    live = handle.work_accounting(group_by="stage", limit=20)
    with handle.result() as result:
        final = result.work_accounting
        scope = box.session.work_accounting(handle.run_id, group_by="scope", key="root")
        session_total = box.session.physical_work_accounting()
    assert handle.work_accounting(group_by=None) == final
    print(final.total.counts.invocations_started, final.total.phases.invocation.sum_ns)
    payload = final.as_dict()
```

`box.invoke(action, ...)` also includes its implicit compilation in the
final summary. With an explicit `plan = box.prepare(action, ...)`, every
`box.run(plan)` or `box.submit(plan)` starts accounting at the service,
including the plan's admission and execution, with zero SDK compile samples.

The `RunResult` summary contains no group rows and remains available after
`result.close()`. A retained handle can still read final pages. The service
removes the run ID on result closure, after which a lookup by ID raises
`KeyError`. Session-wide physical totals survive release of individual runs.
Use `as_dict()` on either snapshot to obtain detached JSON-ready data with
integer nanosecond measurements. See [phase boundaries and attribution](core-execution-and-admission.md#physical-work-and-phase-timing).

## 5. Infrastructure providers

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
publication. Captured methods, readers, archive members and temporary writers
expire when their command returns, raises or is cancelled. Open resources are
closed at that boundary. A sealed staged output is retained by its value owner
and a later command receives a separate reader for the admitted reference.

Lifecycle assessment receives a bounded evidence operation for the declared
processing goal, state and evaluation parameters. Product reads select their
exact accepted occurrence, edition, slot or delivery intent through named
inputs. Canonical records can authorize the immediate evidence edges needed
by the declared operation. Retention-basis reads require a declared evidence
operation and an exact confirmed receipt or a retention effect owned by the
invocation.

The library owns the common meaning and controls. A platform host owns actual
schedules, protocol-server transport and its durable application lifecycle.

## 6. Inspecting contracts

`box.describe(action_id)` returns bounded explicit metadata for ports, parameter
contracts, effects, providers, command access, owned/transitive/system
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

### Subject fulfillment

An Action may declare `FulfillmentRule` entries on a logical scope. The rule
compares an independently supplied `ExpectationSet` with membership from a
named accepted witness output. The compiler retains witness ports even when
the caller selects a narrower public output list. A strict rule gates its
declared ports and their coherent group. Reporting rules preserve the Action
execution outcome while exposing the observed completeness separately.

Use `handle.fulfillment()` during a run and `result.fulfillment()` after it
settles. `box.evidence.fulfillment(run_id, scope_id=...)` reads confirmed
records with a bounded cursor. An evaluation records the expectation identity,
phase, exact witness uses and coverage counts. Unknown observation distinguishes
unobserved positions from confirmed omissions. Scope completion and file
delivery remain independently queryable through their existing contracts.
