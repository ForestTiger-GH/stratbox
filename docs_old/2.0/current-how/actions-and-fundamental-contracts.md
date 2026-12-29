# Actions and fundamental contracts

Stratbox exposes one action language and one execution path. The authored
catalog contains commands, operations, scenarios and cascades; bounded discovery
reports the actual selection and its counts.
Publisher specializations come from the five explicit domain catalogs. Error
meaning comes from the shared and domain error definitions. A `CatalogSnapshot`
validates and identifies this complete selection before preparation.

Contents:

1. Ownership and public entry points — locate the implementation responsibility.
2. Authoring an action — declare ports, parameters, file access, composition and finite recipes.
3. One coherent catalog selection — assemble explicit extensions and retain their lifetime.
4. Request, intent, plan and binding — distinguish content identity from admission.
5. Admission and actual effects — assess live providers and concrete destinations.
6. Bounded descriptions and diagnostic presentation — inspect metadata without exposing operands.
7. Diagnostics, exact values and storage cutover — preserve typed causes and persistent data.

## 1. Ownership and public entry points

| Owner | Public responsibility |
| --- | --- |
| `stratbox.actions.model` | Four action definitions, semantic ports, typed parameters, graph nodes, domain specification models and caller constraints. |
| `stratbox.actions.commands`, `operations`, `scenarios`, `cascades` | One principal `DEFINITION` in each individual action module; explicit `_manifest.py` files assemble these definitions. |
| `stratbox.actions.catalog` | `ActionCatalog`, `DomainCatalog`, standard manifests and coherent snapshot assembly. |
| `stratbox.shared.errors` | Error definitions and refs, catalog, contracts, diagnostic occurrences and safe machine projection. |
| `stratbox.actions.preparation` | Received requests, normalized intents, source specialization, local recipes and universal graph lowering. |
| `stratbox.actions.plan` | Prepared scopes and tasks, validation, schema epoch and final content seal. |
| `stratbox.core.execution` | Actual provider/resource selection, admission, one coordinator and one composed service. |
| `stratbox.core.effects` | Durable claims, exact mutation authority, receipt evidence and reconciliation. |
| `stratbox.sdk.StrategyBox` | Discovery, intent, preparation, preflight, invocation, submission and result lifetime. |

The callable package is `stratbox.actions`. Retired callable package paths and
raw default dictionaries have no compatibility aliases. Technical provider
capabilities retain their own meaning in `core.runtime.capabilities`.

## 2. Authoring an action

A command declares its method, inputs, outputs, caller parameter contracts,
resource claims, effects, required/optional providers, file access, acceptance,
reuse and owned expected errors. Its `MethodRef` is explicit trusted code. Listing the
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

### 2.1. Parameters, settings and restrictions

`ParameterContract` separates an absent value (`ABSENT`), a supplied `None`,
`False`, and numeric zero. It declares accepted Python types, a default,
requiredness, nullability, enum choices, numeric bounds, sensitivity, role and
an explanatory description. Booleans do not satisfy integer contracts; a
nonfinite scalar does not satisfy a finite numerical parameter. Unknown caller
parameters fail normalization. Misspelled explicit child-call parameters that can be
resolved from authored metadata fail catalog assembly, including unselected branches.

Common schema fragments declare types and constraints without injecting defaults
that would override a domain's settings. Explicit action defaults are normalized
before intent identity is calculated. A selected action and its domain
specialization intersect their restrictions: accepted types narrow, lower bounds
rise, upper bounds fall, choice sets intersect and the strongest disclosure
classification survives. An incompatible intersection fails explicitly.

Potential child branches contribute a conditional discovery envelope. Their
parameters have no global requiredness or injected defaults, and their possible
types/choices can form a union. This permits mutually exclusive branches to have
different defaults and required parameters. Preparation validates each actual
selected child against its own exact schema; a broad discovery envelope grants
no permission to bypass that check.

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

`LogicalOutputPolicy` declares which input attributes affect physical work and
how each logical output is attributed. Its finite kinds are `preserve`, `acquisition` and
`material_binding`; authority, participating ports and the permitted neutral
settings/target/parameter treatment are explicit fields. Preparation seals this
policy and trusted domain-method selection into each bound command. Admission
compares them with the selected catalog even when a modified plan has been
resealed. A specialized domain method retains its complete scientific context;
equal bytes alone cannot merge differently qualified logical uses.

`ReuseContract` grants permission to share one physical invocation. Commands
execute independently unless the selected method opts in. A deterministic
profile can allow live joins alone or also allow a retained completion. An
observation profile allows live joins within the same observation. Mutating
effects and exclusive ownership require independent execution. A domain
`CommandSpec` supplies its own policy when it replaces the method.

