# Admission and resource scheduling

`StrategyBox.prepare()` resolves an action and optional domain target into a
prepared plan. The selected entrance determines its actual closure: supplied
physical evidence prunes decoding and acquisition. One execution service admits
that plan, schedules its commands and preserves the logical acceptance scopes.

## Functional owners in one execution system

`ExecutionService` constructs the owners and starts one coordinator with one
bounded worker pool. All command invocation, input preparation and candidate
acceptance use that pool. The public service delegates runtime operations to
the following owners.

| Owner | Authority |
| --- | --- |
| Runtime activation | Configured role selection, adapter creation, stable references, operation offers and owned resource cleanup. |
| Admission | Plan and effect constraints, verification of selected role references and required file operations, and binding history. |
| Input reliance admission | Exact input occurrences and the canonical qualifications required for a logical command to use them. |
| Coordinator | Decision order, shared condition, admission barrier, settlement and drain. |
| Execution State | Validated run and task transitions, current task operations, registered tasks and scopes, cancellation and coherent status snapshots. |
| Scheduling | The shared worker pool, worker/resource claims, capacity and fair waiting tickets. |
| Physical Work | Generation reservation and handoff, consumer demand, completion observation and cache retention. |
| Graph | Dependency and readiness decisions, bounded map/repeat/dispatch slices, collection, structural outcomes and output reachability. |
| Values | Sealed descriptors, live value roots and private working reservations. |
| Method binding | Resolving a `MethodRef` to a concrete callable and obtaining its code fingerprint when reuse is considered. |
| Runner | Preparing scoped inputs and context, invoking the backend and sealing the physical completion. |
| Execution backend | Synchronously calling the selected Python method and passing its raw return or exception to Runner. |
| Acceptance | Candidate validation, atomic output groups, confirmed logical use records and scope obligations. |
| Effects | Exact external intent, active claims, receipts and reconciliation. |
| Observability | Diagnostic occurrences, required fact publication and optional observation. |

Technical handlers bind a selected method to Materials, Processing,
Publication, Storage, Formats or Notifications. A `CommandContext` exposes
declared provider views and effect/evidence ports. It holds no service, run or
task object. A mutable provider operation requires the exact active effect
lease; retained writer handles become unusable when that claim ends.

At provider selection, the activation takes an immutable inventory of the
adapter's supported file, HTTP and dataset read operations. It examines
technical methods without invoking them. Admission checks every statically selected
command's required operations before admitting the root plan. A dynamic
instance applies the same checks to its selected closure. The first request of
a deferred role checks that command's requirements before publishing the
refined binding. Commands sharing an adapter receive their own views, limited
to their declarations and available methods. File writes use effect grants
for the exact intent, resource and operation.

`command.material.fetch` selects `http.fetch_buffered` or `http.fetch_streamed`
using the effective `placement`. `command.material.receive` requires streaming.
When placement comes from another task, the coordinator checks the selected
operation after resolving the parameter and before routing any physical work.
The HTTP view binds the admitted request, including its endpoint and limits,
and expires with the invocation. Conditional validators come from the retained
representation supplied to the command and checked by acquisition.

Additional evidence reads identify their input ports in `EvidenceRequirement`.
An accepted occurrence from an unrelated port cannot establish a qualification.
Historical authority reads require a reference admitted through those ports.
Notification preparation proves the supplied journal page or facts before it
can read member evidence from those facts.

A root admission records `runtime_activation_id` and the selected provider
references in its `ExecutionBinding`. Dynamic instances and refinements get
their own binding identities and preserve the activation and parent chain.
Only actual role selection publishes a provider reference. The mandatory
`run.admitted` fact records the root activation and binding IDs.

`RunHandle` holds waiting, cancellation and snapshot capabilities for one run.
`RunResult` holds detached metadata and a single release capability. Closing a
result releases its values while its diagnostic and actual effect snapshots
remain inspectable.

`TaskState` records the lifecycle of one logical task, including the identity
of its current operation. `TaskRuntime` holds working inputs, expansion data
and resource references. A physical generation owns its worker future and
claims. `LocalPythonBackend` invokes the method on that worker. The future also
covers Runner's preparation and sealing. `WorkOwner` releases the claims after
observing the settled future. Each logical consumer holds the physical
completion through its own acceptance and settlement. Logical input
preparation and acceptance jobs have their own worker claims.

