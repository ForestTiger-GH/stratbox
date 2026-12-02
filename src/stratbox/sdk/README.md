# Public invocation facade

`StrategyBox` is the caller entry point. Use `discover()` and `describe()` for
standard callables, and `sources` for continuing source declarations.
`prepare()` selects and binds a graph without executing it; `run()` executes
that plan, while `invoke()` combines those steps.

`submit()` returns a handle for waiting, cancellation and status inspection.
Use a context manager for the box and close results when their library-owned
outputs are no longer needed. Supply provider implementations, execution
settings and a journal when constructing the box.

Use `overlay()` to assemble actions, errors and domain additions into one immutable
selection; pass its `snapshot` handle to preparation or discovery. Live intents,
plans and results retain that selection, and explicit capacities bound the registry.
`preflight()` reports bounded checked/deferred conditions before execution.
`describe_plan()` supplies paged prepared contracts and nested template details.
Use `describe_diagnostic()` or `format_result()` to inspect retained typed causes.

`products` discovers authored product contracts and resolves independent scoped
requirements against the same selected snapshot. Its bounded reads expose
exact editions, current tokens, history, currentness, availability, impact and
delivery records. `products.plan_delivery()` prepares the normal finite Action
graph; execution remains an explicit `run()` call. Use `describe_product()` for
deliberate paged projections without scientific payloads or destination paths.
An immutable edition, its current publication token and its latest physical
availability are separate values.

The facade delegates graph construction to [actions](../actions/)
and lifecycle management to [core execution](../core/execution/).
[Machine projection](machine.py) provides bounded descriptions for external clients.

See [calls, plans and result lifetime](../../../docs/current-how/action-session.md).

See [actions and fundamental contracts](../../../docs/current-how/actions-and-fundamental-contracts.md)
for snapshot ownership, exact catalog admission and description budgets.