The method declares its dependency coverage through
`MethodRef.work_dependencies`. `None` leaves coverage unspecified. `()`
affirms that the physical call and activation already cover all dependencies. A named
`WorkDependency` selects an exact input port, settings field, effective
parameter, or immutable rule revision. A changing reference table belongs in
a sealed input or settings value actually read by the method. A revision
string on its own covers a rule shipped with the implementation.

The built-in opt-ins cover formula evaluation, JSON decoding and buffered
HTTP observations. Request preparation creates a new observation identifier
for each run. DBF decoding resolves encoding from the logical material
coordinate and runs independently. Workbook and CSV decoding also run
independently because their parser environment requires additional grounding.

### 2.2. Composition and local recipes

Operations compose commands/operations; scenarios compose operations/scenarios;
cascades compose scenarios. `Call`, `CollectCall`, `MapCall`, `DispatchCall` and
`RepeatUntil` retain their own explicit roles. Ordinary dependency and static
definition cycles fail catalog admission. Assembly checks all authored branches,
including branches absent from a particular request. It checks producer/consumer
port compatibility, explicit parameter names and literal values, required inputs,
known outputs and declared obligations wherever those facts are statically known.

Facts that require a selected target, value path or dynamic input are recorded in
`CatalogSnapshot.deferred_constraints`. Each entry identifies its authored
location and reason. Preparation and bound input/output guards perform the
remaining check with concrete information. A deferred constraint is an explicit
qualification of catalog validation, rather than an assertion that a dynamic
value was already inspected.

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
when other work is pruned. Recipe validation preserves required input and output
contracts, acceptance, required checks/effects/completions and declared entrance
proofs. A recipe cannot erase an obligation merely by returning a different
finite graph.

`DispatchCall.alternative_parameters` and `omitted_inputs` declare branch-specific
adaptation in the graph. All expression-bearing fields contribute dependencies.
A map or repeat uses finite bounds; caller values can tighten authored limits.
Unrolled cascade members are checked against their bound before graph creation.

#### Values that control graph expansion

| Authoring site | Graph decision |
| --- | --- |
| `Condition` | Whether the guarded call or scope can proceed. Inherited conditions run from outermost to innermost and stop at the first false or refused decision. |
| `MapCall.items` | Membership and order from a finite `tuple` or `list`. Each position binds the one prepared template, including positions holding equal values. |
| `DispatchCall.selector` | One prepared alternative. Format dispatch checks both the inspection and the exact forwarded material. |
| `RepeatUntil.initial` and the preceding pass's `state_output` | Start the first pass, continue, converge or reach the pass limit. `stop` uses a `SemanticPredicate` and defaults to `converged equals True`. |

A plain reference is sufficient when the owner needs shape, logical output use
and provenance. Use `ControlInput(value, path=..., qualifications=...)` to
declare an extra projection or a positive qualification on the source value.
For example, `Condition(ControlInput(OutputRef('check', 'policy'),
path='eligible', qualifications=(requirement,)), equals=True)` checks the
qualification of the accepted `policy` and compares its `eligible` field.
`RepeatUntil.state_qualifications` applies to the preceding pass's state.
Requirements on the initial input belong on its own `ControlInput`.

Control paths read mapping keys, sequence indexes and declared dataclass fields.
Conditions compare typed scalars. An accepted `False`, an accepted `0` and a
missing value have separate meanings.

