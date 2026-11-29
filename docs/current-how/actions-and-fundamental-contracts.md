# Actions and fundamental contracts

Stratbox 0.28 exposes one action language and one execution path. The authored
catalog contains 68 commands, 32 operations, three scenarios and two cascades.
Publisher specializations come from the five explicit domain catalogs. Error
meaning comes from the shared and domain error definitions. A `CatalogSnapshot`
validates and identifies this complete selection before preparation.

## Ownership and public entry points

| Owner | Public responsibility |
| --- | --- |
| `stratbox.actions.model` | Four action definitions, semantic ports, typed parameters, graph nodes, domain specification models and caller constraints. |
| `stratbox.actions.commands`, `operations`, `scenarios`, `cascades` | One principal `DEFINITION` in each individual action module; explicit `_manifest.py` files assemble these definitions. |
| `stratbox.actions.catalog` | `ActionCatalog`, `DomainCatalog`, standard manifests and coherent snapshot assembly. |
| `stratbox.shared.errors` | Error definitions and refs, catalog, contracts, diagnostic occurrences and safe machine projection. |
| `stratbox.actions.preparation` | Received requests, normalized intents, source specialization, local recipes and universal graph lowering. |
| `stratbox.actions.plan` | Prepared scopes and tasks, validation, schema epoch and final content seal. |
| `stratbox.core.execution` | Actual provider/resource selection, admission, one service and one effect protocol. |
| `stratbox.sdk.StrategyBox` | Discovery, intent, preparation, preflight, invocation, submission and result lifetime. |

The callable package is `stratbox.actions`. Retired callable package paths and
raw default dictionaries have no compatibility aliases. Technical provider
capabilities retain their own meaning in `core.runtime.capabilities`.

## Authoring an action

A command declares its method, inputs, outputs, caller parameter contracts,
resource claims, effects, required/optional providers, acceptance, reuse and
owned expected errors. Its `MethodRef` is explicit trusted code. Listing the
catalog reads metadata without importing its implementation or scientific
backends.

```python
from stratbox.actions.model import CommandDefinition, MethodRef, ParameterContract, PortContract
from stratbox.shared.errors import ErrorRef

DEFINITION = CommandDefinition(
    "command.example.scale",
    inputs={"value": PortContract("number", int)},
    outputs={"value": PortContract("number", int)},
    parameters={"factor": ParameterContract(int, default=2, minimum=1, maximum=100)},
    method=MethodRef("my_package.methods:scale"),
    direct_errors=(ErrorRef("example.scale.out_of_scope"),),
    summary="Scale an admitted integer by a bounded factor.",
)
```

The example's error definition must be supplied in the selected `ErrorCatalog`.
A custom action belongs in an `ActionCatalog` alongside all dependencies. A
custom domain attaches `CommandSpec` entries and its own error definitions;
these entries supply exact methods/settings rather than manufacturing new
commands from publisher functions. The callable method protocol remains
`method(inputs, settings, context) -> named outputs`.

### Parameters, settings and restrictions

`ParameterContract` separates an absent value (`ABSENT`), a supplied `None`,
`False`, and numeric zero. It declares accepted Python types, a default,
requiredness, nullability, enum choices, numeric bounds, sensitivity, role and
an explanatory description. Booleans do not satisfy integer contracts; a
nonfinite scalar does not satisfy a finite numerical parameter. Unknown caller
parameters and misspelled explicit child-call parameters fail preparation.

Common schema fragments declare types and constraints without injecting defaults
that would override a domain's settings. Explicit action defaults are normalized
before intent identity is calculated. Composite parameter restrictions intersect:
types become narrower, lower bounds rise, upper bounds fall, choice sets
intersect and the strongest disclosure classification survives. Conflicting
contracts fail instead of choosing whichever declaration was visited last.

Scientific configuration parameters can carry typed domain-owned values. Their
method-specific structural validation remains part of the selected domain
contract; a broad configuration port does not establish that arbitrary payloads
are scientifically meaningful.

`SourceBindingPolicy` states which ports carry asserted/identified source
requirements, which ports use specialization requirements, and whether a target
binds the source parameter. Binding intersects existing permitted sources,
families, groups and qualifications, preserves exact issue/evidence identities,
and keeps the stronger attribution/evidence policy. It cannot widen a previously
restricted port. Physical carrier resolution handles RAM, staged and retained
representations through one bounded semantic resolver.

### Composition and local recipes

Operations compose commands/operations; scenarios compose operations/scenarios;
cascades compose scenarios. `Call`, `CollectCall`, `MapCall`, `DispatchCall` and
`RepeatUntil` retain their own explicit roles. Ordinary dependency and static
definition cycles fail catalog admission.

A local `recipe` can select a finite graph variant from supplied inputs,
normalized parameters and an immutable target record. It belongs beside its
action family. The compiler resolves the declared reference and checks its
result; it does not dispatch on standard action IDs. Recipes preserve action ID,
kind and contract metadata. Actual child calls and ports must stay inside the
declared envelope. Authored `possible_calls` exposes conditional child routes;
`recipe_bounds` records finite graph/map/dispatch limits and, for bounded nested
archive alternatives, the explicit recursion-depth ceiling.