Scheduling rotates admitted runs when choosing new physical producers. An
already queued oldest conflicting resource claim retains its reservation,
while unrelated free capacity remains usable. Tests establish round ordering
after both runs are admitted and separately establish prior-ticket ordering;
caller wake-up speed does not stand in for execution order.

## Admission precedes retention and publication

`active_runs` controls concurrent activation. It is distinct from the admission
limits on waiting work and completed results which still have an open owner.

| Setting | Retained responsibility |
| --- | --- |
| `max_open_runs` | Accepted runs, including completed results awaiting `close()`. |
| `max_pending_runs` | Runs waiting for activation. |
| `max_plan_nodes`, `max_plan_bytes` | One plan, including nested templates and literal inputs. |
| `max_admitted_nodes`, `max_admitted_plan_bytes` | Aggregate plans retained by the service. |
| `max_retained_bytes` | Managed live/cached values and reserved private working inputs. |
| `max_accepted_values` | Number of retained acceptance records. |
| `capacities`, `max_workers`, `run_limits` | Physical resource claims and cumulative run budgets. |

An exhausted admission limit rejects the call with an `admission.*` code before
`run.admitted` is appended or the plan is retained. Dynamic maps, repeats and
dispatches reserve their expanded work through the same bounded ownership model.
Resource and graph validation also cover work supplied directly as a prepared
plan. Closing consumed results releases their admission ownership.

The pure graph gate visits every nested map, dispatch alternative and repeat
template before admission. Actual value references, command parameters, guards
and whole-member obligations contribute dependency edges. Local namespaces stay
separate; a nested template's captured parent references are rebound during its
bounded expansion. The complete expanded slice is checked before publication.
An invalid request rejects that submission and leaves the service usable.

An optional `admission_guard(context)` receives an immutable `AdmissionContext`
and returns `AdmissionDecision`. It runs after validation, outside the
coordinator lock, at root-plan, dynamic-instance and concrete-effect boundaries.
A rejection retains typed reason refs. The persistent local profile uses the
same boundary for storage thresholds; already admitted work can still settle.
The service verifies the final plan seal, build and selected catalog before
creating actual binding records.

Plan-byte accounting estimates retained Python controls and supported payload
storage; it is distinct from serialized input/output budgets and a process-wide
operating-system memory limit. Unsupported hidden mutable payloads are rejected
rather than treated as small immutable handles.

### Canonical input reliance at command admission

After restoring and sealing a command's inputs, the coordinator uses one
immutable `AcceptedSnapshot` to bind each applicable requirement to the actual
accepted occurrence at its port. The package includes positive qualifications
declared by the ports and positive qualifications selected for the actual
operands of scientific commands. It checks each distinct combination of exact
occurrence, requirement and permitted assumptions once. The snapshot still
preserves each port's origin for provenance.

When there is a candidate route, a single canonical read checks the package
at one cut and evaluation time. This read releases the coordinator condition so
callers can still cancel and inspect progress. The coordinator confirms the
task can proceed before acquiring a cached completion, joining an active
generation or reserving a new start. Each logical consumer owns its package
and its `basis_cut`, including when the package is empty. A refusal at this
boundary records a diagnostic at `admission.input_reliance` before any of the
three route actions. [Input reliance admission](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/src/stratbox/core/execution/admission/reliance.py)

Runner rechecks the producer's positive reliance immediately before invoking
the backend. Acceptance checks the logical consumer's package together with
any additional obligations of the selected output claims. The canonical owner
checks a new publication under its publication lock, including the obligations
carried by a successful session-only member. These checks use fresh cuts and
preserve the consumer's original `basis_cut`. Exact replay of a confirmed
publication returns the original confirmation. [Acceptance](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/src/stratbox/core/execution/acceptance/engine.py)

### Graph control and instance admission

The graph resolves a control source at its exact prepared binding. A pending
producer can delay evaluation. A terminal producer without a usable output, an
invalid path or shape, and a valid false comparison have distinct outcomes.
An inherited condition has one evaluation per authored site and instantiated
namespace, shared by the tasks and scopes that depend on it.

