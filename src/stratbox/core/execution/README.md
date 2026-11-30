# Execution lifecycle

`ExecutionService` composes one coordinator and one bounded worker pool for
prepared plans. The coordinator serializes state transitions; admission, graph
expansion, physical sharing, invocation and logical acceptance have separate
owners. See [coordinator](coordinator/), [admission](admission/),
[graph](graph/), [values](values/), [runner](runner/) and
[acceptance](acceptance/).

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

Acceptance stages immutable values and evidence on workers, reserves a
`committing` transition, and publishes an entire named output group in one
ledger transaction. `RunResult.accepted_uses` preserves exact references after
runtime value ownership ends. Scope manifests retain structural member bindings
without repeating scientific proof bodies. Cancellation after reservation
preserves the committed group and stops subsequent work.

Command methods receive a `CommandContext` with scoped ports for declared
providers, checkpoints, budget spending and authorized effects. Methods execute
an already bound action. Provider mutation needs an active effect grant.
Historical evidence checks require an explicit `AcceptedUseRef`; Source State
is a search projection and supplies no boolean authority shortcuts.
Successful historical checks add direct canonical dependencies to the resulting
accepted group. A physical generation that consults historical authority keeps
its existing consumers, closes later joins, and skips completed-work caching.

The [journal](../observability/journal/) records lifecycle facts.
[Actions preparation](../../actions/preparation/) owns the graph and
its contracts. See [admission and resources](../../../../docs/current-how/core-execution-and-admission.md)
and [result lifetime](../../../../docs/current-how/action-session.md).
