# Action contracts, recipe ownership and admission boundaries

This is the implemented low-level contract for the core 0.30 action path. It
connects authored declarations to selected work and actual execution facts.
[Current HOW](../current-how/actions-and-fundamental-contracts.md) describes public
use; [qualification](../current-how/core-0-30-qualification.md) records the measured
scope. Platform authentication, durable application jobs and remote scheduling
remain separate product responsibilities.

Contents:

1. Authored contracts — definitions, domain specializations and typed errors.
2. Selected graphs — coherent snapshots and bounded recipe specialization.
3. Execution identity — received arguments, normalized intent, sealed work and binding.
4. Negative vectors — concrete local acceptance evidence.

## 1. Authored contracts

`ActionDefinition` owns input/output `PortContract` values, typed caller
`ParameterContract` values, acceptance, declared direct error refs, source and
carrier binding policies, stage metadata and any pure local recipe reference.
`CommandDefinition` adds exact method/resources/providers/effects/reuse and a
finite `LogicalOutputPolicy` for physical work and logical attribution.
Operations, scenarios and cascades contain graphs with distinct logical purpose
and completion scopes. Each standard definition has one individual module and
one principal exported object; explicit import manifests assemble the catalog.

`CommandSpec` supplies the exact domain method, narrow immutable settings,
applicability, parameter restrictions and owned expected errors. A domain's
`errors` tuple contributes its definitions to the selected `ErrorCatalog`.
Domain roots do not generate command inventories. Common action models do not
import domain implementations or technical command handlers.

The caller parameter contract is an intersection at composition/binding:
consumer restrictions accumulate instead of replacing one another. Scientific
settings remain owned by the selected specification. Source restrictions retain
existing series/family/group/qualification sets, issue/material/evidence
identities, predicates and attribution strength.

`ErrorRef` is a declaration reference. `ErrorDefinition` gives it meaning and an
allowed context schema. `DiagnosticContract` separates owned, transitive and
applicable system refs. `Diagnostic` is an actual occurrence with its own ID,
location and causal links. A scientific assessment finding remains data unless
its owner explicitly raises/reports an execution diagnostic. Runtime diagnostic
admission validates context and disclosure before public projection; arbitrary
exception text does not establish an error code.

## 2. Selected graphs

`CatalogSnapshot` validates actions, domains and errors together, then derives
and caches conservative call/error/effect/provider/resource bounds. Its identity
covers the complete immutable selection. A custom overlay creates another
snapshot; it never mutates an existing service's basis.

A recipe receives supplied values, effective parameters, a selected immutable
target record and read-only catalog access. It returns a graph variant in its
declared envelope. It does not perform I/O. The preparer verifies:

- Original action identity and callable kind remain unchanged.
- Every child call belongs to the static or `possible_calls` envelope.
- Selected ports preserve authored restrictions, required outputs and acceptance.
- Entrances have the original declared names and cut mappings.
- Nested authored nodes, map/dispatch/repeat controls and recursion obey finite
  bounds before lowering.

Normal static definition cycles are invalid. An explicitly bounded potential
recipe cycle has a finite recursion-depth contract. The compiler carries its
expansion ancestry through nested map/dispatch/repeat compilers, so constructing
another compiler does not reset the bound. The archive recipes additionally
carry their representation depth through branch-specific parameters.

The compiler determines closure from requested outputs and mandatory checks,
effects and completion obligations. It lowers through generic graph operations,
source-policy binding and exact target specialization. Every expression-bearing
field contributes dependency edges. Dynamic templates preserve captures and
logical scopes, and receive the same bounded execution admission later.

## 3. Execution identity and decisions

| Boundary | Required contract |
| --- | --- |
| Received request | Strict mappings/field shapes, action ID, inputs, parameters, typed target, output selection, constraints and optional anchor. |
| Normalized intent | Effective defaults, exact input identities, selected catalog and an explicit temporal/deferred-selection basis. |
| Prepared plan | Complete validated graph including scopes, acceptance, diagnostics, nested templates, captures, obligations, method/settings and build/catalog/intent identities. |
| Final seal | Computed after normalization; verifies every identity-bearing field. A foreign schema/build/catalog or changed tree fails admission. |
| Actual binding | Immutable provider references, resource/budget profile, reference basis, journal identity and caller constraints, separate from live handles/credentials. |
| Admission context | Explicit plan/instance/effect phase, current binding, claims, obligations and concrete effect facts where available. |
| Admission decision | Accept/reject with typed reasons and the binding against which the decision was made. |

