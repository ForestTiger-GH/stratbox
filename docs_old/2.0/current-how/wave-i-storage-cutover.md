# Historical Wave I storage cutover (0.28–0.29)

This page records the 0.28–0.29 transition. Its epoch-one owners and recovery v2
format are historical. **For the current runtime, follow the
[lifecycle storage cutover](data-lifecycle.md#7-storage-transition-and-qualification).**
The procedures below describe their named releases and cannot be used to admit
an old profile into the current runtime.

Stratbox 0.28 replaces the callable package, portable value schema, plan seal and
persisted execution metadata together. This is an explicit format cutover. Old
plans, caches and profile state have no compatibility decoder in the new runtime.
Original publication bytes and previously published user artifacts remain user
data; this release does not delete or rewrite them.

## 0.29 closure revision

Version 0.29 extends the in-process prepared scopes, their diagnostic contracts,
required-declaration evidence, selected catalog binding and stage metadata.
Re-prepare all requests with the new build and selected snapshot. The build gate,
catalog identity and plan seal reject a plan prepared by 0.28; recalculating a
content seal does not replace validation against the selected declarations.

This revision does not change the portable value envelope, semantic type field
sets, storage owner formats, effect receipt envelope or recovery package format
listed below. Those owners keep their existing epochs. A compatible 0.28 profile
therefore remains subject to the same admission and fencing checks; the earlier
format cutover procedure below applies to incompatible pre-0.28 state. Never
reset an existing effect or delivery ledger merely because the package version
changed.

New output facts carry the bound `data_stage`; replay uses only the recorded
stage. Historical facts without that field remain unclassified instead of
being reinterpreted with current catalog metadata. Preserved material can be
processed through a new admitted action when a current classified output is
required. This rule does not rewrite an existing recorded projection or erase
historical evidence.

## Format boundaries

| Boundary | Discriminator in 0.28–0.29 | Admission behavior in that release |
| --- | --- | --- |
| Portable shared value | `stratbox.value/2` with explicit semantic type tokens and type schema | Unknown type, schema or old envelopes fail before typed replay. |
| SORS scientific value | `stratbox.sors.value/2` | Explicit records and exact array payloads replace versionless class-name encoding. |
| Prepared plan | schema epoch `1`, `stratbox.plan.sha256/1` | Every final scope and nested template participates in the seal; changed/foreign plans fail admission. |
| Profile, journal and dataset owner directories | `schema.json`: `stratbox.storage/1`, owner name, epoch `1` | Existing unmarked nonempty directories and mismatched owners/epochs fail before owner writes. |
| Source-state, effect-state and notification SQLite owners | `PRAGMA user_version=1` plus one `stratbox_schema(owner, epoch)` record | Read-only admission checks the owner marker before write connections and initialization. |
| Recovery package | `stratbox.recovery.v2` | Package validation checks exact owner data, hashes and required schema files. |
| Effect checkpoint | `stratbox.effects.checkpoint.v2` | Exact receipt evidence and indexed ownership remain part of the checkpoint. |

The wire epochs distinguish technical formats. They do not create independently
released versions for actions, series, domains, scientific rules or command
specifications. The package release version and content identities remain the
public release/basis conventions.

## 1. Stop admission and settle the previous runtime

Use the previous installed core to stop new submissions and drain its existing
service. Wait for physical work to settle. A caller timeout, lost observer or
closed application window does not prove that an external write did not occur.
Inspect all outstanding effect receipts before creating a new operating profile.

Use the old runtime's supported recovery export while its own profile is still
openable. Keep the export and the exact old wheel/source revision together. A
0.28 runtime deliberately does not interpret that old export as a current
recovery package. Retain immutable originals, produced documents/datasets,
external acknowledgement evidence and useful audit/history exports separately
from rebuildable derived caches.

For an unknown effect, reconcile the actual external destination through the
old receipt's identity and expected state. Preserve the acknowledgement or the
remaining uncertainty. Starting a new profile must never be used as a reason to
repeat an old unknown delivery.

## 2. Preserve evidence and identify rebuildable state

| Keep as evidence/user data | Rebuild for the new runtime |
| --- | --- |
| Original downloaded/delivered bytes and their exact digests. | Prepared plans and their old fingerprints. |
| Published user artifacts, immutable retained originals and physical acknowledgements. | Old value cache entries and obsolete module-path encodings. |
| Old effect ledger, unknown receipts, old journal and source-state backup in their closed original profile. | Current source-state projections and notification subscriptions. |
| Exact old core and domain rule basis needed to read historical exports. | Any new plan, normalized intent and provider binding. |
| Explicit exports needed for business continuity and scientific audit. | New recovery packages produced by the current runtime. |

The cutover does not silently migrate a journal, rewrite a receipt, discard
unindexed external evidence or pretend that old effects were unseen. Review old
history with its corresponding installed core. Feed preserved originals or
explicitly exported scientific values into the new core as new, qualified inputs.
An in-process input identity by itself does not promise durable resumability.

## 3. Open a fresh, clearly selected profile

Install the current package and use a fresh profile directory. Select the actual
artifact and dataset providers explicitly. Preserved original material can be
read through its chosen provider and admitted again. Check target/source
agreement and selected scientific rules before rebuilding numerical products.

```python
from stratbox.sdk import LocalProfile

with LocalProfile(
    "/srv/stratbox/profile-028",
    artifact_root="/srv/stratbox/artifacts-028",
) as profile:
    catalog_page = profile.box.discover(kind="command", limit=20)
```

Do not copy new schema markers into an old directory or manually alter SQLite
`user_version` to bypass admission. Markers describe a verified format; they are
not a conversion operation. An incompatible opening leaves prior data intact.
A missing database accompanied by an old WAL/journal is also rejected.

## 4. Re-establish current evidence through ordinary actions

Prepare and inspect the intended operations with the current catalog snapshot.
Preflight reports local method/provider readiness and deferred checks. Use exact
selected originals, explicit source claims and the supported rules for the
requested publication. Regenerate derived values under the new identity basis.
Confirm newly performed effects and retain their actual receipts.

Subscriptions and source-state projections start from the new journal's actual
stream and checkpoints. An old cursor is not a cursor in a new stream. The
runtime's current retention and recovery rules continue to protect admitted
work, unknown effects and the source-state consumer.

For that historical release, verification is followed by a
`stratbox.recovery.v2` export. Its restoration path carries schema markers and preserves the existing
fencing/reconciliation behavior: an unknown receipt remains unknown, and an old
writer namespace remains closed after transfer.

## Verification in the repository

`tests/core_target/test_storage_schema_cutover.py` covers byte-preserving
rejection of unmarked SQLite owners and directories, profile rejection before
artifact-root creation, owner/epoch mismatch, current-schema reopen and unindexed
WAL evidence. Existing effect, retention and cross-owner recovery suites exercise
current-format lifecycle and namespace fencing. These local tests qualify the
implementation; deployment cutover still uses the actual owner's evidence and
settled effects.
