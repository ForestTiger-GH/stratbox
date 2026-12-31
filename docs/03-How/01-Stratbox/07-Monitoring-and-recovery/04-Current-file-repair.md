# Repairing a missing file in a local profile

**A lost reply and a lost file call for different actions.** Find the original receipt first. If it is still uncertain, repeating an immutable write can create the file. If it is already confirmed and the file disappeared later, the same request can fail without restoring anything.

This guide covers Stratbox 26.1229.1437 with the original local file store and effect ledger. Use an authorised, open `LocalProfile` named `profile`. The examples are separate decisions. Stop at the first one that answers your question. If a call raises or a check fails, keep the request and all available IDs and diagnostics. Inspect the ledger again before any further action.

## Contents

1. Identify the original file operation.
2. Check what survives.
3. Recover an uncertain retention.
4. Restore a confirmed object from exact bytes.
5. Make a new copy under an ordinary name.
6. Check a second loss or a refusal.

## 1. Identify the original file operation

| What you have | Where to start |
| --- | --- |
| A retained reference | Use its `effect_id`. The location usually ends with the digest of the bytes. |
| A receipt for one named copy | Use that receipt's `effect_id`. The retention of the source has a different identity. |
| A run ID | [Look for effect events in the journal](../05-Execution-and-evidence/03-Current-execution-observations.md#4-how-far-back-should-i-read). An incomplete journal can miss a write. |
| A registered delivery with members | [Inspect the whole delivery by ID](../06-Edition-and-delivery/02-Current-product-delivery.md#1-what-was-recorded) before acting on one member. |
| A recovery package | [Check its inventory and repair procedure](03-Current-local-profile-recovery.md#4-can-i-recover-a-missing-file-from-this-package). It uses a separate ledger. |
| Only a filename | Recover the run or the original receipt first. Someone else may have used the name since then. |

If ownership has moved, [identify the writer](03-Current-local-profile-recovery.md#6-which-directory-can-i-use-after-an-interruption). A recovered effect ledger can answer questions about earlier writes while closed to new claims. Do not start a fresh profile to make the earlier receipt appear unnecessary.

With the exact `effect_id`, read the ledger. This makes no copy.

```python
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef, Material
from stratbox.shared.data.materials.effects import NamedEffectIntent

box = profile.box
ledger = profile.providers["effect_state"]
files = profile.providers["filestore"]
prior = ledger.get(effect_id)
if prior is None or prior.kind != "storage.write":
    raise ValueError("Check the original profile and storage effect ID")

intent = prior.intent
if isinstance(intent, ImmutableMaterialRef):
    target = intent.location
elif isinstance(intent, NamedEffectIntent) and intent.operation == "copy":
    target = intent.destination
else:
    raise ValueError("Use the procedure for the original operation")
print(prior.status, prior.claim_id, prior.revision, target, intent.identity)
```

Compare the recorded location, provider scope, expected bytes and operation with the original request. Check the policy and any expected old content for a named copy. A retained reference describes an object. A named copy describes what should be found at a particular name. Save the original ID, request, status, claim and revision before proceeding.

## 2. Check what survives

For an authorised local read, compare `files.inspect_file(target).identity` with `intent.identity`. This reads the file. A missing file, a denied read and an interrupted read need different investigations. A difference at a content address calls for investigation of that store. **Leave the conflicting bytes in place.** For an ordinary name, establish whether a later writer owns the change.

| Ledger answer | What it permits you to conclude |
| --- | --- |
| `confirmed` | The earlier obligation was confirmed. Establish availability today separately. |
| `unknown` | The operation may have taken effect. Check the original evidence before considering any further write. |
| `rejected` | Inspect the refusal. Repeating an eligible request can start a new attempt with a new claim. It is unsafe to use a repeat as a read. |
| Missing or inaccessible | The original outcome remains unproved. Check the evidence owner and stop here. |

**Reconciliation can change the ledger.** For a matching unknown or confirmed storage effect, an authorised check can use the following call. It looks up the recorded intent. It creates no missing file.

```python
if prior.status in {"unknown", "confirmed"}:
    with box.invoke(
        "command.artifact.reconcile", inputs={"effect": prior},
    ) as result:
        if result.outcome == "succeeded":
            check = result.output("assessment")
            print(check.status, check.complete, check.findings)
        else:
            print(result.outcome, result.diagnostic_codes)
    current = ledger.get(effect_id)
    if current is not None:
        print(current.status, current.claim_id, current.revision)
```

A successful call can return `indeterminate` with `storage.postcondition_unresolved`. Exact content in scope can settle the immutable case. A matching ordinary file can settle a create-only copy. For a conditional replacement the local provider records evidence separately after replacing the file. A lost answer between the two can leave the right bytes and an unknown effect. [Check the original transition](02-Current-retained-result-checks.md#resolve-an-uncertain-copy). A later writer placing the same bytes there cannot settle that question. Setting `retry_missing=True` requests an unsupported repair through this command.

## 3. Recover an uncertain retention

Suppose an interrupted commit had the directory `"objects"` and the complete material was the four bytes `b"160\n"`. The file location is that directory followed by the digest. For this example the original input had no extra metadata. For your own operation recover the recorded material, directory, request settings and any original repair ID. Pass the original directory. Passing the full object location would append the digest again.

```python
from pathlib import Path

exact = Material(b"160\n")
directory = "objects"
if not isinstance(intent, ImmutableMaterialRef) or exact.identity != intent.identity:
    raise ValueError("Recover the exact material for the retained object")
if str(Path(directory) / exact.identity.sha256) != target:
    raise ValueError("Check the original destination directory")
request = {"material": exact, "destination": directory}
```

**A repeat of `command.artifact.commit` can write.** If the original ordinary claim is still unknown and the object is missing, repeat only with authority to finish it. Use the same profile and directory, after checking that the recorded location matches this directory and digest. The preliminary read cannot lock the receipt for the subsequent call. For an interrupted repair use section 4 with the original repair ID instead.

```python
pending = ledger.get(effect_id)
if pending is None or pending.status != "unknown" or pending.claim_id != prior.claim_id:
    raise ValueError("Review the current receipt before repeating the request")

with box.invoke("command.artifact.commit", inputs=request) as result:
    print(result.outcome, result.diagnostic_codes)
    if result.outcome == "succeeded":
        receipt = result.output("receipt")
        print(receipt.status, receipt.effect_id == effect_id,
              receipt.claim_id == prior.claim_id)
```

With a matching local provider, readable original evidence and the exact material, this can complete the original claim. An existing matching object can suffice without creation. A mismatch or a read failure does not trigger the missing-file operation. Check the ledger again. Expect confirmation, the original effect and claim, and the expected bytes. A different ID means you have evidence about a different operation.

## 4. Restore a confirmed object from exact bytes

Use this route only after confirming a later loss of an **ordinary retained object**. Recover the exact input independently. A reference to the missing bytes cannot provide them. For the example in section 3 use the same `request` and the original ordinary effect ID. If this file belongs to an edition, [check whether physical repair suffices](../06-Edition-and-delivery/01-Current-product-editions.md#damaged-retained-bytes) before authorising it.

**This action can create content.** Choose and record one `repair_id` for the authorised repair before submitting it. Keep it stable if the answer is lost. The handler requires a nonempty string of at most 1,024 characters. It checks for a confirmed original at the same scope, location and identity. It can accept an already present matching file.

```python
original = ledger.get(effect_id)
if original is None or original.status != "confirmed" or original.intent != intent:
    raise ValueError("Check the original confirmed retention")

with box.invoke(
    "command.artifact.commit",
    inputs=request,
    parameters={"repair_id": repair_id},
) as result:
    print(result.outcome, result.diagnostic_codes)
    for effect in result.effects.values():
        print(effect.effect_id, effect.status)
    if result.outcome == "succeeded":
        repaired = result.output("receipt")
        restored = result.output("reference")
        print(repaired.status, repaired.effect_id, restored.location)
        print(restored.identity == intent.identity, restored.location == target)
        print(files.inspect_file(target).identity == intent.identity)
        print(ledger.get(effect_id) == original)
```

Record the repair receipt separately. Require confirmation and a **different effect ID** from the original, the intended location and bytes, and the unchanged original receipt. If a check fails, keep both IDs and the diagnostics. A new copy in another directory can have the same digest and still leave the first directory without the file.

## 5. Make a new copy under an ordinary name

Suppose an earlier copy to `"reports/balance.csv"` lost its reply. The name is now missing, the temporary input has expired and the recorded intent has a surviving retained ancestor. First follow sections 1 and 2 for the named effect. Keep its unresolved status if the evidence is insufficient. Verify the ancestor's own confirmed retention, scope and present bytes. If necessary, recover that object separately.

**A new delivery can create a file.** For a separately authorised create-only copy, record a fresh, stable `delivery_id`. If omitted, the ID defaults to the run ID. Use the retained reference **as the material**. Supplying it as `retained_ancestor` alongside an unavailable primary input gives the writer no fallback source.

```python
if not isinstance(intent, NamedEffectIntent) or intent.operation != "copy":
    raise ValueError("Find the original named copy")
source = intent.retained_ancestor
if not isinstance(source, ImmutableMaterialRef) or source.identity != intent.identity:
    raise ValueError("Find a surviving verified source")

with box.invoke(
    "command.artifact.materialize",
    inputs={"material": source, "destination": intent.destination},
    parameters={"policy": "create_only", "delivery_id": delivery_id},
) as result:
    print(result.outcome, result.diagnostic_codes)
    for effect in result.effects.values():
        print(effect.effect_id, effect.status)
    if result.outcome == "succeeded":
        copied = result.output("receipt")
        print(copied.status, copied.effect_id, copied.value.guarantee)
        print(files.inspect_file(intent.destination).identity == source.identity)
```

Check the new effect and the old one separately. A matching existing file can satisfy this request. A different existing file blocks creation. The new confirmation cannot identify the writer of the earlier copy.

### What if the destination must change?

Suppose a confirmed replacement changed A to B and someone subsequently restored A. Reusing the earlier confirmed request checks for B. It cannot change A a second time. If a second replacement is authorised, use a fresh delivery ID, `policy="replace_if_matches"` in the parameters and `expected_destination` in the inputs. Supply the approved old **ByteIdentity** for A. An observation of unexpected content is a reason to stop, even if a replacement would be technically possible.

The local writer checks the old identity and observes a revision. It compares that revision again under its directory lock before replacing. The lock coordinates participating writers. It cannot exclude every other editor. Check the actual receipt and the current destination again. Never pass an expected old identity with `create_only`.

## 6. Check a second loss or a refusal

| Observation | Next decision |
| --- | --- |
| The repair answer was lost | Look up its effect if available. To resume an authorised repair use the original exact inputs and the **same** repair ID. The repeat can still write if the repair was unsettled. |
| A confirmed repair later disappears | The same ID checks the earlier repair. Establish the new loss and use a new authorised repair ID against the confirmed original. |
| `storage.confirmed_repair_basis_required` | Check the original directory, scope, bytes and confirmation. A changed input can name a different original. |
| `storage.retained_postcondition_changed` or `storage.named_postcondition_changed` | A previous confirmation failed the present check. Preserve the earlier receipt and determine what changed. |
| The ledger refuses fresh work | Inspect `ledger.usage()` and [check profile capacity and authority](03-Current-local-profile-recovery.md#2-why-is-new-work-blocked). Reserved room for an answer need not cover a new claim. |

A restored file can make the original content readable again. It cannot correct the measurements or make a partial calculation complete. Two issues can share the same bytes. Retain the issue, method, assessment and original source evidence for the calculation you intend to use.

## Related reading

- [Check whether an earlier result fits a new request](02-Current-retained-result-checks.md#3-does-this-output-meet-the-new-request).
- [Recover a delivery with several members](../06-Edition-and-delivery/02-Current-product-delivery.md#5-what-can-i-do-after-losing-the-reply).
- [Check what a recovered writer may do](03-Current-local-profile-recovery.md#7-what-can-i-do-with-the-returned-owners).
