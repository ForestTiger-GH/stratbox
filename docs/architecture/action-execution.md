# Standard actions, explicit specialization and direct execution

Stratbox exposes four callable kinds through one standard catalog. A command
performs an independently useful action. An operation establishes a reusable
functional result. A scenario accomplishes a purpose. A cascade coordinates
independent scenario purposes. Each kind retains its own outputs and acceptance.

The implementation uses static domain knowledge and a single execution service.
Publisher interpretation is limited to the scientific scope supported by actual
methods and material. A registered route establishes its contracts, not universal
coverage of every historical publisher layout.

## Contents

1. Ownership — definitions, domain knowledge and technical execution.
2. Specialization — a direct method and narrow settings for one action.
3. Preparation — typed closure, source agreement and retained purposes.
4. Execution — physical work, values, effects and observation.

## 1. Ownership

| Owner | Responsibility |
| --- | --- |
| `actions/model` | Four kinds, semantic ports, graph constructs and static domain records. |
| `actions/commands` | Individual authored definitions and an explicit import manifest. |
| `actions/operations`, `scenarios`, `cascades` | Source-independent graphs and purpose contracts. |
| `actions/preparation`, `plan` | Exact specialization, closure and prepared logical/physical work. |
| `domains/<publisher>` | Series facts, shared rules and scientific methods. |
| `core` | Providers, direct execution, resources, values, effects and journals. |
| `sdk` | One discovery and invocation facade. |

Commands do not arise from a loop wrapping each publisher function in a new
command and operation. Domain methods implement standard procedures. A genuinely
different promise requires a distinct standard action or composition.

## 2. Direct command specifications

Each domain exports `DOMAIN` with immutable `common`, `series`, `calculations`
and `products` mappings. A `SeriesSpec` describes a continuing logical table,
its publication relationship, semantics and command entries. Each `CommandSpec`
contains a `MethodRef`, narrow immutable settings, typed caller parameters,
owned expected error refs and applicability conditions.

The outside preparer selects the target record and the entry for the requested
action. Common constants and settings are referenced directly. There is no second
profile catalog, contribution merger or operation generator.

The method protocol is `method(inputs, settings, context) -> named outputs`.
Methods receive the services authorized for that action. Table interpretation
consumes supplied evidence; it does not hide a fresh download, product write or
notification inside the parser.

## 3. Preparation and source agreement

Closure starts at requested outputs, required checks, completion obligations and
effects. Supplied physical evidence can eliminate decoding; a supplied accepted
dataset can eliminate acquisition and extraction. Unused branches do not require
their optional backends.

A prepared command contains the exact method/settings basis, typed ports,
source requirements, resources and effects. Actual input evidence is checked
against the requested target. A known B original cannot satisfy an A-only request.
Unknown caller attribution remains qualified until the required checks establish
it. A shared asset can support several series through explicit logical uses.

Logical operation/scenario/cascade scopes survive lowering into physical work.
Bounded maps, format dispatch and scientific iteration enter the same admission
path as initial work. Ordinary dependency cycles remain invalid.

A definition can declare a pure `recipe` method to specialize its graph from
supplied entrances and target facts. This reference belongs to the definition;
the compiler has no growing switch over operation identifiers. The strategy
preserves the definition's identity and callable kind. Command parameters which
reference earlier outputs also establish dependency edges.

## 4. Direct technical execution

The execution service schedules actual commands without translating them into
a retired operation runtime. Resource claims are explicit and include mandatory
base classes. Pure physical work can be shared while logical consumers retain
independent source uses, acceptance, cancellation and outputs.

An accepted dataset, a completed purpose and a confirmed storage/delivery effect
are different facts. Unknown effects require reconciliation. Journals retain
qualified facts, and notification subscriptions consume those facts independently.

The service composes admission, scheduling, graph, value, runner, acceptance,
effect and observability owners. The coordinator orders their decisions under
one execution condition. Execution State validates and records the resulting
run and task transitions. Graph computes a decision from the prepared control
sources and confirms its journal fact before applying it. The canonical owner
checks any explicitly required qualifications. Admission evaluates the selected
slice on its own merits. Its tasks and scopes enter the run registry with the
parent's expansion step, so status reads see one coherent graph.

A prepared command carries a `MethodRef`. The execution path is
`MethodRef → binding → Runner → LocalPythonBackend → InvocationCompletion → Acceptance`.
Binding selects the concrete callable for a generation. Runner isolates its
arguments and supplies a `CommandContext` with scoped ports for declared
capabilities. The local backend invokes the method synchronously as
`method(inputs, settings, context)` on the worker that runs Runner. Runner
checks the raw return and seals the physical completion.

One bounded worker pool performs physical invocation and prepares acceptance
candidates. Acceptance validates each logical consumer's outputs and evidence
independently, including when a consumer joins shared work or takes a cached
completion. It publishes exact output groups through the journal's canonical
owner. The coordinator applies confirmed uses and the task outcome together
under the condition. Execution State is the in-process lifecycle and status
record. Journal facts support replay, and a durable journal preserves those
facts across service restarts.

Technical handlers under `core/commands` are thin binding adapters to
Materials, Processing, Publication, Formats, Storage and Notifications. They
use scoped context ports and the same effect protocol.

Logical output policy is an explicit sealed part of the selected command.
Acquisition, material attribution and evidence qualification follow that policy;
the execution engine does not infer them from action names. Accepted logical
uses retain producing occurrence IDs separately from payload identity. Required
facts commit before in-process authority becomes available to later consumers.

Only Stratbox has a release version. Rules, references and material are pinned
by exact content/build identities and factual dates, not independent component
release counters.

## 5. Coherent fundamental contracts

An immutable `CatalogSnapshot` combines actions, domains and error definitions,
validates their references and caches derived call/error/effect/provider bounds.
`InvocationRequest` is normalized into an `ActionIntent`; preparation constructs
and validates the complete `PreparedPlan` before sealing its content identity.
One runtime activation owns the selected technical adapters for a service.
Admission combines actual role references and resource constraints into an
`ExecutionBinding`. An `AdmissionContext` carries the binding through root,
dynamic-instance and concrete-effect checks. Deferred role selection updates
that lineage within the same activation. The command context exposes the
selected adapter through its scoped port. All four callable kinds use this path.

Typed `Diagnostic` occurrences preserve safe context and causal references.
Stable semantic type tokens and explicit wire/storage epochs replace dependence
on Python module locations. The [implementation guide](../current-how/actions-and-fundamental-contracts.md)
owns detailed APIs; the [cutover procedure](../current-how/wave-i-storage-cutover.md)
owns transition of installed profiles.