An explicit qualification uses the canonical reliance reader with the exact
accepted occurrences and one cut for the decision's requirements. A shape-only
decision uses the prepared binding and the actual logical output. The admitted
source fixes the membership of a map across all registration windows. A child
using a historical control binding reuses the already owned body and keeps
its exact canonical root and field path. Each expanded instance and each
command still passes its own admission boundary.

Before graph state changes, the journal must confirm a `graph.control_decided`
fact. It records source coordinates and identities, the selection and any
canonical cut. The graph rechecks demand when the append returns, so a recorded
choice can remain in history even if cancellation prevents registration.
`instance.admitted` connects a registered child slice to the decision. For a
map the decision announces the full membership while the existing workload
counters track the registered window and settled members.

The fact is available under the journal's retention policy, including after
reopening a persistent profile. A new run evaluates its own decisions. The
journal preserves the evidence for prior decisions without resuming their runs.

## Output use and member completion

A readable value has a producing outcome, a logical disposition and a purpose.
Successful data outputs can be accepted; unsuccessful outputs are reported only
when their port explicitly permits the producing outcome. Diagnostic collection
reports can be accepted for their diagnostic purpose. Payload identity alone
cannot promote a reported value into an analytical result.

Forwarding through an operation, map, dispatch or iteration preserves the output
origin. A collection evaluates both the selected output and the member's own
required checks, effects and completion obligations. Making a member optional in
its parent changes whether that parent must include it; its internal obligations
remain intact. Independently accepted early outputs retain their own usability
when a separate later completion obligation fails.

| Policy | Completion promise |
| --- | --- |
| `all_selected` | Every required selected member satisfies its declared completion. |
| `eligible_subset` | Eligible members can satisfy the requested subset and minimum; excluded members retain their actual outcomes. |
| `diagnostic` | `CollectCall` can aggregate permitted reports for inspection; their failed or unknown producer outcomes remain in member reports. |

Journal output facts expose `output_disposition`, `producer_outcome`,
`output_role` and `origin_uses`. Data projections admit accepted data uses.
Diagnostic reports and unknown effects retain their separate meaning.

The bound `LogicalOutputPolicy` declares source-neutral acquisition or material
rebinding, its named ports and the finite evidence authority of the producing
step. Catalog correspondence and plan seals cover this policy and the selected
method qualification. Physical sharing preserves every additional input and
the settings of specialized methods. Rebinding applies only to the admitted
material/evidence types; it never rewrites arbitrary output objects.
Physical keys also retain the carrier's access authority: immutable references
bind their provider, scope, location, guarantee, effect and accepted-use IDs;
staged references bind their scope, session and stage IDs. Buffered bytes cannot
make an unconfirmed retained reference or a foreign stage readable through a
cached decode. An unavailable sealed physical identity declines sharing.

Semantic work identity includes the selected input qualification: exact source
and certificate identities, trust restrictions, producer/processing basis,
component selections and ambiguous evidence. One immutable input snapshot serves
input reliance admission, the reuse decision, physical invocation and logical
acceptance, and its lifetime ends with the task. Equal qualifications can share
work while retaining separate accepted occurrences and reliance decisions.
For shareable semantic invocations, `accepted_input()` exposes only the bounded
qualification fields represented by that key. Occurrence IDs, raw journal facts
and containing-component indexes remain internal. Effectful/nonshared invocations
can retain the complete accepted-use record for operations such as retention.

An unqualified `material_binding` implementation receives neutral qualification
ports: `accepted_input()` returns no record and evidence verifiers return false.
The same applies to unqualified acquisition whose request is its sole input.
Logical acceptance then binds each consumer's actual evidence separately.
Qualified methods retain full input identity and their actual qualification
view, including source attribution. Acquisition with additional inputs, such as
a retained representation, also retains its semantic view.