The exact immutable diagnostic contract contributes its own computed content
identity to the plan seal. All four field partitions, stored order and reference
contents participate. The digest is recomputed, so mutation cannot reuse a stale
cached value. Unsupported subclasses, mutable values or future extra fields use
complete structural traversal. The live and portable contracts retain their full
reference lists; this optimization avoids repeated temporary dictionary trees
during plan hashing.

Plan schema epoch 2 additionally seals logical-output policy and whether the
method came from the trusted selected domain specification. Admission rebinds
against that exact catalog and rejects a contradictory policy or qualification
even if its plan hash was recomputed. Generic reuse uses only explicitly neutral
fields; selected scientific methods retain the full target, settings and
parameter basis.

Root admission occurs before run registration. Dynamic work retains actual
instance binding. Optional provider resolution records a refined binding with
its parent identity. Concrete effects are checked against effect kinds,
destinations and replacement/deletion rules before claiming the mutation.
Admission facts include expected-state identity for guard inspection. Actual
physical comparison remains authoritative inside the provider's compare-and-swap.

The guard runs outside the coordinator lock. The service rechecks cancellation
and provider assumptions before registration. A rejected admission rolls back
provisional reservations and ownership. A successful computation, accepted
output, confirmed effect and completed purpose remain distinct facts.

`ExecutionService` constructs owners and delegates. Admission, work scheduling,
runner invocation, graph expansion, value lifetime, logical acceptance and
effect execution each have one implementation owner. Provider access checks
exact grant/resource/intent correspondence on every mutation. Resource
finalizers execute before effect settlement; conditional fallback file changes
also require the corresponding active directory guard.

## 4. Executed negative vectors

| Invariant | Regression owner |
| --- | --- |
| Catalog references, unknown fields, immutable closures, parameter/source intersections | `tests/actions_target/test_catalog_contracts.py` |
| Recipe restrictions, hidden nested size, injected entrances and recursive templates | `tests/actions_target/test_recipe_contract_preservation.py` |
| Explicit/discovered archive depth and branch parameter boundaries | `tests/actions_target/test_archive_recipe_bounds.py` |
| Intent identity, selection ownership and final plan tampering | `tests/actions_target/test_intent_and_plan_seal.py` |
| Exact compact diagnostic identity, portable fields and root/nested tampering | `tests/unit/shared/test_diagnostic_contract_identity.py`, `tests/actions_target/test_diagnostic_contract_seals.py` |
| Actual dynamic/provider/effect admission | `tests/core_target/test_binding_admission.py` |
| Foreign snapshots, safe descriptions and bounded continuation | `tests/sdk_target/test_typed_discovery_and_intents.py` |
| Distinct typed occurrences, causes, bounds and safe supplied diagnostics | `tests/core_target/test_typed_diagnostics.py` |
| HTTP status/304, journal failure and source-state quota context | `tests/core_target/test_http_failure_diagnostics.py`, `test_journal_diagnostic_failure.py`, `test_source_state_quota_diagnostics.py` |
| Format rejection before mutation of preserved state | `tests/core_target/test_storage_schema_cutover.py` |
| Composed owners, detached handles and resealed policy substitution | `tests/core_target/test_execution_composition.py` |
| Scoped mutation/resource/byte identity, lifetime and guard enforcement | `tests/core_target/test_scoped_provider_authority.py` |
| Exact logical provenance, mandatory fact failure and durable authority | `tests/core_target/test_logical_acceptance.py`, `tests/core_target/test_source_state_authority.py` |

These tests establish local contract behavior. They do not turn metadata into
proof of a remote provider's current availability, a publisher's complete
historical coverage, or a platform-specific deployment guarantee.
