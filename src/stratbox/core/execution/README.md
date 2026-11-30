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

Command methods receive a `CommandContext` with scoped ports for declared
providers, checkpoints, budget spending and authorized effects. Methods execute
an already bound action. Provider mutation needs an active effect grant.

The [journal](../observability/journal/) records lifecycle facts.
[Actions preparation](../../actions/preparation/) owns the graph and
its contracts. See [admission and resources](../../../../docs/current-how/core-execution-and-admission.md)
and [result lifetime](../../../../docs/current-how/action-session.md).