Independent execution is the default. The selected method must declare its
work dependencies and carry an explicit reuse policy. The service builds a
versioned, service-local `WorkBasis` from the method locator and code fingerprint,
physical call shape including the file access declaration, resolved inputs and
parameters, available carrier authority, relevant qualification, the active
build and catalog, the activation ID and stable selection tokens for roles
declared by the command. Opening an unrelated role leaves this identity
unchanged. Required operation checking precedes sharing or completion reuse.
An optional role can stay deferred for a buffered call.
Settings and named dependencies come from sealed values. The code fingerprint
describes the same callable that Runner invokes for a new generation. When
a missing dependency, opaque implementation or unavailable exact identity
prevents key construction, execution keeps that callable and starts an
independent generation. Canonical method identity continues to use the declared
locator.
Reusable handlers keep invocation-specific run, task and occurrence IDs out
of result data, apart from the run boundary of an implicit HTTP observation.
The service drops its reuse indexes when it observes a change to the Python
integer-conversion or recursion limits captured at activation. A new service
can adopt the new limits. Published JSON decoding also requires a built-in
text codec covered by its reuse profile.

A read of mutable canonical authority makes the generation unavailable for
further joins and excludes its result from the completion index. The
`source_state` projection alone does not establish such a read. A provider
selection token partitions reuse within one activation. Methods whose
results depend on changing provider data need an exact snapshot of that data
or independent execution.

Each accepted occurrence has its own logical use ID. Equal payload content is
a secondary search key. Explicit references select the producing task/output
record, so an unqualified occurrence cannot inherit the authority of an equal
qualified value. Detached ambiguous values require their own evidence.
Bare scalar literals never acquire provenance from an equal earlier output.
Their content can remain a reusable control input after a previous result is
closed. An explicit `ValueRef` selects the intended accepted scalar use.
Detached typed values and container members can use unique content matches
for source and certificate evidence. A positive qualification requirement
needs an exact binding to the accepted occurrence.

Once the physical result is available, the task enters `awaiting_acceptance`
until a worker can validate and prepare its private candidate in `accepting`.
The coordinator rechecks cancellation before reserving
`committing` for the selected output group. The canonical owner records the
entire group atomically with an `acceptance.committed` or `output.reported`
fact. A definite refusal exposes no member of that group. A lost commit reply
is resolved by its stable `commit_id` and the exact group digest. If that
resolution is unavailable, the task outcome is `unknown`.

The coordinator validates the reservation after I/O and installs confirmed
uses and the task outcome under the execution condition. A verified empty
result can finish directly from `accepting` after the final cancellation check.
Cancellation after a commit reservation stops subsequent demand and lets the
reserved group settle. Previously committed groups and confirmed effects keep
their own evidence if another group fails.

New accepted-value facts eligible for source-state projection carry
`output_authority_epoch`, `producer_authority` and
`producer_action_id`. Source-state replay uses this recorded authority, including
explicit `none`. Historical facts without these fields retain their frozen
historical interpretation; the current action catalog cannot upgrade them.
An unsupported or malformed authority epoch stops projection before its cursor
advances.

## Sealed values and private working storage

Admission detaches supported mutable literals. The owned-value registry records
the private payload's exact identity, normalized processing identity, estimated
resident size and reachable staged resources. Workers receive private input,
resolved parameter, settings and target storage. Returned mutable payloads are sealed before logical
acceptance; each result reader receives its own copy.

Full scientific copying, identity construction, command output validation and
acceptance metadata preparation run outside the coordinator lock. Scheduling,
pins, cache attachment, result attachment and status inspection use descriptors
and incremental ownership accounting. A full scan remains appropriate at a new
untrusted boundary. Arbitrary caller-provided digest attributes establish no
trusted identity.

A typed field exposed as a later graph input acquires its descriptor on that
same bounded worker pool while its source value remains owned. Physical work
keys use actual resolved parameter values and cached settings/target identities.
An unresolved `ValueRef` identifies a dependency; its spelling cannot stand in
for the referenced value. When an exact identity is unavailable, execution
declines reuse instead of hashing an opaque payload on the coordinator.

Joining a live generation and taking a retained completion are separate
permissions. The standard formula and JSON decoder can reuse an eligible
completion. Buffered HTTP fetch can join a live matching observation with the
same access scope, transport request and placement. Fresh fetches and staged
or retained acquisitions execute independently. Each consumer verifies its
own authority, budgets, output obligations and evidence cut before acceptance.

The completed-work cache admits a successful eligible physical completion
when its producer has a successful prepared candidate and capacity remains.
Canonical authority reads, staged values and a generation abandoned before
completion exclude the completion from caching. A cache hit retains the
original value root through logical settlement. Eviction removes the index
entry immediately and releases its root once the last issued hit settles.