Conditional ports are visible in the authored passport. The resolved recipe
selects its exact output subset. Requesting an output absent from that particular
variant fails preparation. A material handoff can omit acquisition, supplied
physical evidence can omit decoding, and an accepted dataset can begin at
validation or product work. Required checks and effects remain logical roots
when other work is pruned.

`DispatchCall.alternative_parameters` and `omitted_inputs` declare branch-specific
adaptation in the graph. All expression-bearing fields contribute dependencies.
A map or repeat uses finite bounds; caller values can tighten authored limits.
Unrolled cascade members are checked against their bound before graph creation.

## One coherent catalog selection

`catalog_snapshot(actions, domains, errors)` constructs an immutable coherent
selection. It validates action namespaces, referenced children, kind composition,
port/reference names, structural cycles, declared error refs and domain command
bindings. It computes a content identity over all three catalogs and caches each
root's conservative derived contract.

The derived contract separates direct calls from possible transitive calls,
owned errors from child errors and system errors, required from optional
providers, effects, maximum demand of an individual task and dynamic bounds.
A maximum per-task claim is not a claim about total parallel resource use.
Conditional branches contribute to discovery's conservative envelope; actual
prepared work determines admission.

A standard snapshot is reused. An inline custom action creates a new immutable
overlay and keeps the original snapshot unchanged. `StrategyBox` retains the
selected overlay and rejects foreign plans/intents rather than interpreting
them against its current base catalog.

## Request, intent, plan and binding

These objects answer different questions:

| Object | Meaning and identity basis |
| --- | --- |
| `InvocationRequest` | Received action ID, inputs, parameters, target, requested outputs, caller constraints and optional anchor. It owns a frozen input snapshot. |
| `ActionIntent` | Normalized goal, effective defaults, typed target, exact input identities, snapshot identity and discovery anchor. Its content identity is independent of a run occurrence. |
| `PreparedPlan` | Validated executable closure, nested templates, logical scopes, checks, effects, captures, obligations, method/settings basis, intent/snapshot/build identities and constraints. Its final seal includes the complete normalized structure. |
| `ExecutionBinding` | Actual selected provider references, resource profile, reference basis, journal identity, constraints and persistence qualification for a specific execution occurrence. Provider handles and credentials stay outside this value. |

```python
from stratbox.sdk import StrategyBox
from stratbox.actions.model.invocation import ExecutionConstraints
from stratbox.shared.data.materials.carriers import Material

with StrategyBox() as box:
    intent = box.intent(
        "command.material.inspect",
        inputs={"material": Material(b"a,b\n1,2\n", media_type="text/csv")},
        constraints=ExecutionConstraints(allowed_effects=frozenset()),
    )
    plan = box.prepare(intent)
    description = box.describe_plan(plan, offset=0, limit=20)
    with box.run(plan) as result:
        inspection = result.output("inspection")
        diagnostics = result.diagnostics
```

`prepare(str)`, `prepare(InvocationRequest)` and `prepare(ActionIntent)` use the
same normalization and lowering path. `invoke` and `submit` use that same path.
`run` accepts a final prepared plan belonging to a known selected snapshot.
Changing a plan's tasks, scopes, nested template, acceptance, constraints or
identity-bearing values invalidates its seal. Execution checks the seal, schema,
build and expected catalog; it never repairs an externally supplied fingerprint.

Relative publication selection records one UTC anchor in the intent. A supported
date-axis criterion receives the anchor as an upper date bound. Opaque issue
ordering remains explicitly deferred discovery. Anchoring does not claim that
remote contents were frozen, and a portable candidate is not automatically a
durable, restartable job. Current ordinary in-process intents remain ephemeral.

## Admission and actual effects

An admission guard receives `AdmissionContext` and returns an
`AdmissionDecision`. The context identifies a `plan`, `instance` or `effect`
phase, the actual binding, immutable plan facts and finite claims. Rejections
carry typed reason refs. Dynamic maps, repeats and dispatch instances reuse this
boundary, and an effect is checked against its concrete resource/operation and
caller constraints before a provider call. The admission facts include its
expected-state identity for a guard to inspect; the provider performs the actual
physical comparison.

Caller constraints can restrict effect kinds, destination subtrees,
replacement and deletion. A logical destination restriction does not replace
the provider's physical compare-and-swap and ownership checks. Late optional
provider selection refines the actual instance binding; discovery does not
pretend that an unused backend has already been selected.

`preflight` reports what local preparation/method/provider checks established and
which checks remain deferred. It creates no execution session and performs no
network requests or external effects. Actual input evidence, provider state,
effect acknowledgement and scientific acceptance still belong to execution.

## Diagnostics, exact values and storage cutover

`RunResult.diagnostics` contains typed occurrences. `diagnostic_codes` is a
convenient code projection. Distinct occurrences of the same code remain distinct,
and repeated propagation can reference the same occurrence. Public context is
validated and bounded by its definition. See
[typed errors and diagnostics](typed-errors-and-diagnostics.md).

Scientific values use stable semantic type tokens, explicit wire schemas and
exact scalar/array/dataframe encodings. Identity and serialization have separate
responsibilities. See [portable value identity](../ldd/portable-value-identity.md).

This release intentionally cuts over persisted formats. Use the
[storage cutover procedure](wave-i-storage-cutover.md) before opening an existing
operating profile with 0.28. Local source and effect state are never silently
reinterpreted as empty state.