The prepared plan retains each control expression's source, projection, guards,
qualification requirements and authored site. Qualified sites in dynamic recipes
also declare their minimum requirements in `recipe_control_requirements`. The
catalog binding checks the resulting contracts when a sealed plan is submitted.
Prepare plans again after a plan schema change. Decision receipts and logical
work admission are described in [Admission and resource scheduling](core-execution-and-admission.md#graph-control-and-instance-admission).

### 2.3. File access requirements

Each `AccessRequirement("filestore", operation, required=True)` asks for one
operation after the role has been selected. The role must appear in
`required_providers` or `optional_providers`. The operation names are `read`,
`enumerate`, `stat`, `inspect`, `scope`, `validate_destination`,
`validate_layout` and `observe_transition`. The command's declarations form a
canonical immutable tuple with one entry per role and operation. An empty
tuple grants zero file read operations, including for commands that declare a
storage effect.

A required role can be selected before invocation. An optional role stays
deferred until the method requests it, such as a decoder opening a retained
material. Once the role is selected, all required operations must be supported.
An optional operation may be absent. The method can check it through
`supports_read(operation)` and select the corresponding fallback or emit a
qualified failure for the requested mode.

## 3. One coherent catalog selection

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

A standard snapshot is reused. `StrategyBox.overlay()` jointly assembles action,
error and domain additions, validates conflicts and returns an immutable
`CatalogSnapshot`. Definitions with the same identifier must agree exactly.
Independent overlays can give a new error code different meanings because they
are separate selections; neither changes the base snapshot.

```python
with StrategyBox() as box:
    selected = box.overlay(DEFINITION, errors=(ERROR_DEFINITION,))
    intent = box.intent(DEFINITION.id, inputs={"value": 3}, snapshot=selected)
    plan = box.prepare(intent)
    metadata = box.describe(DEFINITION.id, snapshot=selected)
    error_metadata = box.describe_error(ERROR_DEFINITION.code, snapshot=selected)
```

Supply `domains=(DOMAIN_SPEC,)` to the same overlay call when a new immutable
domain is required. Domain-owned error definitions join the same catalog.
`intent`, `prepare`, `invoke`, `submit`, `preflight`, discovery, error descriptions
and source selection accept the explicit `snapshot` argument. An inline
`ActionDefinition` remains a convenient action-only extension of the chosen
scope. `LocalProfile` also accepts a complete snapshot or explicit catalogs.

`StrategyBox` keeps one executor. Each admitted run retains its exact selected
snapshot and error catalog. Normalization, contract checks, journal facts and
result descriptions use that catalog. Physical work sharing includes catalog
identity, preventing runs with different error meanings from sharing a failure
under one interpretation. `RunResult.error_catalog` and
`PreflightReport.error_catalog` preserve the selected error metadata.

### 3.1. Bounded snapshot ownership

An explicit overlay handle, a live intent, a live prepared plan, a preflight
report or an admitted run/result keeps the selected snapshot available. Temporary
intent/plan ownership uses weak references; releasing those artifacts releases
their snapshot lease. Preparing a request transfers its temporary normalization
lease to the returned plan. The registry retains no abandoned overlay merely
because it was used earlier.

`StrategyBox(snapshot_limit=64, snapshot_owner_limit=4096)` bounds distinct live
registered snapshots (including the base) and SDK intent/plan leases. A capacity
refusal raises `sdk.snapshot_capacity_exhausted` with its dimension, current
count and limit. Active artifacts are preserved. Release unused handles and
artifacts, or explicitly configure a larger justified limit. Keeping many live
results also remains subject to execution result/resource limits.

A foreign or released selection fails before SDK execution creates a session or
starts effects. Supplying an explicit validated snapshot is a deliberate way to
select it; a catalog identity string alone is insufficient. Closing the box
releases its registry, while independently held immutable metadata remains
ordinary caller-owned data.

## 4. Request, intent, plan and binding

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

The bound command carries the authored access requirements into the sealed
closure and into the catalog correspondence check. Prepared plan schema epoch
3 includes this declaration. Prepare a new plan from the original invocation
when running a plan produced under an older epoch.

Every `BoundCommand` and `PreparedScope` has a resolved `DiagnosticContract`.
Commands include selected `CommandSpec` errors. Composite scopes include their
own errors and the actual selected children and dynamic templates, rather than
repeating the entire potential authored call graph. Direct, transitive and system
partitions participate in the content seal. A child's system failure is a
transitive cause for its parent; it grants no permission for the parent to emit
that code as an independent own failure.

The selected-snapshot execution route also calls `validate_catalog_binding`.
It re-resolves the bound command, method/settings/parameters, ports, target,
acceptance, stages and diagnostics against the immutable catalog before effects.
Scope contracts and selected output restrictions are checked as well. A caller
recomputing a seal after altering a method or contract therefore does not establish
catalog correspondence. Trusted Python authoring remains an in-process capability;
these checks establish functional contracts, not a security sandbox.

Relative publication selection records one UTC anchor in the intent. A supported
date-axis criterion receives the anchor as an upper date bound. Opaque issue
ordering remains explicitly deferred discovery. Anchoring does not claim that
remote contents were frozen, and a portable candidate is not automatically a
durable, restartable job. Current ordinary in-process intents remain ephemeral.

## 5. Admission and actual effects

An admission guard receives `AdmissionContext` and returns an
`AdmissionDecision`. The context identifies a `plan`, `instance` or `effect`
phase, the actual binding, immutable plan facts and finite claims. Rejections
retain all bounded typed reasons, the decision phase and the binding reference.
The summary occurrence links the reason occurrences instead of dropping all but
the first reason. Dynamic maps, repeats and dispatch instances reuse this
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

Operation checks use the immutable offer of an already selected adapter. A
known offer can confirm a mandatory operation of a static command or block it
with `provider.capability_missing`. Roles awaiting selection, conditional tasks,
unexpanded branches and unavailable optional operations remain deferred.

Readiness assessment has independent command, check, diagnostic, text and byte
budgets. Defaults are `max_commands=1000`, `max_checks=2000`,
`max_diagnostics=256`, `max_text=2048` and `max_bytes=262144`.
A reserved terminal finding reports the exhausted dimension and limit. An
incomplete assessment is `blocked`, sets `truncated`, and identifies the reason
in `truncation_reason`; it cannot advertise an incompletely checked plan as ready.
A bounded report is a qualification of the attempted assessment, not a forecast
of scientific success.

## 6. Bounded descriptions and diagnostic presentation

The public descriptions distinguish potential definitions, selected target
constraints, prepared facts and observed execution results:

| Interface | What it establishes |
| --- | --- |
| `describe(action_id)` | Authored ports, parameter envelopes, acceptance, calls, error partitions, provider/effect requirements, command file access, per-task resource maxima and dynamic bounds. |
| `describe(action_id, target=..., snapshot=...)` | Applicable target bindings, exact domain parameter schemas and errors, selected source restrictions, and any missing required specialization. Composite branches remain potential until preparation. |
| `describe_plan(plan)` | The selected outputs, task/scope obligations, bound input/output guards, command file access, diagnostic contract identities and partitions, deferred templates, stage/target metadata and explicit trust status. |
| `describe_plan(plan, template_identity=...)` | Details of one immutable nested map/repeat/dispatch template within the verified root. An identity outside that root is rejected. |
| `describe_diagnostic(result, diagnostic_id)` | One retained occurrence joined to its selected ErrorDefinition, safe context, causes, location, outcome and omitted-history count. A missing retained ID is an ordinary `KeyError`. |

For action descriptions, `offset` and `limit` page ports, parameters, access
requirements and error refs. `detail_page` supplies counts and continuation.
Composite resources report `per_task_resources` and an explicitly unresolved
total-resource claim: concurrency and selected cardinality determine admission.
This avoids inventing a precise aggregate from a conservative static graph.

For prepared descriptions, `offset`/`limit` page tasks and scopes.
`detail_offset`/`detail_limit` independently page their dependency lists, error
partitions, parameters, guards, alternatives, access requirements and
obligations. Large scientific inputs and settings are absent. Handler locators,
raw source URLs and secret parameter defaults are excluded. Each response
additionally obeys `max_bytes`;
item/depth/text/byte truncation is explicit and requires a smaller page or a
continuation, rather than pretending that omitted detail was returned.

Command definitions and prepared command entries expose the boolean
`settlement_only` capability. Its default is `False`. A command that declares
`True` must declare at least one effect kind and can settle only an exact
retained effect with the same identity, kind, resource and intent. The
capability participates in definition and plan seals; it does not depend on
the command's name. Metadata exposes that declared restriction, while runtime
checks establish whether the supplied obligation is eligible.

`StrategyBox.describe_plan()` verifies the content seal, build and selected
catalog. Its trust block labels `integrity="verified"`, `catalog="selected"`,
`admission="pending"` and `execution="not_observed"`. The standalone
`machine.plan_view()` performs safe projection and labels integrity/catalog as
unverified. Neither description claims that a provider or an execution outcome
has already been admitted.

The text renderers `format_diagnostic(occurrence, catalog=...)` and
`format_result(result)` provide one neutral presentation for notebooks and
terminals. They retain occurrence IDs and cause refs, avoid output-data traversal,
and report omitted detail. For a complete offline example, run:

```sh
PYTHONPATH=src python examples/typed_overlay.py
```

The example creates a custom action and error definition, prepares and executes
both a valid input and a handled invalid input, then retrieves the detailed
failure by its occurrence ID. It opens no network connection.

## 7. Diagnostics, exact values and storage cutover

`RunResult.diagnostics` contains typed occurrences. `diagnostic_codes` is a
convenient code projection. Distinct occurrences of the same code remain distinct,
and repeated propagation can reference the same occurrence. Public context is
validated and bounded by its definition. See
[typed errors and diagnostics](typed-errors-and-diagnostics.md).

Scientific values use stable semantic type tokens, explicit wire schemas and
exact scalar/array/dataframe encodings. Identity and serialization have separate
responsibilities. See [portable value identity](../ldd/portable-value-identity.md).

The 0.28 format cutover and the 0.29 prepared-plan revision have distinct
boundaries. Follow the [storage cutover procedure](wave-i-storage-cutover.md)
for incompatible older profiles; prepare new plans for the 0.29 build. Unchanged
storage and portable value formats retain their existing epochs. Local source
and effect state are never silently reinterpreted as empty state.
