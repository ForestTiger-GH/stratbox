# Product editions, publication and delivery

Route: [qualified data lifecycle](data-lifecycle.md), [Actions and fundamental
contracts](actions-and-fundamental-contracts.md), [persistent operation](persistent-operating-profile.md),
and [journal notifications](action-notifications.md).

A managed product is an independently specified composition of exact accepted
content and retained representations. Building it produces an immutable edition.
Publishing it conditionally changes the current edition of a logical slot.
Delivering it copies requested members to explicit destinations and records the
observed physical outcomes. Each step has its own authority and evidence.

The implementation uses the existing Actions graph, acceptance, State & Evidence,
Effects, retention and recovery owners. Product commands participate in ordinary
preparation, bounded execution, cancellation, settlement and diagnostic reporting.

## 1. Select the required level of work

| Request | Action or facade | Result |
| --- | --- | --- |
| Prepare a display value or export bytes | `command.view.prepare`, `command.product.render` | A typed view or representation with its actual assessment |
| Retain a representation or an archive once | `operation.product.retain`, `operation.archive.retain` | Immutable retained bytes and a confirmed physical receipt |
| Bind an exact retained member | `command.product.bind` | A `ProductMemberBinding` connecting accepted content, accepted representation and retained bytes |
| Render, retain and bind one dataset member | `operation.product.member` | A member ready for an independently declared product obligation |
| Assemble, qualify and seal members | `operation.product.build` | An accepted `ProductEdition` and its candidate, assessment and manifest |
| Publish the accepted edition into an empty slot | `operation.release.publish` | A canonical publication receipt and a new publication token |
| Replace or withdraw an edition | `command.release.replace`, `command.release.withdraw` | A conditional canonical transition with retained history |
| Prepare a finite delivery | `products.plan_delivery(intent)` | An ordinary prepared plan; this call performs no write |
| Execute that delivery | `box.run(plan)` or `operation.delivery.deliver` | Actual member outcomes and a canonical delivery receipt |
| Write a reviewable manifest file | `command.release.materialize_manifest` | A physical JSON representation and a storage receipt |

One-shot retention accepts the existing partial representations supported by its
renderer and preserves their assessments. It creates no edition, publication token
or canonical delivery registration. Its optional `named_destination` remains a
physical export request. Use the managed route when a consumer needs independent
completeness obligations, immutable edition identity, publication history or
edition-specific delivery.

## 2. Establish obligations before collecting successful outputs

Every catalog `ProductSpec` has a `product_contract`. It declares the logical
product, slot policy, member roles, accepted content types, competent producers,
required qualifications, representation profiles, publication policy and finite
limits. A `ProductScope` selects the exact logical period or scope, coverage,
knowledge policy and optional measurement window.

```python
definition = box.products.definition("rosstat.kep2.monthly")
description = box.products.describe("rosstat.kep2.monthly", limit=20)
requirements = box.products.requirements(scope, snapshot=selected_snapshot)
expectation = requirements.expectation
```

Here `scope` must be a `ProductScope` for that definition. The returned
`ProductRequirements` binds the authored definition identity and the selected
catalog snapshot. Preparation and execution re-resolve that binding. A caller
may tighten a policy or lower a resource limit; substituting weaker obligations
behind an otherwise valid catalog identity fails admission.

The expectation is defined before execution. Required members, optional members,
alternative groups and closed empty scopes retain their separate meanings. A
collector containing only successful members cannot establish the completeness
of a larger requested set. Alternative profiles can satisfy an explicitly authored
minimum; failure of an optional member remains visible without automatically
defeating the independently satisfied required set.

Finite ad hoc products use an explicit `ProductContract` with an `adhoc:` product
identifier. Its typed contract travels with the requirements and is validated
against the selected catalog's actual producer, target and renderer capabilities.
The [offline example](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/examples/product_lifecycle.py) demonstrates one
independently required local table. Its authored demonstration rows establish
only that selected table's completeness.

The current KEP2 catalog exposes one logical `rosstat.kep2.monthly` product with
CSV and XLSX profiles. Choose the profile by its exact `profile_id`, pass the
corresponding format to a one-shot renderer, or tighten
`requirements.policy.required_profiles` for a managed build. A representation
format does not create a second logical monthly product.

