# Reusing a portable value in another profile

**A matching value can start a new analysis. Only the original history can settle an earlier write.** If the question is whether a delivery reached someone, [start with its original receipt](02-Current-retained-result-checks.md#6-did-the-named-file-reach-its-destination).

This guide covers the Python commands in Stratbox 26.1229.1437. It assumes permission to use the value, a trusted record of what was sent and a separately authorized receiving profile. Opening a profile and invoking a command can write local state.

## Contents

1. Choose between continuing work and accepting a new input.
2. Locate a refusal during profile opening.
3. Identify the exported value and its evidence.
4. Check whether the representation fits.
5. Read a detached value and compare it with the original.
6. Resolve an outstanding write.

## 1. Which work should continue?

| What you need | Start here | Evidence to keep |
| --- | --- | --- |
| Resume the original session's work after a restart | [Check the original profile](03-Current-local-profile-recovery.md#1-can-i-reopen-the-existing-profile) | Original locations, stream, retained history, committed results and outstanding actions. The new session has its own lifetime. |
| Inspect a backup | [Validate the package](03-Current-local-profile-recovery.md#3-how-do-i-check-a-backup-without-moving-the-writer) | Trusted package identity and saved position. Validation leaves the writer in place. |
| Move the journal writer | [Check the transfer prerequisites](03-Current-local-profile-recovery.md#5-what-changes-if-i-transfer-the-writer) | Surviving owners, later records and exclusion of the old writer. Restoring to a spare directory can close that writer. |
| Use an already exported value elsewhere | Continue below | Exact input, original comparison evidence and a separate accepted use in the receiving stream. |

If a transfer may have started, [check both directories](03-Current-local-profile-recovery.md#6-which-directory-can-i-use-after-an-interruption) before opening either. An identical value cannot identify the current writer.

## 2. What did the failed opening change?

Preserve the paths, diagnostic and any record of their previous contents. Inspect the profile, artifacts and datasets separately. Avoid opening an uncertain location as a test.

- A foreign directory owner or storage epoch can give `storage.schema_incompatible`. This version checks epoch 4. A marker also has to match its owner and supported features. A journal may require installed decoders before the profile check.
- An unmarked profile with old content can fail before the artifact root is created. An absent or empty directory can instead acquire a new marker. A lone profile lock is ignored for this content check. Lock ownership still matters.
- The artifact root and source index precede the journal opening. Effects and notifications precede dataset binding. A refusal at a foreign dataset directory can therefore leave a new profile marker, index and journal elsewhere.
- A missing or empty database with a remaining write-ahead log, shared memory file or rollback journal can be refused. Preserve the related files together. Relabeling an owner or removing a side file loses evidence about its history.

A readable export may be used separately when the old profile remains unavailable. Without such an export, keep the original for a compatible reader and establish what can still be recovered. An empty replacement cannot certify the old contents.

## 3. What did the sender keep?

For a value admitted to `command.value.encode`, the `representation` output carries the encoded bytes and a descriptor with `value_identity`. Preserve the exact bytes, their length and byte identity, and the typed fingerprint from that descriptor in a trusted comparison record. Record which original value and accepted use they describe. Keep any relevant scope, source issue, units, coverage and permitted purpose. Retain the original effect record separately.

| What arrives | What the receiver can check |
| --- | --- |
| Encoded product with its original descriptor | The decoder compares the restored value with the descriptor's expected fingerprint. Bind the product to the intended export independently. |
| Only the exported bytes | A new material wrapper identifies the bytes it holds. The outer descriptor is gone. Check the trusted prior byte identity and the restored typed value separately. |
| A retained reference | [Check its original binding](02-Current-retained-result-checks.md#2-why-do-the-retention-flags-differ) and obtain the intended representation through the correct provider. A similar path elsewhere is insufficient. |

Suppose the intended value is 7. A valid encoding of 8 with the original descriptor for 7 fails the identity comparison. Without the descriptor the encoding can describe 8 perfectly well. Calculating both expected and observed fingerprints from the received file would miss the substitution.

## 4. Will the representation fit?

Use the **encoded byte count**. Check any explicit parameters, settings and remaining operation budget. With no override the two command handlers use different ceilings.

| Command | Parameter | Default |
| --- | --- | ---: |
| `command.value.encode` | `max_bytes` | 268,435,456 bytes |
| `command.value.decode` | `max_materialized_bytes` | 33,554,432 bytes |

At 33,554,432 bytes the size comparison permits decoding. One byte more can fit the encoder and fail the default decoder with `material.materialization_limit`. Even a streamed input needs room for the complete representation here. In-memory bytes also count against the decoding budget. A smaller output budget can stop encoding first.

Check the reason for a refusal before changing an allowance. An explicit positive byte limit still leaves the operation's other limits in force. A size refusal alone says nothing about damage. Text, JSON syntax or nesting failures can give `codec.encoded_value_invalid`. Valid JSON must also describe a supported typed value.

## 5. Which value did the receiver accept?

The example assumes small, authorized `received_bytes` already in memory, a separate open `profile` and trusted expectations from section 3. Here `expected_bytes` is the sender's byte identity object and `expected_value` is its typed fingerprint. Confirm the receiving stream independently. Keep the original result open if it still supplies the input.

```python
from stratbox.shared.data.codecs.identity import exact_fingerprint
from stratbox.shared.data.materials.carriers import Material

item = Material(received_bytes, "application/json")
if item.identity != expected_bytes:
    raise ValueError("Unexpected representation")

with profile.box.invoke(
    "command.value.decode", inputs={"representation": item}
) as result:
    result.require()
    value = result.output("value")
    if exact_fingerprint(value) != expected_value:
        raise ValueError("Unexpected value")
    ref = result.accepted_use("value")
    print(ref.stream_id, ref.accepted_value_id)
    page = profile.box.evidence.qualifications(ref)
    print(page.knowledge_cut, len(page.claims), page.complete)
```

The check on the bytes precedes the call. The typed comparison follows it. A failure in the caller after a successful command can leave an accepted result in the receiving journal. Set it aside and investigate. The exception cannot roll back that acceptance.

The example inspects the first page. For an incomplete page continue with `profile.box.evidence.qualifications(ref, cursor=page.cursor)` using the same reference and limits. Inspect each claim and keep the returned position in history fixed. A failed page leaves the review open.

Compare the new reference and its qualifications against the intended use. A dataset can preserve the decimal 17.250, the original source information and the absence of region B. Its exact recovery still leaves B missing. A calculation that requires all regions must wait for adequate coverage or use a separately justified scope.

## 6. Was the earlier write completed?

Consider two histories. In one, a file was delivered and the reply was lost. In the other, the process stopped before the write. Both recipients of the same exported input can see the same value and no entry for the old action in their own ledgers.

Keep the earlier outcome unresolved until evidence for the original destination, intent and attempt settles it. Check the original owner before any repeat. A new accepted ID identifies a possible input to new work. It grants no permission to repeat a delivery, publish an edition or take over a journal.