Private working inputs reserve managed capacity before dispatch and release it
when the invocation exits. Result, cache, input and producer roots release at
their own lifetime boundaries. `ExecutionService.statistics()` counts dispatched
unfinished invocations in `active_physical_work`, indexed completions and bytes
in `completed_work` and `cache_bytes`, and open logical result bytes in
`retained_bytes`. For a command invocation, `work_seconds_by_phase` measures
the entire worker task, including preparation, the backend call and sealing.
In `ExecutionService.value_statistics()`, `resident_bytes`
includes still-live roots of evicted entries, and `working_bytes` covers
private working reservations. Managed bounds cover library-owned memory and
supported containers. Arbitrary backend allocations can increase process
RSS, and unsupported native mutable containers and mutable dataframe axis
labels fail explicitly.

The reproducible extraction and concurrent-command probe is
`scripts/probe_owned_values.py`. Its measured scope and release qualification are
described in [core operating qualification](core-0-27-qualification.md).

## One service lifecycle

`service.state` is `running`, `draining`, `closed` or `failed`. Only `running`
accepts new work. `close(wait=False)` closes admission and starts draining;
the coordinator keeps the worker pool available until accepted work settles.
`close(wait=True)` waits for that drain. `wait_closed(timeout=...)` provides a
separate bounded wait and returns whether cleanup has finished. The service
settles admitted work, releases its staging ownership and finalizes runtime
resources. A running command can initiate close and continue to settlement.
The finalizer closes the internally opened canonical store. A caller-supplied
canonical store and its attached source projection retain their lifetime under
that store's owner. An open `RunResult` retains its pinned output independently.

Admission reserves its commit immediately before the required `run.admitted`
append. Closing drains that reservation; an earlier uncommitted input snapshot
can still be rejected without holding shutdown open. Once admitted, the run
holds its full initial task registry. It becomes `active` when assigned an
execution slot. Dynamic registration publishes the entire admitted slice and
its parent transition under the same condition. A reader can see the complete
new slice while `instance.admitted` is written. Its new commands may start
only after mandatory publication and a fresh check for cancellation or failure.
Cancellation of a run or an enclosing scope stops further expansion. A
registered branch stays observable while its active tasks settle, and the
structural parent uses their required outcomes to determine its own.

The run enters `finishing` once its registered tasks are terminal and its
outstanding work has settled. `handle.cancel()` returns `False` from that
boundary onward, including while the final facts are being published.
`finished` and the `RunResult` are published together after finalization.
`RunHandle.snapshot()` reads task stages, scope outcomes, binding identities,
resource usage and waiting tickets under the same condition. Its `done` flag
stays false until `finished`. A producer waiting for the `work.started` append
appears as `pending`. A command queued for validation appears as
`awaiting_acceptance`. A candidate being prepared appears as `accepting`, and
the task appears as `committing` while its reserved output group settles.
The internal task snapshot records whether a cancellation request covered the
task when its outcome was recorded. A group confirmed after cancellation can
therefore have a successful outcome and a recorded cancellation request.

A coordinator failure closes admission immediately. Active physical work settles
before its receipts and resource ownership are finalized. A service failure
cannot convert a completed external mutation into a clean cancellation.

`run(..., timeout=...)` sets an execution deadline and returns after the run's
physical work settles. `handle.result(timeout=...)` limits only the caller's wait;
it preserves the handle and does not establish cancellation or failure.
Cancellation of a Python method is cooperative through context checkpoints.
A method that continues executing holds its worker and claims through physical
completion, including any remaining work in Runner.

Each physical generation tracks active demand separately from consumers holding
its result. It closes to later joins when its final demand ends. A later request
may start a new generation while the previous worker is still settling. Claims
stay assigned until physical completion is observed, and the producer root
remains live through the last consumer's settlement. Provider timeouts use
the longest remaining active demand for that generation.
A cancellation during the `work.started` append can prevent a new worker
handoff. If that start fact was confirmed, its matching finish records the
cancellation with the same physical work identity.
The worker can enter the backend after the handoff is confirmed. If dispatch
succeeds and the logical handoff fails, the generation retains the submitted
future through drain and the worker exits before entering the backend.