## 3. Preserve exact identity at each boundary

| Value | Meaning | Authority it does not supply |
| --- | --- | --- |
| `ProductSlotKey` | Stable product, axes, period, variant and slot policy | A physical destination or an edition |
| `ProductDefinitionRef` | Exact authored definition and selected catalog snapshot | A successful build |
| `AcceptedUseRef` | Exact accepted occurrence in a journal stream | Currentness or continued physical availability |
| `ProductMemberBinding` | Exact content and representation, with a retained artifact binding | Product-wide completeness |
| `ProductManifest` | Requirements, members, basis and measured coverage | Publication or delivery |
| `ProductEdition` | An accepted qualified immutable composition | The current pointer of its slot |
| `PublicationToken` | Stream, exact slot, generation, current edition and last transition | Suitability of that edition for every later use |
| `ProductDeliveryReceipt` | Actual outcomes for one immutable delivery intent | Publication or a guarantee of later availability |

Two equal byte sequences may share physical storage. Their accepted logical
occurrences remain distinct. The binding command verifies the exact content and
representation relationship, the declared profile, the confirmed retention effect
and the retained bytes. A file path, a hash or a caller-created metadata object
cannot stand in for the accepted occurrence.

For raw originals, a retained `ImmutableMaterialRef` may be both exact accepted
content and representation. Use an `originals` profile authored for the actual
material producer. This records byte preservation while retaining any scientific
limitations of the original material.

## 4. Build an immutable edition

The full runnable route is:

```sh
python examples/product_lifecycle.py --workspace ./product-workspace
```

It uses a persistent local profile, two explicit demonstration rows, actual
retention, canonical publication and real local delivery. Repeating it creates a
new edition, conditionally replaces the observed current edition and chooses a
new delivery directory.

The central build sequence is small once content and requirements exist:

```python
with box.invoke("operation.product.member", inputs={
    "dataset": box.evidence.bind(content_ref),
    "key": requirements.member_rules[0].key,
    "profile": profile,
    "destination": "retained",
}) as formed:
    member = formed.output("member")

with box.invoke("operation.product.build", inputs={
    "requirements": requirements,
    "members": (member,),
}) as built:
    edition_ref = built.accepted_use("edition")
    edition = built.output("edition")
```

The caller checks each result's `outcome` and diagnostics before reading required
outputs, as the runnable example does. The member key comes from the resolved
requirements and therefore carries the selected slot coordinates.

`operation.product.build` composes `command.release.assemble`,
`command.product.qualify` and `command.product.seal`. Assembly evaluates the
independent expectation. Qualification resolves exact members, producer authority,
scientific requirements, representations, retained availability and cross-member
rules under shared finite budgets. Sealing requires the matching accepted
candidate and assessment. The canonical acceptance transaction commits edition
authority with the accepted result and its compact fact.

Missing required members, unknown evidence, disallowed assumptions, profile
mismatches, incomplete scans and qualification failures remain explicit. A known
partial product requires an authored policy that permits its actual scope.
Replacing a current edition with a partial one requires the separate replacement
permission. Empty products require both a closed empty expectation and an
explicitly permissive policy.

`scenario.analysis.prepare` uses explicit `formation="analysis"`, `"retain"`
or `"managed"`. A destination alone does not choose managed formation.
`cascade.analysis.release` composes explicitly requested scenario branches, member
formation, independent build and conditional publication. Failed branches remain
part of the expected scope; collected successes do not redefine it.

## 5. Publish, replace, withdraw and reconcile

Publication uses an exact token as a compare-and-set precondition:

```python
from datetime import datetime, timezone

token = box.products.current(requirements.slot)
with box.invoke("operation.release.publish", inputs={
    "edition": box.evidence.bind(edition_ref),
    "expected_token": token,
    "transition_id": "release-2026-11-reviewed",
    "reason": "Publish the reviewed selected period.",
    "evaluated_at": datetime.now(timezone.utc),
}) as result:
    publication = result.output("publication")
```

The initial publish requires an eligible exact edition and the exact observed
empty-slot token. Replacement uses `ProductPublicationIntent(operation="replace",
...)` with the current token and `predecessor=token.current`. Withdrawal identifies
the exact target edition. Withdrawing the current edition clears that pointer;
withdrawing an older edition preserves a different current edition.

