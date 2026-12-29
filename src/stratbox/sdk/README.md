# Public invocation facade

Use [DataSpace](../../../docs_old/2.0/current-how/data-space.md) for managed data roots.
Its planner evaluates a fresh inventory for each request. The runtime shares
publisher observations within a run and stores a receipt for each completed
child. Use `sources_batch` to mix source requests and analytical jobs.

`StrategyBox` is the entry point for catalog actions. Use `discover()` and `describe()` for
standard callables, and `sources` for continuing source declarations.
`prepare()` selects and binds a graph without executing it; `run()` executes
that plan, while `invoke()` combines those steps.

`submit()` returns a handle for waiting, cancellation and status inspection.
Read `handle.progress()` for logical command progress, use `format_progress()`
for a text snapshot, or call `stratbox.sdk.notebook.display_progress()` for a
[live notebook view](../../../docs_old/2.0/current-how/action-session.md#41-live-display-in-colab-or-jupyter).
Use `handle.work_accounting()` for physical work counts and grouped phase
timing and `result.work_accounting` for the final summary. See
[physical work accounting](../../../docs_old/2.0/current-how/action-session.md#42-physical-work-accounting).
Use a context manager for the box and close results when their library-owned
outputs are no longer needed. Supply provider implementations, execution
settings and, for explicit composition, a canonical store with `store=`. The
box opens its execution service on demand and borrows supplied providers and
stores. Set `provider_discovery=False` for explicit providers and built-in
defaults only. Use
`box.session.journal` for compact history, `box.evidence` for exact canonical reads
and `box.state` for the derived Source State projection. `LocalProfile` owns the
persistent store and its lifetime.

Use `overlay()` to assemble actions, errors and domain additions into one immutable
selection; pass its `snapshot` handle to preparation or discovery. Live intents,
plans and results retain that selection, and explicit capacities bound the registry.
`preflight()` reports bounded checked/deferred conditions from the prepared
plan and configured roles without opening the execution service or providers.
`sources.describe()` projects the authored scientific scope, calendar,
revision limits and retained entrances. `sources.readiness()` pages independent
binding-verification scopes; runtime provider checks remain in `preflight()`.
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

```python
definition = box.products.definition("rosstat.kep2.monthly")
requirements = box.products.requirements(scope, snapshot=selected_snapshot)
with box.invoke("operation.product.build", inputs={
    "requirements": requirements, "members": accepted_member_bindings,
}) as result:
    edition_ref = result.accepted_use("edition")

metadata = box.products.edition(edition_ref)
manifest_page = box.products.manifest(edition_ref, limit=20, max_bytes=65536)
plan = box.products.plan_delivery(explicit_delivery_intent)
with box.run(plan) as result:
    delivery = result.output("delivery")
```

The snippet assumes an independently selected `ProductScope`, exact accepted
member bindings, and an eligible explicit delivery intent. Check result outcomes
before reading required outputs. See the [complete offline example](../../../examples/product_lifecycle.py)
for the actual content acceptance, retention, conditional publication, per-path
provider scopes and byte verification. The [product lifecycle guide](../../../docs_old/2.0/current-how/product-lifecycle.md)
documents all read methods and the unknown-effect reconciliation route.

The facade delegates graph construction to [actions](../actions/)
and lifecycle management to [core execution](../core/execution/).
[Machine projection](machine.py) provides bounded descriptions for external clients.

See [calls, plans and result lifetime](../../../docs_old/2.0/current-how/action-session.md).

See [actions and fundamental contracts](../../../docs_old/2.0/current-how/actions-and-fundamental-contracts.md)
for snapshot ownership, exact catalog admission and description budgets.
