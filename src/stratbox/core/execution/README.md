# Execution lifecycle

`ExecutionService` composes one coordinator and one bounded worker pool for
prepared plans. The [coordinator](coordinator/) orders decisions under a shared
condition. [Execution State](state/) validates and records run and task
transitions, graph registration and coherent status snapshots under that
condition. `TaskState` owns the current operation reference and outcome.
`TaskRuntime` holds working inputs, expansion data and resource references.
`RunState` also maintains logical workload counts available through
`RunHandle.workload_snapshot()` and `ExecutionService.workload_snapshot(run_id)`.
`RunHandle.progress()` and `ExecutionService.progress(run_id)` project a
coherent run total and one requested page of progress groups. See
[execution progress](../../../../docs_old/2.0/current-how/action-session.md#4-execution-progress)
for the read contract and notebook example.

| Owner | Responsibility |
| --- | --- |
| [Admission](admission/) | Binding and completion capacity for each logical command. |
| [Physical Work](work/) | Generation handoff, consumers, active demand, physical completion and completed-work caching. |
| [Scheduling](scheduling.py) | Bounded worker pool, resource claims and wait order. |
| [Graph](graph/) | Structural execution and release of unreachable logical outputs. |
| [Values](values/) | Sealed descriptors and roots for live values and working memory. |
| [Runner](runner/) | Prepares the bound call, invokes the service's local Python backend on the worker and seals the completion. |
| [Acceptance](acceptance/) | Candidate preparation and publication for each logical consumer. |

`ExecutionSettings` supplies capacity and budget limits. `RunHandle` supports
waiting, status and cancellation; `RunResult` exposes accepted outputs,
diagnostics and effect receipts. Closing a result releases its library-owned
values. Effect receipts and uncertain confirmations have a separate lifecycle;
configure [durable effect state](../effects/state/) for recovery across service restarts.

Admission reserves finite journal control capacity before publishing a run or
dynamic instance. Every logical command reserves its known output and direct
dependency minimum before executing, joining a producer or consuming a cached
result. The canonical owner upgrades that lease to the actual output envelope
before commitment. Terminal publication, abort and cancellation release unused
capacity. Concurrent runs therefore share real owner reservations, including
the separate commitments of shared physical work.

A dispatched generation records its worker future before the logical
handoff. The worker enters the method only after the coordinator confirms
that handoff. Its claims remain assigned until physical completion is observed.
Each live consumer contributes demand and holds the physical completion until
its own settlement. Losing the final demand closes the generation to joins
and excludes an abandoned result from the cache. A cache hit independently
holds its completion through logical acceptance, including after index eviction.
`ExecutionService.statistics()` reports dispatched unfinished work, indexed
completions and cache bytes, and bytes retained by open logical results.
`ExecutionService.physical_work_accounting()` measures unique physical method
calls across the service. `work_accounting(run_id)` reads per-run counts and
grouped phase timing. See [physical work and phase timing](../../../../docs_old/2.0/current-how/core-execution-and-admission.md#physical-work-and-phase-timing).

After physical completion, a command enters `awaiting_acceptance` until a
worker starts preparing its candidate in `accepting`. The coordinator reserves
the `committing` transition before the ledger publishes the entire
named output group in one transaction. It rechecks the reservation after I/O
and applies confirmed uses together with the task outcome. Cancellation after
reservation preserves that group's settlement and stops subsequent work.
`RunResult.accepted_uses` preserves exact references after runtime value
ownership ends. Scope manifests retain structural member bindings without
repeating scientific proof bodies. Cancellation stops new expansion and lets
registered branches settle so their required outcomes remain observable.

Command methods receive a `CommandContext` with scoped ports for declared
providers, checkpoints, budget spending and authorized effects. Methods execute
an already bound action. Provider mutation needs an active effect grant.
Historical evidence checks require an explicit `AcceptedUseRef`; Source State
is a search projection and supplies no boolean authority shortcuts.
Successful historical checks add direct canonical dependencies to the resulting
accepted group. A physical generation that consults historical authority keeps
its existing consumers, closes later joins, and skips completed-work caching.

The [journal](../observability/journal/) records lifecycle facts outside the
execution condition. Optional observers receive committed facts through a
bounded dispatcher, and notifications read the journal independently.
[Actions preparation](../../actions/preparation/) owns the prepared plan and
its contracts. See [admission and resources](../../../../docs_old/2.0/current-how/core-execution-and-admission.md)
and [result lifetime](../../../../docs_old/2.0/current-how/action-session.md).