`command.release.prepare` constructs the intent from an accepted edition binding
when a caller wants to review or persist the intent before invoking the relevant
mutation command. The transition identifier and its immutable body define one
request. Replaying that exact request returns the committed result. Reusing the
identifier for another body or presenting a stale token is a conflict.

The canonical transaction records the transition, exact relation, current pointer,
retention roots and compact journal facts atomically. Publication is independent
of filesystem path replacement and notification transmission.

An interruption after a commit can leave an Effect acknowledgment `unknown`.
Resolve the exact request with `command.release.reconcile` or inspect
`products.transition(intent)`. Reconciliation reads canonical evidence and settles
the existing effect. It does not create a second publication transition. A known
refusal and an ambiguous commit are distinct outcomes.

## 6. Deliver exact members to explicit destinations

`DeliveryIntent` binds an exact edition, an independently closed delivery
expectation, selected `DeliveryMember` records, a physical namespace and exact
provider scopes for each destination. Current delivery includes the publication
token naming that edition. Historical delivery is an explicit purpose, and a
correction identifies the prior delivery and the exact destination bytes it
expects to replace.

```python
from stratbox.core.materials.references import provider_scope
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember

destination = "deliveries/reviewed/table.csv"
intent = DeliveryIntent(
    "delivery-reviewed", edition_ref, requirements.expectation,
    (DeliveryMember(member.key, member.artifact, destination,
                    provider_scope(store, destination)),),
    provider_scope(store, "deliveries"), "deliveries",
    expected=publication.current,
    evaluated_at=datetime.now(timezone.utc),
    knowledge_cut=local.journal.knowledge_cut(),
)
plan = box.products.plan_delivery(intent)
with box.run(plan) as result:
    receipt = result.output("delivery")
```

`store` and `local` come from the owned `LocalProfile` in the runnable example.
Every destination lies within the declared namespace. Provider scopes describe
the actual provider's authority for those paths. `create_only` protects an existing
destination; `replace_if_matches` requires the exact observed `ByteIdentity`.
The local provider uses its conditional directory guard and staged writer to
verify the resulting bytes.

The operation registers the immutable intent, applies bounded member effects and
aggregates actual confirmed storage evidence. Submitted status strings cannot
establish a successful delivery. Optional completion-marker materialization occurs
only after the required delivery obligation is satisfied and has its own physical
effect. A marker requires both `marker_destination` and `marker_provider_scope`.

The receipt can be `confirmed`, `partial`, `unknown` or `rejected`. Each member
retains its own outcome, effect identifier and receipt reference. A conflict at one
destination preserves earlier confirmed members. An unknown member or marker also
keeps the canonical aggregate available for inspection, even when the overall
Action run has outcome `unknown`. Read `products.delivery(delivery_id)` in that
case, reconcile the exact member with `command.delivery.reconcile`, and invoke
`command.delivery.aggregate` to record the newly established evidence.

An existing delivery continues to refer to its original exact edition after
replacement or withdrawal. Reconciliation may establish what a previously
attempted write actually did. A new current delivery rechecks its publication
precondition. Neither successful delivery nor failed delivery changes the current
publication pointer.

`command.release.materialize_manifest` is a separate physical operation. Supply
the exact edition reference and destination, with `policy="replace_if_matches"`
and `expected_destination` when replacing an observed file. Its JSON output is a
representation of canonical data, and the publication ledger remains authoritative.

## 7. Read suitability, history and availability separately

