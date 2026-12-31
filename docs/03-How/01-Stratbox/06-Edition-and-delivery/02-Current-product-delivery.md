# Product delivery in the current Python library

**To check an earlier delivery, read `box.products.delivery(delivery_id)`. Calling `command.delivery.aggregate` can write the completion marker.** Even a confirmed delivery can leave an optional file missing.

This guide covers the Python SDK and local file provider in Stratbox 26.1229.1437. It assumes the intended open profile, `box = local.box`, and permission to inspect the request. The examples describe the implementation. For a profile that may have moved, [check the writer and surviving history](../07-Monitoring-and-recovery/03-Current-local-profile-recovery.md#6-which-directory-can-i-use-after-an-interruption) before opening it.

## Contents

1. Investigate an earlier delivery by ID.
2. Select the files and destinations the recipient requires.
3. Prepare and run a delivery of one table.
4. Interpret the receipt and completion marker.
5. Resolve a lost reply or an interrupted delivery.
6. Deliver a correction or a historical copy.

## 1. What was recorded?

First identify the operation. In an analytical run `command.artifact.materialize` can also record a `delivery_id`. For that route use the [named copy and its effect ID](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#6-did-the-named-file-reach-its-destination). The grouped `operation.delivery.deliver` uses an edition and the product delivery record below.

Start with the exact delivery ID in the original journal stream. The inspection performs no delivery.

```python
box = local.box
record = box.products.delivery(delivery_id)
if record is None:
    print("No registration found in this profile")
else:
    request = record.delivery_intent
    print(request.edition, request.purpose, record.created_sequence)
    if record.receipt is None:
        print("Registered without a recorded aggregate")
    else:
        receipt = record.receipt
        print(record.outcome_sequence, receipt.outcome, receipt.marker_effect_id)
        for item in receipt.members:
            print(item.key, item.status, item.effect_id, item.reason)
```

Check the exact edition, delivery identity and expected destinations against the original request. If the read exceeds its default 4 MiB allowance, review `max_bytes` before retrying the read. A failed read gives no absence evidence.

| What you found | What to do next |
| --- | --- |
| No registration | Check profile, stream, ID and recovery cut. A different or earlier store can lack the original evidence. |
| A registration without an aggregate | Preserve the intent. Check for individual effects before deciding whether work remains. |
| A receipt | Read the latest recorded outcome and each member. Use section 4 even if the run reported success. |
| Only the edition reference | Use `box.products.deliveries(edition=edition_ref)`. Continue with the same cut, filters, limits and returned cursor until exhausted. Compare the candidate intents. |

A member's `receipt_ref` can be empty even on success. Use its effect ID and the original evidence owner. With an authorised local profile, `local.providers["effect_state"].get(effect_id)` reads an identified effect. For a member of the exact request, `request.member_effect_id(member)` gives the lookup ID. Match the destination, provider scope, operation, retained source and byte identity. A missing entry after recovery may reflect which history survived.

## 2. Which files does the reader need?

An edition defines what was built. A delivery defines which files should go where. Write down the recipient's needs before choosing the members. The request uses a closed `ExpectationSet` from `stratbox.shared.data.expectations` for this delivery. Supply a nonempty collection with one `DeliveryMember` per declared key, **including all optional keys and every key in an alternative group**. Each key must have its exact artifact in the edition. The minimum controls success later.

Take a monthly product for which one of CSV or XLSX suffices at build. The reader needs XLSX.

| Available in the edition | Declared for delivery | Consequence |
| --- | --- | --- |
| CSV | Both formats with a minimum of one | The XLSX artifact is missing. This delivery cannot be formed from the edition. |
| CSV | CSV required | The copy can succeed while the reader still lacks the workbook. |
| CSV and XLSX | CSV required, XLSX optional | A confirmed delivery may contain an XLSX rejection. |
| CSV and XLSX | XLSX required, alone | Confirmation now requires the workbook at its declared destination. |

Keep a separate delivery expectation when its membership differs from the build. For a single required workbook, use the resolved workbook key in `required=(workbook_key,)`, the edition slot identity as `scope`, an independent `basis_identity` for this request and `closed=True`. Keep the original edition manifest intact.

Select a namespace and distinct destinations beneath it. The local provider checks normalised locations, rejects overlapping targets and protects retained material and provider records. Use the actual provider scope for each path. Include the marker in the layout and total byte allowance. The intent defaults to 64 MiB.

- With `create_only`, omit prior byte identities. Matching existing bytes can satisfy the condition. A different existing file is protected. Confirmation establishes the requested bytes under this check, even if they were already present.
- With `replace_if_matches`, give **every** member an `expected_identity` for the authorised prior bytes. The local writer checks the file and conditions replacement on its observed revision under the directory guard. Preserve a mismatch for review.
- A requested marker needs both its own path and provider scope. Choose a fresh path. Its writer uses `create_only` even for a correction that replaces files.

## 3. Prepare and run one delivery

The example uses a current edition consisting of one required CSV file. You need the accepted `edition_ref`, the local profile and the original one-table agreement. See [building and publishing a selected table](01-Current-product-editions.md#2-build-one-selected-table). Reuse its expectation here only because the recipient independently requires that same table. A new delivery uses a fresh ID. For an existing request return to section 1.

```python
from datetime import datetime, timezone
from uuid import uuid4
from stratbox.core.materials.references import provider_scope
from stratbox.shared.data.product_lifecycle import DeliveryIntent, DeliveryMember

box = local.box
store = local.providers["filestore"]
edition = box.products.value(edition_ref)
requirements = edition.manifest.requirements
member, = edition.manifest.members
token = box.products.current(edition.slot)
if token.current != edition_ref or member.artifact is None:
    raise RuntimeError("Review the current edition and retained file")
if (requirements.expectation.required != (member.key,) or
        requirements.expectation.optional or requirements.expectation.alternatives):
    raise RuntimeError("Check the original one-table agreement")

delivery_id = "table-" + uuid4().hex
path = f"deliveries/{delivery_id}/table.csv"
marker = f"deliveries/{delivery_id}/complete.json"
intent = DeliveryIntent(
    delivery_id, edition_ref, requirements.expectation,
    (DeliveryMember(member.key, member.artifact, path, provider_scope(store, path)),),
    provider_scope(store, "deliveries"), "deliveries",
    marker_destination=marker, marker_provider_scope=provider_scope(store, marker),
    expected=token, evaluated_at=datetime.now(timezone.utc),
    knowledge_cut=box.evidence.knowledge_cut(),
)
plan = box.products.plan_delivery(intent)
```

The plan prepares `operation.delivery.deliver`. It performs no file write or delivery registration. Record the ID and intent before continuing. Use the evidence reader for the knowledge cut. The journal's `checkpoint()` answers a different question. A recorded cut does not reserve the current slot.

**Running this plan registers the delivery and can write files.** Review the scope, destinations and existing material first. Check the run outcome and the delivery outcome separately.

```python
with box.run(plan) as result:
    print(result.outcome, [d.code for d in result.diagnostics])
    if result.outcome == "succeeded":
        print(result.output("delivery").outcome)

record = box.products.delivery(delivery_id)
```

In a quiet profile, after confirmation, compare `store.inspect_file(path).identity` with `member.artifact.byte_identity` and the current token with the one observed before the run. The delivery itself leaves the slot unchanged. If the call was interrupted before the final read, use section 1.

### Why can a planning limit appear before the member limit?

The separate processing assessor accepts a `ProductProcessingGoal` with `stages=("delivery",)`, `edition=edition_ref`, `delivery=intent` and the matching requirements. It adds one preparation decision, one application per file and one aggregate decision. Its limit is 100 decisions. With no other work, 98 files use all 100. A 99th requires 101. This calculation concerns `box.products.processing` and only this count. The separately mapped delivery operation has its own bounds. Neither path waives proof, storage, output or provider limits.

## 4. What does confirmed mean?

Execution registers the immutable request before member writes. The mapped operation can work on several items at once. Read by key, independent of order. Aggregation compares the actual confirmed effects with the requested membership. Giving it an empty tuple of outcomes still allows it to find existing results. A supplied success that contradicts the evidence fails validation.

For an ordinary completed aggregation, apply the first matching rule.

| Condition | Receipt outcome |
| --- | --- |
| All required members and alternative minima confirmed, and the marker confirmed if requested | `confirmed` |
| Otherwise a member or marker remains uncertain | `unknown` |
| Otherwise at least one member is confirmed or `not_attempted` | `partial` |
| Remaining case | `rejected` |

A failure reading or recording evidence can prevent a new receipt altogether. A member reported as `not_attempted` has no corresponding effect in the evidence used by this check. Investigate a possible loss of that evidence before treating this as permission to send.

### Can a confirmed delivery leave a file missing?

Yes. Suppose the required table is confirmed and the optional chart is rejected. A confirmed marker can list both destinations under `requested_members`. That list describes the request. It includes the rejected chart. Its presence says nothing about whether the chart was copied. The same completion rule can take precedence over an unresolved optional member.

At the limit, consider a closed request with one optional file, no required key, no alternative minimum and no marker. Suppose the registered request reaches aggregation without a member attempt. The list still contains one outcome, yet the required set is empty. The membership and aggregate checks can therefore give `confirmed` with **zero confirmed files**. This follows from the checks. For any file you actually need, make the obligation explicit and inspect its own outcome.

To verify a recipient's current copy, check the exact provider, path and bytes again. To establish what a person used, identify the edition, units and files the person actually opened. A delivery receipt alone answers neither question.

## 5. What can I do after losing the reply?

**Read first.** Preserve the registration, previous receipt, original token, individual effects, diagnostics and known file observations. Check whether another writer or a recovery transfer is active. The following operations have different consequences.

| Operation | Possible change |
| --- | --- |
| `box.products.delivery(delivery_id)` | Inspection only |
| `command.delivery.prepare` | Durable registration, unlike preparing the plan |
| `command.delivery.apply` | Can start a new member copy or settle an existing effect |
| `command.delivery.reconcile` | Can settle an existing member effect without starting a copy |
| `command.delivery.aggregate` | Can record a new aggregate, reconcile the marker or write the first marker |

For an uncertain member, locate the exact `DeliveryMember` in `record.delivery_intent.members` by key. If authorised to settle it, invoke `command.delivery.reconcile` with that original intent and the member in inputs `intent` and `member`. Inspect the run and its `outcome` output. For a create-only copy an exact observation can establish the postcondition. For conditional replacement, finding matching bytes alone leaves open whether the required transition occurred.

If authorised to finish the delivery, invoke `command.delivery.aggregate` with `inputs={"intent": record.delivery_intent, "outcomes": ()}`. It reads effects again. Inspect the returned `delivery` and the recorded receipt. An already confirmed or rejected aggregate returns its recorded result. It cannot provide a new observation of every optional file.

- **Lost marker reply.** All member outcomes can be confirmed while the receipt is `unknown`. If the marker effect exists, aggregation can reconcile it without another copy. With no recorded marker effect, it can attempt the marker after fresh checks.
- **Withdrawal between writes.** Suppose both files are required. The first is confirmed, then the edition is withdrawn before the next attempt. The stale current token prevents a new second copy. Aggregation can preserve the first, show the second as `not_attempted` and report `partial` without a marker.
- **Withdrawal after a write.** If the member was already attempted, its reply can be recovered after withdrawal. With one required member and no marker, the aggregate can then be confirmed while the slot is empty.

After recovery verify that the original registration, each relevant recorded outcome and its supporting effects agree. Check the marker effect separately. If the effect history ends earlier than the journal or contradicts the recorded result, preserve the discrepancy. A new ID cannot reconstruct the missing evidence.

## 6. Corrections and historical copies

For a current delivery the exact observed token must still designate the chosen edition at the check for a new write. Withdrawing an older edition can change that token while leaving the same edition current.

For `purpose="correction"`, use the current replacement, a fresh delivery ID and `prior_delivery_id` for a different edition in the same slot. Check what the prior delivery actually achieved. The link can identify a registration alone. Choose fresh paths for a separate copy or use the conditional policy for authorised replacement. Keep the earlier receipt and use a separate marker.

For `purpose="historical"`, the delivery check uses pinned evidence. It does not impose the current-pointer or withdrawal test of a current send. Before making a copy, check the permitted use separately. A withdrawn edition fails the SDK's historical suitability check even if the physical route can read it. Stop if authority for the intended use is missing.

To write a JSON copy of the manifest alone, `command.release.materialize_manifest` takes the accepted edition reference and destination. For replacement give `policy="replace_if_matches"` in the parameters and `expected_destination` in the inputs. Verify its storage receipt and byte identity. This physical copy has no power to publish an edition or acknowledge delivery of its members.

## Related reading

- [Check the publication and its history](01-Current-product-editions.md#4-did-the-publication-commit).
- [Assess the edition for a specific use](01-Current-product-editions.md#5-is-that-edition-usable-now).
- [Check one named file after losing a reply](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md#6-did-the-named-file-reach-its-destination).
- [Read evidence after a profile transfer](../07-Monitoring-and-recovery/03-Current-local-profile-recovery.md).