`admission_pause(timeout=...)` temporarily rejects new submissions and drains
already admitted work to a stable local cut. It preserves open results and
durable unknown effect evidence. Exiting the context resumes admission; a pause
timeout releases the barrier without forcibly stopping workers. Recovery export
uses this service-owned barrier.

Execution State lives in the service process. Recovery uses the journal,
canonical evidence and effect state from the configured persistent profile.
A new invocation in a restarted service follows the ordinary admission path.

## Physical work and phase timing

An admitted run counts each registered command. A command starting a generation
records a producer handoff when the scheduler confirms transfer to the worker.
The invocation starts at entry into the Python backend and finishes on its
return or exception. A worker can fail during input preparation, so a handoff
alone does not establish that the method ran. A method that keeps running after
cancellation remains active until it leaves the backend.

A command can join a live generation or consume a cached completion. A join
earns credit for an avoided call once its consumer observes a generation that
entered the backend. A cache hit earns credit on reuse. Both routes continue
through the consumer's own acceptance and any required canonical commitment.
The producer alone receives the physical invocation count and invocation time.
Scope rows include descendant commands, so overlapping scope rows can include
the same work. Use the ungrouped total for the count across a run.

| Phase | Observed boundary |
| --- | --- |
| `preparation` | Implicit SDK compilation, preparation of the sealed plan or concrete graph expansion. |
| `admission` | Plan, expansion and command checks, reservations and required start publication up to handoff. |
| `waiting` | Run slots, dependencies, scope obligations, resource claims, worker handoff, shared completion and worker availability for input preparation or acceptance. |
| `input_preparation` | Owned input restoration, isolation and sealing, plus producer preparation before the backend call. |
| `invocation` | The physical call through the Python backend. |
| `acceptance` | Producer response normalization, consumer candidate and proof preparation, and checks at command or structural scope boundaries. |
| `commitment` | An attempted canonical output group transaction, including resolution of an ambiguous response from that same attempt. |
| `finalization` | The inclusive interval from the finishing transition to publication of the final result. |

Phase totals use monotonic nanoseconds. `samples`, `sum_ns` and `max_ns` cover
completed intervals. `active` counts intervals still open at the snapshot. A
phase without completed samples has `max_ns=None`. Two calls that run for 40 ms
and 60 ms within one 60 ms window contribute 100 ms of invocation time. The
run's `elapsed_ns` measures calendar duration from implicit compilation or
entry into the service, including concurrency and gaps between measured
phases. Finalization can overlap scope acceptance and commitment, so the
phase totals do not partition calendar time.

`ExecutionService.physical_work_accounting()` counts unique handoffs, backend
entries and exits, exceptions and physical invocation time for that service.
It includes work whose logical results have already closed. Facades attached
to the same service see the same total. A new service starts at zero. The
[SDK read methods](action-session.md#42-physical-work-accounting) expose the
live and final run views independently of the session total.

## Observation remains independent

Appending a journal fact is mandatory. An optional observer receives the
committed fact through one bounded dispatcher, outside the coordinator and
worker pool. Slow, failing or reentrant callbacks cannot hold execution's lock.
`observer_queue_capacity` and `observer_queue_bytes` bound queued facts;
`observer_diagnostic_capacity` bounds retained observer diagnostics.

`observer_status()` reports delivery, failure and overflow counters, queued
bytes, activity and replay coordinates. Optional delivery can drop facts under
pressure or during closing; the journal remains the replay source. The service
does not wait for a stuck optional callback or create replacement threads.
Notification delivery reads the journal independently rather than relying on
the observer queue.

The execution condition protects transition tables and reservations. Required
journal append runs outside that condition, with the transition reservation
retained until append settles; the caller still waits for actual mandatory
durability. State is rechecked when the condition is reacquired. Effect ledger
I/O uses its own protocol lock, while already observed receipts and bounded
scope/counter views use a separate short cache lock. A blocked ledger read
therefore leaves unrelated status, cancellation and result completion usable.
Storage and effects owners call back into execution only after releasing their
own locks. Scientific copying, decoding, external admission guards and optional
observers execute outside the general execution condition.

Use `submit()` for concurrent work and close each result after consumption.
See [SDK execution](action-session.md), [journal consumption](notifications.md)
and [effect recovery](effect-recovery-and-stage-events.md).