| SDK surface | Question answered |
| --- | --- |
| `products.definition`, `page`, `list`, `describe` | Which authored products and profiles exist in the selected snapshot? |
| `products.requirements`, `expectations` | What obligations apply to this declared scope? |
| `products.current(slot, cut=...)` | Which exact edition is current at this canonical horizon? |
| `products.edition(ref)` | What compact metadata identifies this exact edition? |
| `products.value(ref, max_bytes=...)` | What is its bounded immutable edition body? |
| `products.manifest(ref, offset=..., limit=...)` | Which manifest members fit this deliberate display page? |
| `products.editions`, `history`, `deliveries` | Which canonical records are visible within the bounded query? |
| `products.transition_detail(transition_id, max_bytes=...)` | What exact intent, reason, predecessor, evaluation time and proof support this historical transition? |
| `products.currentness(ProductUseRequest(...))` | Is this exact edition suitable for this purpose, policy, scope and knowledge cut? |
| `products.availability(ProductAvailabilityRequest(...))` | Are its retained physical representations available at the checked time? |
| `products.impact(ProductImpactRequest(...))` | Which exact editions are reached by the existing dependency impact traversal? |
| `products.processing(ProductProcessingGoal(...), evaluated_at=...)` | Which exact members can be reused and what finite processing work remains? |
| `products.plan_correction(...)` | Which explicit correction targets follow from the supplied evidence? |

A current pointer can coexist with later invalidation, dispute or unavailable
bytes. These findings do not silently rewrite an immutable manifest or publish a
replacement. Use suitability assessment for the actual consumer purpose, and
make correction or withdrawal an explicit action.

All list queries carry byte and scan limits, a knowledge cut, and a cursor when
more source records remain. Preserve the same query and horizon when continuing
a cursor. `describe_product` uses the `stratbox.product/1` machine schema with
deliberate pagination and byte bounds. Source completeness and display truncation
are separate fields; a short display page is not evidence that the underlying
source is complete. Machine descriptions expose exact references and identities
while excluding scientific payload bodies and destination paths.

The common processing planner receives the product assessment. Exact content
reuse, representation work, retention, edition build, publication and delivery
remain independently requested stages. Publication and delivery intents are
explicit inputs; an assessment does not perform those effects.

### Reuse content after a profile change

The runnable example includes an actual CSV-to-JSON profile change:

```sh
python examples/product_lifecycle.py --workspace ./product-workspace --change-profile
```

Its `reform_json` function creates a revised finite ad hoc contract and a
`ProductProcessingGoal` with the previous exact member and edition. The product
assessment chooses two decisions: form the changed representation from the exact
accepted table, then assemble, qualify and seal the new edition. The ordinary
processing interface executes those decisions:

```python
assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
plan = box.prepare_processing(assessment, requests)
with box.run(plan) as result:
    updated_member, updated_edition = result.output("results")
assert updated_member.content == original_content_ref
```

The example's explicit `requests` bind the first decision's view, representation,
retention reference and member by their step outputs. The second decision consumes
that exact member through `decision_inputs`, then binds its candidate and
assessment to sealing. The executed sequence is view preparation, rendering,
retention, member binding, assembly, qualification and sealing. Source acquisition
and interpretation remain fulfilled by the exact prior accepted table. The new
edition is separate from the previously published edition, and the publication
token remains unchanged until another explicit transition.

### Repair physical bytes without changing the edition

When a retained member is missing or changed, the product assessment checks its
intrinsic scientific evidence separately from its physical availability. If the
exact edition remains intrinsically valid, it selects an explicit
`command.artifact.commit` repair from the accepted representation and reuses the
existing edition. Supply a deliberate `repair_id` in that command's parameters.
The physical owner verifies the expected bytes and records a new repair effect;
the immutable edition retains the original artifact binding and receipt.

An unavailable provider or an exhausted read budget yields an incomplete decision.
It supplies no permission to overwrite an unrelated file. A subsequent delivery
has its own explicit intent, publication precondition and destination checks.

### Correct a scientific result

Use the existing source-change or result-supersession evidence to identify exact
affected editions through `products.impact`. `products.plan_correction` returns
the requested editions, observed publication tokens, evidence and reasons under
one shared scan/byte budget. It is a read-only preparation step. Recompute the
affected scientific content through its normal Actions, form and qualify the new
edition, then submit an explicit conditional replacement. Historical exact reads
retain the original accepted facts; strict latest use honors the observed change.
Previously delivered files retain their original delivery history. Sending a
correction requires a separate delivery intent linked to the prior delivery.

## 8. Retention, recovery and committed facts

Current editions, unresolved transitions and pending deliveries protect their
required accepted evidence and physical bindings through the existing retention
mechanism. Historical withdrawal and delivery outcomes remain append-only facts.
Retirement still obeys consumer acknowledgment and protected-root constraints.
Verified recovery checks canonical product indexes and their cross-owner Effect
evidence before admitting a recovered profile.

