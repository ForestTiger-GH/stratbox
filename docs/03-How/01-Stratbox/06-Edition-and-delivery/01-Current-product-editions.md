# Product editions in the current Python library

**A successful build gives you an edition. To find the current edition, read the slot.** Publication changes that slot. It can leave every file at a recipient's desk untouched.

This guide covers the Python SDK in Stratbox 26.1229.1437. It describes the local implementation and uses invented values. It assumes an open, authorised `LocalProfile` called `local` with the intended catalogue, evidence store and file provider. Use `box = local.box`. If a transfer may have begun, [identify the writer first](../07-Monitoring-and-recovery/03-Current-local-profile-recovery.md#6-which-directory-can-i-use-after-an-interruption).

For a correction to an accepted dataset, [check the scientific result separately](../05-Execution-and-evidence/10-Current-result-replacement.md).

If you lost the publication reply, start with [the transition ID](#4-did-the-publication-commit). For an existing file request, start with [the delivery ID](02-Current-product-delivery.md#1-what-was-recorded).

## Contents

1. Decide whether you need an edition and choose its obligations.
2. Build one local table and inspect what was accepted.
3. Publish, replace or withdraw an edition.
4. Recover the answer to a publication request.
5. Check history, suitability and retained files separately.
6. Choose between a new representation, a repair and a correction.

## 1. Which product do I need?

For display, use `command.view.prepare` and `command.product.render`. For one retained representation or archive use `operation.product.retain` or `operation.archive.retain`. Check the assessment, retained reference and physical receipt. An optional `named_destination` adds a file request. If you also need an independently specified set of members, a stable edition reference or a history of replacements, use the managed route below.

A **slot** is the place for one current edition of a product. The product ID, axes, logical period key, variant and slot policy identify it. A scope additionally specifies coverage and knowledge choices. A fixed-period scope needs its measurement window. Changing a destination path leaves these choices unchanged.

For an existing catalogue product, use the same snapshot throughout. For example, with the monthly product available, inspect its declaration before selecting data.

```python
box = local.box
snapshot = box.snapshot
product_id = "rosstat.kep2.monthly"
spec = box.products.definition(product_id, snapshot=snapshot)
for rule in spec.product_contract.member_rules:
    print(rule.role, rule.representation_profile_id)
```

Here the slot follows a rolling window and needs a `selection` axis. The alternatives are `content_csv` and `content_xlsx`. One qualifies for the representation minimum. The profile `rosstat.kep2.monthly.xlsx` belongs to this monthly product. If a reader specifically requires the workbook, include the XLSX profile in the required profiles before building.

With your selected `ProductScope`, call `box.products.requirements(scope, snapshot=snapshot)`. Use its slot-specific member keys. Keep the definition and snapshot identities. You can tighten policy and lower limits within this contract. A changed expected set or weaker requirements can fail when the library resolves the definition again. Rebuild a request after a catalogue change.

To find an ID, `box.products.page(query="monthly", offset=0, limit=20)` filters the ID without regard to case. Continue by offset in the same snapshot. The default page holds up to 100 entries and the maximum is 200. `list` returns just the entries of one page. Use `describe` for a bounded description.

## 2. Build one selected table

The next two blocks belong together. Use a separate working profile for the example. The second block **accepts data and writes retained material**. Neither block requests publication. Here the analyst defines a local table of two balances, one required CSV file and a fixed selection. The table covers only the supplied rows.

```python
from datetime import datetime, timezone
from decimal import Decimal
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.expectations import MemberKey
from stratbox.shared.data.product_lifecycle import (
    ProductContract, ProductMemberRule, ProductPublicationPolicy,
    ProductScope, RepresentationProfile,
)
from stratbox.shared.data.qualifications import ScopeRef

box = local.box
name = "adhoc:example.selected-table"
csv = RepresentationProfile(
    "example.table.csv", "csv", "text/csv",
    "stratbox.core.commands.products:product_render",
)
rule = ProductMemberRule(
    MemberKey("product_content", name, (("role", "table"),)),
    "table", ("data.source_dataset",), completeness="selected_scope",
    representation_profile_id=csv.profile_id,
)
contract = ProductContract(
    name, "1", "fixed_scope", (rule,), (csv,),
    ProductPublicationPolicy(require_current=False, required_profiles=(csv.profile_id,)),
    required_roles=("table",),
)
scope = ProductScope(
    name, "fixed_scope", (), "selected", ScopeRef("source", "example.local"),
    knowledge_policy="pinned", evaluated_at=datetime.now(timezone.utc),
)
requirements = contract.requirements(scope, box.snapshot.identity)
table = SourceDataset("example.local", (
    {"period": "2026-10", "metric": "balance", "value": Decimal("12.50")},
    {"period": "2026-11", "metric": "balance", "value": Decimal("13.25")},
), assessment=Assessment("complete"))
```

The `adhoc:` declaration travels with the requirements. The catalogue still controls the admitted types, producers, targets, rules and renderers. Only the single table in this example uses the only key. In a larger product choose by the intended role.

```python
def check(result):
    if result.outcome != "succeeded":
        raise RuntimeError(result.outcome, [d.code for d in result.diagnostics])

before = box.products.current(requirements.slot)
with box.invoke("command.observations.validate", inputs={"dataset": table}) as result:
    check(result)
    content_ref = result.accepted_use("dataset")

with box.invoke("operation.product.member", inputs={
    "dataset": box.evidence.bind(content_ref),
    "key": requirements.member_rules[0].key,
    "profile": csv,
    "destination": "retained",
}) as result:
    check(result)
    member = result.output("member")

with box.invoke("operation.product.build", inputs={
    "requirements": requirements, "members": (member,),
}) as result:
    check(result)
    edition_ref = result.accepted_use("edition")
    edition = result.output("edition")

print(edition.manifest.coverage.status, edition.qualification.outcome)
print(box.products.current(requirements.slot) == before)
```

For these rows expect `complete` and `pass` on a successful ordinary build. The last comparison should be true in a quiet profile. Retain the stream and `edition_ref`. It identifies the accepted occurrence. `edition` contains its immutable body. Two equal byte sequences can have different accepted histories.

### Why can a complete manifest fail qualification?

For an existing retained representation, use `command.product.bind` with the bound content, bound representation, immutable reference, resolved key and profile. Binding requires the exact accepted content and representation, the connection between them, the declared profile, the original retention evidence and the bytes. A renderer may use the content directly or its immediate prepared view. A related source further upstream is insufficient. For a preserved original, the same accepted material reference can fill both positions under an admitted originals profile. That establishes preservation only.

The build runs `command.release.assemble`, `command.product.qualify` and `command.product.seal`. Assembly compares the keys with the independent expectation. Qualification also checks each included member.

An omitted optional member can leave coverage complete. An included member with the wrong producer, unsupported assumptions, wrong period, missing required sheet or invalid representation can fail the build. Cross-member rules can require the same accepted content across several files. An unsatisfied alternative minimum or a missing hard requirement defeats a permissive partial policy. An open observation cannot prove closure. Empty input needs explicit permission and must still satisfy the other checks. A partial replacement needs its own permission.

Sealing requires the matching accepted candidate and eligible assessment. Inspect diagnostics, coverage and findings when available. Resolve a conflict or incomplete scan before relying on the edition. For conditional acceptance, retain the exact assumptions and check that the next use permits them.

By default the declaration allows 1,000 members, 10,000 scans and 4 MiB of proof reads. These limits apply independently of the general 64 MiB byte allowance. Check the actual `requirements.limits`.

| Product | Proof allowance | Scope to check |
| --- | ---: | --- |
| `fns.1yur.regional` | 8 MiB | Reviewed Part I, with its remaining coverage limits |
| `rosstat.kep2.monthly` | 16 MiB | Selected monthly indicators with the applicable representation |
| `cbr.industries.workbook` | 32 MiB | Selected measures with source or derivation evidence |
| `cbr.industries.issue_workbook` | 64 MiB | Presentation of one source issue |
| `regional_mart` under the pilot profile | 64 MiB | Monthly, quarterly and annual workbooks plus the index, all four required |

For `scenario.analysis.prepare`, choose `formation="analysis"`, `"retain"` or `"managed"` explicitly. Retaining requires a dataset result. Managed formation takes build inputs and rejects an additional calculation. In `cascade.analysis.release`, a failed branch can leave an item out of the collected results. Build still checks the original obligations before publication.

## 3. Publish, replace or withdraw

Read `box.products.current(slot)` immediately before preparing a change. The returned token binds the stream, slot, generation, current edition and most recent transition. Examine all five. A generation counts changes to this slot. A journal sequence orders facts across the stream.

For a **new initial publication** after section 2, review the edition and use a fresh transition ID. Preparation gives you the exact request to keep before committing.

```python
from uuid import uuid4

token = box.products.current(requirements.slot)
if token.current is not None:
    raise RuntimeError("Review the existing edition before replacement")
transition_id = "publish-" + uuid4().hex
with box.invoke("command.release.prepare", inputs={
    "edition": box.evidence.bind(edition_ref),
    "expected_token": token,
    "operation": "publish",
    "transition_id": transition_id,
    "reason": "Release the two selected monthly balances",
    "evaluated_at": datetime.now(timezone.utc),
}) as result:
    check(result)
    intent = result.output("intent")
```

Record the ID, original request, exact edition and stream in your working record. Review the expected token. **The following call requests a change to publication.** Keep both replies. If it fails or the reply is lost, go to section 4 before any fresh request.

```python
with box.invoke("command.release.publish", inputs={"intent": intent}) as result:
    check(result)
    publication = result.output("publication")
    effect = result.output("receipt")

print(publication.sequence, publication.current.generation, effect.status)
print(publication.current.current == edition_ref)
```

`publication.current` is the token after that change. Its `current` field identifies the edition. For a combined prepare and publish use `operation.release.publish` with the preparation inputs except `operation`. The two-step form makes the complete request available before the mutation.

For replacement, prepare the **new** accepted edition with `operation="replace"` and `predecessor=token.current`, then use `command.release.replace`. For withdrawal, specify the edition to withdraw, select `operation="withdraw"`, omit the predecessor and use `command.release.withdraw`. Each new change needs its own ID, time, reason and newly observed token. Publication and replacement recheck eligibility. A version once published cannot be issued again as a fresh publication of that occurrence.

| Step in one slot | Generation | Current | What changed |
| --- | ---: | --- | --- |
| Start | 0 | Empty | No recorded transition |
| Publish A | 1 | A | A becomes current |
| Replace A with B | 2 | B | A remains in history |
| Withdraw A | 3 | B | A is withdrawn and the token for B changes |
| Withdraw B | 4 | Empty | The earlier A stays withdrawn |

After the third change a new request using generation 2 is stale even though it names B. At the end, the original empty token is also stale. Withdrawing B does not delete copies delivered earlier.

## 4. Did the publication commit?

For a lost reply use the original `transition_id` and the correct open profile. These are inspection calls.

```python
detail = box.products.transition_detail(transition_id)
if detail is not None:
    original = detail["intent"]
    committed = detail["receipt"]
    print(original.operation, original.reason, original.evaluated_at)
    print(committed.sequence, committed.current.generation)
    print(box.products.current(original.slot))
```

Check the body against the saved request and preserve `detail["proof_ref"]`. With the original typed request you can also use `box.products.transition(intent)`. A matching transition establishes the historical change even if another edition has since replaced it. Reusing the ID with a changed reason or a freshly generated evaluation time conflicts. A missing result calls for checking stream, ID and recovery history. A read error leaves the question open.

**Settlement can update the effect record.** If authorised, invoke `command.release.reconcile` with `inputs={"intent": intent}` using the original request. Check the run and its `resolution`. The outputs `publication` and `receipt` are optional.

| Observation | Conclusion |
| --- | --- |
| Canonical change and matching confirmed effect receipt | The change and its acknowledgement are both evidenced. |
| Canonical change, no effect entry | Resolution can be `confirmed` with a publication and no effect receipt. The change is evidenced. Report the missing entry separately. |
| Neither record found | The no-entry branch returns `not_observed`. Check the selected owners before deciding what happened. |
| An existing effect remains unsettled | Keep its identity and status. Reconciliation starts no second publication. |

After a writer transfer check which effect history survived. A journal can include a later transition than the backup. For a cross-check, require the matching effect for that exact stream and intent, operation, expected token and slot. A recorded unknown differs from an absent entry. A confirmed effect must contain the same publication receipt. If the evidence differs, preserve the discrepancy for the profile operator. A successful transfer alone cannot demonstrate that entire comparison for later transitions.

### What if the example printed no summary?

The selected-table example in `product_lifecycle.py` creates its own ID and prints only after the whole request returns. A failure during the optional change to JSON can leave a published edition and a delivered CSV. **Repeating the example can replace the current publication.** Recover the earlier record first.

1. In the original profile use [the slot history](#5-is-that-edition-usable-now) at one cut. For each possible event inspect `event.transition_id`, `event.edition` and the transition detail above. Match the intent, generation, evaluation time and exact edition to surviving evidence. The latest slot alone can point to a later request. If two candidates remain, keep both unresolved.
2. In this example the delivery ID has the same text as the transition ID. Check [the separate delivery record](02-Current-product-delivery.md#1-what-was-recorded) and match the edition. For a known file, look for the ID in `deliveries/<id>/table.csv`. A directory name is a clue. Check the file against the accepted member, and the marker `complete.json` against the recorded delivery.
3. For the optional new format, check [the content and representation](#new-format) separately. A new JSON edition with the same accepted table leaves the CSV publication in place. The example makes no second publication or named JSON delivery request.

The original request may also have stopped before publication. If the history has no matching event, inspect any accepted edition and the available run evidence. Report which steps remain unknown.

## 5. Is that edition usable now?

If an older edition contains native values, keep its admitted readers. A SORS or industry dataset can require a particular codec ID, schema and declaration identity, including a codec first used after the backup. A changed or missing declaration can block a read or restore. Even a matching declaration cannot demonstrate that two implementations of the decoder behave identically.

For a bounded history, start at the beginning and keep the query unchanged. This example reads two transitions per page.

```python
slot = requirements.slot
cut = box.evidence.knowledge_cut()
page = box.products.history(slot=slot, cut=cut, limit=2)
while True:
    for event in page.records:
        print(event.sequence, event.operation, event.current.generation)
    if page.cursor is None:
        break
    page = box.products.history(
        slot=slot, cut=page.knowledge_cut, limit=2, cursor=page.cursor,
    )
```

For the four changes above expect generations 1 and 2, then 3 and 4 if each pair fits the read limits. Only the last page has `complete=True`. Keep the earlier pages. Use `current(slot, cut=cut)` on `box.products` for the pointer at that cut. Use `editions` and `deliveries` for their own histories.

For the accepted edition in section 2, request a decision for a specified use. The check below uses the latest policy and a fresh cut.

```python
from stratbox.shared.data.product_lifecycle import (
    ProductAvailabilityRequest, ProductUseRequest,
)

now = datetime.now(timezone.utc)
use = box.products.currentness(ProductUseRequest(
    edition_ref, ScopeRef("product", requirements.slot.identity),
    box.evidence.knowledge_cut(), now, purpose="current", policy="latest",
))
print(use.publication_status, use.qualification_status, use.currentness.status)
print(use.complete, use.usable, use.reasons)
for item in box.products.availability(ProductAvailabilityRequest(edition_ref, now)):
    print(item.status, item.expected_identity, item.observed_identity)
```

A pinned selection used for the build may fail a stricter later request. The scope can also be the manifest's coverage scope. Declare only permitted assumptions. For current use, delivery or correction the requested edition must be current. For historical use a current, earlier published or superseded edition can qualify. A withdrawn edition fails that test. The knowledge policy still applies. Under `latest` the underlying evidence must be current.

A current pointer can coexist with a dispute or missing bytes. `complete=True` and `usable=False` can be a conclusive refusal. Known missing or changed files differ from denied, unavailable or unknown observations. With `require_available=False` the joint check skips the files. A historical knowledge cut cannot recreate their earlier physical state.

The joint check defaults to 4 MiB and 10,000 scans. Some exhausted reads yield incomplete evidence. Standalone availability defaults to 64 MiB and 1,000 scans and can raise a limit error. It checks retained representations, separately from delivered paths. If you have authority for a larger read, compare the chosen allowance with `requirements.limits.max_proof_bytes`.

For compact metadata, `box.products.edition(edition_ref)` defaults to 1 MiB. For the body, `value` defaults to 4 MiB. For `manifest`, distinguish `max_read_bytes` for the underlying body from `max_bytes` for display, initially 4 MiB and 64 KiB. In `box.describe_product(value)` check both `source_complete` and `view_truncated`. A full display of one partial source still leaves a partial source.

## 6. Which part needs to change?

The request and goal types in this section come from `stratbox.shared.data.product_lifecycle`. For a retained member, try the inspection below before requesting new work.

```python
from stratbox.shared.data.product_lifecycle import ProductProcessingGoal

goal = ProductProcessingGoal(requirements, (member,), edition=edition_ref)
assessment = box.products.processing(goal, evaluated_at=datetime.now(timezone.utc))
for decision in assessment.decisions:
    print(decision.status, decision.action_id, decision.prerequisites)
```

### New format

Supply the revised requirements, previous member and edition. Changing CSV to JSON changes the profile identity even if the profile ID is reused. Where the accepted table remains valid, expect one decision to prepare a view, render, retain and bind, then another to assemble, qualify and seal.

In `box.prepare_processing(assessment, requests)`, bind the rendered representation and retained reference to the member using `step_inputs`. Supply that member to assembly using `decision_inputs`. Bind the accepted candidate and its assessment to sealing. Running the plan writes a new representation and edition. Verify the same content reference, different bytes and unchanged publication token.

### Damaged retained bytes

If the exact edition still qualifies apart from the physical loss, the plan can select `command.artifact.commit` from the exact representation and reuse the edition. Review the location and supply a deliberate `repair_id` before executing. Check the new physical receipt and original expected bytes. The earlier edition keeps its original binding. An inaccessible provider or insufficient evidence calls for further inspection.

[Restore one missing object from exact bytes](../07-Monitoring-and-recovery/04-Current-file-repair.md#4-restore-a-confirmed-object-from-exact-bytes) if the original profile still owns the file operation.

### Revised measurements or methods

Use `box.products.impact(request)` with a `ProductImpactRequest`. Check `complete` even if the graph cursor is empty. The edition lookup can exhaust its remaining allowance.

Give `ProductCorrectionRequest` the affected edition references, reason, evidence reference and knowledge cut. Inspect `box.products.plan_correction(request)` for work, tokens, reasons, completeness and any `next_offset`. The offset counts completed targets. Check the original list for omissions. No correction has run. Recalculate and qualify before replacement, or request an explicit withdrawal if that is the decision. Delivering a correction requires a separate request.

## Related reading

- [Check the files sent for this edition](02-Current-product-delivery.md).
- [Inspect an earlier retained result](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md).
- [Verify a transfer and the surviving history](../07-Monitoring-and-recovery/03-Current-local-profile-recovery.md).
- [Trace a publication notice](../07-Monitoring-and-recovery/01-Current-publication-notices.md).