### Native scientific content

The selected domain snapshot may declare a finite `PayloadCodecSpec` vocabulary
for scientific carriers. The local profile binds those trusted callbacks before
opening runtime work. Stored payloads contain the codec ID, authored schema and
declaration identity. Decoding selects only that admitted vocabulary and verifies
the exact semantic fingerprint, dependency closure and finite byte limits.

The normal accepted-value owner handles native datasets and their immediate
`View` wrappers. CBR industry and SORS scientific values can therefore be read
after a cold restart and included in a verified recovery package. Only codecs
actually used become durable profile requirements. Reopening or restoring with a
missing or changed declaration fails before writable restoration. Revise the
codec schema/declaration when its semantics change; declaration identity does
not hash callback implementation bytecode.

Domain methods may submit bounded output evaluations through `context.qualify`.
Acceptance verifies the selected rule, competent method, exact accepted operands
and actual output before creating a canonical qualification claim. The supported
evaluation kinds are scientific derivation and calculation applicability. The
method's evaluation remains separate from source acquisition, source scope and
currentness. An incomplete source bundle therefore retains its actual limitation
even when its numerical calculation succeeds.

Each product contract declares one aggregate proof/read budget. The general
default is 4 MiB. The following authored products admit larger finite closures:

| Product | Aggregate allowance | Included controlled scope |
| --- | --- | --- |
| `fns.1yur.regional` | 8 MiB | Reviewed Part I content, prepared view, CSV, canonical proof and verified bytes |
| `rosstat.kep2.monthly` | 16 MiB | Selected monthly content, prepared view and either CSV or XLSX profile |
| `cbr.industries.workbook` | 32 MiB | Selected native industry table and its source-evidence closure |

Member counts, proof bytes, scans and durable-owner quotas are independent
bounds. The default `ProductLimits.max_members` is 1,000. A declaration within
that count still needs enough proof/read capacity for its exact members and
accepted ancestry. Qualification can therefore return a bounded
incomplete/unknown result before the member-count ceiling is reached. The
caller should inspect the resolved limits and the actual qualification result
before preparing a publication; each authored allowance describes its specific
product scope.

Read requests carry their own explicit bounds. A smaller consumer budget may
return incomplete/unknown for an otherwise valid edition. Use the resolved
`requirements.limits.max_proof_bytes` when that declared product scope is the
intended consumer allowance. The immutable edition and publication history retain
their original facts when a bounded read cannot establish a complete answer.

Publication emits committed `product.published`, `product.replaced` and
`product.withdrawn` facts. Delivery registration and outcomes emit their own
compact facts with exact product, slot, edition, action and delivery coordinates.
Existing notification selectors can match these committed facts. Outbox deduplication
uses the source fact identity, and a failed or uncertain message send leaves
publication and delivery truth intact. Notification-origin events remain excluded
from recursive generic monitoring unless explicitly admitted by its policy.

## 9. Caller migration

| Earlier caller intent | Current contract |
| --- | --- |
| `operation.product.publish` for render-and-save | `operation.product.retain` |
| `operation.archive.publish` for pack-and-save | `operation.archive.retain` |
| Release assembly from physical references | Exact bindings plus independent `ProductRequirements`, then `operation.product.build` |
| Release publication as a JSON path write | Canonical `release.publish`; use `release.materialize_manifest` for an explicit JSON export |
| Product formation inferred from a destination | Explicit `formation="retain"` or `formation="managed"` |
| `rosstat.kep2.monthly.xlsx` as a product target | `rosstat.kep2.monthly` plus the XLSX representation profile |

The removed action and product identifiers have no compatibility aliases. Old
prepared plans and persistent formats require the explicit current-format cutover
described by [persistent operation and verified recovery](persistent-operating-profile.md).
Historical qualification evidence retains its original identifiers and dates.

Related: [effect recovery](effect-recovery-and-stage-events.md),
[State & Evidence queries](state-evidence-queries.md),
[notifications](action-notifications.md), and
[selective processing](selective-processing-and-restart.md).
