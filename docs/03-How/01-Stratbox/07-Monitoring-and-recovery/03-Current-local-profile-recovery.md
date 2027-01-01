# Recovery of a local Stratbox profile

**To check a backup, call `validate_recovery_package`. A successful `restore_recovery_package` moves the right to write the journal.** Even a transfer into a spare directory closes the original writer.

This guide describes the inspected Python implementation in Stratbox 26.1229.1437. It assumes a trusted local profile, cooperating users of its locks, reliable local storage and permission for each operation. The examples illustrate separate decisions. They describe no particular installation or recovery drill.

If a transfer may already have started, [check both directories first](#6-which-directory-can-i-use-after-an-interruption). Keep the original journal, provider locations, recovery package and any partial destination intact.

## Contents

1. Reopen an existing profile and check its journal.
2. Diagnose a capacity refusal and read a maintenance report.
3. Export a package and check it without taking over the writer.
4. Repair a missing immutable file or dataset snapshot.
5. Transfer the writer and check which later records survived.
6. Resolve an interruption at the original or destination directory.
7. Read the recovered evidence and close the returned resources.

## 1. Can I reopen the existing profile?

For an ordinary process restart, identify the original profile directory, artifact root, dataset root, file locations, settings, limits, catalogue and providers. **Opening can create state and advance the local index.** Check the paths first. An empty directory can become a valid new profile with the wrong journal.

Use one coordinator. Close the former profile and allow active work and cleanup to finish. `profile.close()` normally waits. A close requested inside a worker can return while the profile is still busy. With a saved service handle, use `service.wait_closed(timeout=60)` from outside the workers and active operations. A false result means the wait expired. A busy lock calls for checking who still owns it. Leave the lock file in place.

Here `directory`, `files` and `datasets` are the original paths. The example uses the standard catalogue and other defaults. If omitted, `dataset_root` defaults to the `datasets` directory under the profile. Supply any original overrides when reopening.

```python
from stratbox.sdk import LocalProfile

with LocalProfile(directory, artifact_root=files, dataset_root=datasets) as profile:
    cut = profile.journal.checkpoint()
    state = profile.providers["source_state"].checkpoint(cut.stream_id)
    print(cut.stream_id, cut.retained_after, cut.tail)
    print(cut.consumers.get("source-state"))
    if state is not None:
        print(state.applied_through, state.coverage_complete)
```

Compare the stream ID with the one recorded before the interruption. The journal orders facts. The source index is a separate database derived from them. Its applied position records how far it has processed the stream. The journal's `source-state` consumer records how far the index has acknowledged. Read these positions during a quiet interval.

| Evidence before opening | Meaning for this profile |
| --- | --- |
| Tail 12, applied 12, acknowledged 10, both later records available | The index may have committed just before losing the reply to the journal. Catch-up can revisit 11 and 12, check the existing results and complete the acknowledgement. |
| Applied 12, acknowledged 13 | The journal says the index has accepted more than it can demonstrate. Opening refuses with `source_state.acknowledgement_ahead`. |
| Applied 12, journal retained only after 13 | The next required fact is already outside retained history. Opening refuses with `source_state.checkpoint_expired`. |
| Equal positions, an earlier charge still outstanding | Binding also reconciles the capacity reserved for the index. Matching positions alone do not measure free space. |

On a storage refusal, [locate the failing owner before trying another directory](08-Current-portable-values.md#2-what-did-the-failed-opening-change). A separate export can supply a value while the prior writer remains unavailable.

Opening requires compatible storage and decoders. Catch-up is bounded and can fail. Keep the diagnostics and the old evidence if positions conflict. Editing a cursor, changing a schema label or replaying an input cannot establish the missing history.

Use `profile.box` for ordinary SDK work. Accessing `profile.box.session` can start its service. A reopened profile has a new activation even when the stream continues. Close individual results after their consumers finish. For the following examples that use `profile`, stay inside its `with` block.

## 2. Why is new work blocked?

For a recorded source-state exercise, [distinguish the limit on one row from the cost of the whole group](../05-Execution-and-evidence/09-Current-resource-reports.md#4-which-limit-did-the-index-hit).

Start with `usage = profile.usage()`. Observe progress before choosing a change. Reading usage does not itself switch pressure on or off.

| Inspect | Interpretation |
| --- | --- |
| `usage["projection_backlog"]` | Journal tail minus applied position. A zero can coexist with an older acknowledgement. |
| `usage["source_state"]` | Compare hot records and bytes with their limits. With defaults, reserve another 100 records and 4 MiB. Reaching either limit with its reserve can block new work. |
| `usage["physical"]` | Check `volumes` and `owner_accounted_bytes`. Roots on the same device share free space. The reported total includes four databases, their write-ahead logs and shared-memory files, plus journal object bytes. Other files also occupy space. |
| `usage["effects"]` | Compare `hot_bytes`, `unknown_receipts`, `reserved_bytes` and `effective_hot_bytes`. The last includes space held for the final answers to unresolved actions. |
| `usage["notifications"]` | Check `pending_count` and the subscription positions. A pending item can protect evidence even if it has already reached its destination. |

By default ordinary admission checks for at least 64 MiB free on each sampled volume. It also checks pressure against 100,000 positions of backlog and 64 GiB of accounted owner bytes. Each pressure check stops at 80% and resumes at or below 60%. With a configured backlog limit of 100, samples of 79, 80, 79 and 60 at that check give pass, stop, stop and pass if the check started clear. Other limits can still block the request.

Suppose four unresolved receipts have a ceiling of 16 MiB each and together occupy 1 MiB. With no other bodies in hot storage the additional reservation is 63 MiB. The effective usage is 64 MiB. A matching reconciliation can use reserved room. Creating a new action to replace the uncertain one would lose that protection and could duplicate the effect.

### Before changing retention

`profile.maintain()` **changes storage even with its defaults**. It can advance the index, archive eligible history, move terminal receipt bodies to cold storage and collect unreferenced objects. A reduction in hot rows need not increase filesystem free space.

Use a preview to inspect the proposed policy and visible blockers. It supplies no forecast of freed space. For example, with an open profile the following asks about the default archive policy.

```python
from stratbox.sdk import MaintenancePolicy

policy = MaintenancePolicy()
preview = profile.preview_maintenance(policy=policy)
print(preview["blocked_roots"], preview["preview_id"])
```

For an approved archive pass with that policy, the call is `report = profile.maintain(policy=policy, expected_preview=preview["preview_id"])`. A changed policy or owner state can invalidate the preview. On `profile.maintenance_preview_expired`, review the fresh proposal before proceeding.

- A selected current pointer, an indexed result, the underlying accepted use and a named file have different lifetimes. Removing a pointer can leave all three other items intact. A protected ID takes precedence over a request to retire its pointer.
- Discarding history can make past selections impossible to reconstruct. Discarding persistent results needs `retire_persistent=True` and remains subject to other protections.
- Retiring accepted uses, groups or observation proofs through `retire_accepted_uses`, `retire_groups` or `retire_observation_proofs` requires `disposition="discard"` and the exact preview ID. An unresolved effect or a pending notification can block the whole request. An indexed result can initially remain if the pass can remove it. The check runs again.
- An empty `blocked_roots` is provisional. Active readers, journal consumers, dependent results, a current publication or a pending delivery can still protect evidence. On a refusal, inspect the owners again. Earlier pages may have committed before a later step failed.

### What can remain after a successful pass?

The defaults are `max_pages=10` and `page_limit=1000`. The ranges are 1–1,000 and 1–10,000 respectively. A result with two applicable source links and one representation costs four places together. A fresh page with room for three cannot process that group. More pages of size three cannot fix it.

Inspect `report["projection"]`, `report["journal_archive"]`, `report["journal_prune"]` and `report["usage"]`. The flag `report["remaining_work"]` covers the last index page, backlog and journal progress. **It can be false while a receipt still awaits archiving.**

For example, start with three hot confirmed receipts, no rejected receipts and everything else caught up. With `page_limit=2` and `max_pages=10`, only two confirmed bodies move. The call takes at most one page per terminal status. An unresolved receipt stays available for settlement.

```python
print(report["remaining_work"], report["effect_receipts_archived"])
print(report["pending_obligations"], report["objects"])
effects = profile.providers["effect_state"]
for status in ("confirmed", "rejected"):
    print(status, effects.page(status=status, archived=False, limit=1))
```

An empty page here answers only for that status and storage tier. Check the original reason for maintenance again before requesting another pass.

## 3. How do I check a backup without moving the writer?

Choose an absent package directory outside live state and provider roots. Record the original stream, location and provider configuration. Use the catalogue's trusted decoders. In an open profile, `profile.box.session.store.payload_codecs` gives the installed registry. For a standard installation you can also obtain it for a later check without opening that profile.

```python
from stratbox.actions.catalog.assembly import catalog_snapshot
from stratbox.sdk.bootstrap import payload_codecs
from stratbox.core.recovery import RecoveryLimits, validate_recovery_package

codecs = payload_codecs(catalog_snapshot())
limits = RecoveryLimits()
```

Use the matching catalogue for custom native values. The package records decoder requirements. It supplies no executable decoder. Pass compatible `admitted_types` as well if your saved effects require them.

### Export from the open profile

Export can pause new admissions, wait for the service and advance the index. It writes the package. The example uses default recovery limits. To use the profile's own recovery limits instead, omit `limits` on export and supply appropriate limits for the later checks.

```python
saved = profile.export_recovery(package, timeout=60, limits=limits)
print(saved["package_id"], saved["guarantee"])
print(saved["owners"]["journal"]["checkpoint"])
print(saved["files"], saved["bytes"])
print(saved["dependencies"], saved["dependency_bytes"])
```

Keep `package_id` and the checkpoint separately in a trusted record. The timeout bounds waiting for the attached service to become quiet. It gives no deadline for copying or verification. With no attached service there is no such wait. Export tries to advance through at most 1,000 pages of 1,000 positions. The index must have complete coverage for the same stream and both apply and acknowledge through the tail. A pause can finish while an external action is still unresolved.

The package includes the journal and retained objects, source index, effect receipts and local notification state. A confirmed storage receipt can contribute a required file even if the corresponding journal append failed. A proposed write alone proves no such file exists. Add any separate application obligations by passing `retained_references=extra_refs`, where `extra_refs` is an iterable of immutable material or snapshot references.

Each distinct listed reference counts toward `dependencies`. Two references can point to the same stored object. In that case its size contributes once to `dependency_bytes`. The indexed file total includes `dependencies.jsonl` and the stored objects. It excludes `files.jsonl` and `manifest.json`. Default limits include 1,000,000 indexed files, 64 GiB total, 64 GiB per file, 256 MiB for an index and 4 MiB for the manifest. Allow separate room for temporary files and the live owners.

### Inspect an existing package

Use only this check if the task is to verify the copy. Here `expected_id` comes from the trusted record.

```python
checked = validate_recovery_package(
    package, payload_codecs=codecs, limits=limits,
)
if checked["package_id"] != expected_id:
    raise ValueError("Unexpected recovery package")
print(checked["format"], checked["completeness"], checked["guarantee"])
```

Validation checks the v4 format, file inventory and contents, matching owner records and the evidence behind the saved state. It checks packaged product transitions and delivery records against their effect evidence. A transition can be proved while its matching acknowledgement remains unknown. The field `core_version` alone supplies no compatibility guarantee.

| Manifest value | Meaning |
| --- | --- |
| `verified_at_cut` | Checks apply at the saved position. The original owner can record later work. |
| `self-contained` | There are zero listed file or dataset dependencies. Transfer still requires the original journal. Later work can introduce new dependencies. |
| `external-dependent` | The package carries referenced content. Transfer also checks those references through their original providers. |

The exporter validates in a temporary directory, renames it and then requests synchronization of the parent where supported. If the reply is lost, the final directory may already exist. Check it before any further export. Without a trusted record, internal agreement alone cannot establish that this is the intended package.

## 4. Can I recover a missing file from this package?

For one object in a working profile, if you already have the exact bytes independently, [check the original storage effect](04-Current-file-repair.md) before choosing a package repair.

First identify the kind of loss. For a named workbook, use [the delivery effect and its original intent](02-Current-retained-result-checks.md#6-did-the-named-file-reach-its-destination). For a notification, [inspect its subscription](01-Current-publication-notices.md#6-return-after-losing-the-reply). Neither action is repeated by the procedure below.

**Immutable repair writes to the original providers.** Use it only with separate authorization to restore the listed immutable dependencies. The call processes the inventory. It can repair one entry before failing on another. Use a separate persistent repair directory, keep its ledger and supply a stable, explicitly authorized `occurrence_id` for this operation. Use the same verified package as in section 3.

Here `providers` is a mapping with the necessary entries for `"filestore"`, `"datasets"` or both bound to the original scopes. A different store with similar paths is insufficient. Supply usable provider instances and keep their storage available throughout the operation.

```python
from stratbox.core.recovery import restore_recovery_artifacts

repair = restore_recovery_artifacts(
    package, providers=providers, state_directory=repair_directory,
    occurrence_id=approved_repair_id, payload_codecs=codecs, limits=limits,
)
print(repair["package_id"], repair["occurrence_id"], repair["ledger_scope_id"])
print(repair["restored"], repair["already_present"])
```

The provider must support immutable, content-addressed creation only if absent. The operation reads back the bytes. Its ledger distinguishes the package, repair occurrence and reference. The original historical receipt stays separate.

- **Lost repair reply.** With the same qualified provider, return to the same package, ledger and occurrence. An unresolved immutable creation can be reconciled by that protocol. A confirmed repair is checked again.
- **New loss after confirmation.** A missing file on that check can give `recovery.new_restore_occurrence_required`. Establish a new loss and new authority before another repair. A conflict with different existing bytes also calls for investigation. A new ID grants no right to overwrite.
- **File first created after export.** Check the later owner's evidence. This package may contain no copy of that file. Repairing all its listed entries can still leave transfer blocked.

## 5. What changes if I transfer the writer?

**Proceed only for an authorized handover.** Keep the package unchanged and the original journal accessible at its recorded location. Stop the original coordinator and other writers. Check the original profile lock and journal writer are free. Use a distinct new destination outside the package and live owners. For a prior attempt start with section 6.

The procedure validates the package again. It requires the original stream ID and checks the surviving journal's decoder requirements. For example, an early backup made before the first native dataset may validate without its decoder. The later journal can still require that decoder for transfer. Supply matching installed definitions. If the original journal is gone, `recovery.original_owner_exclusion_required` can stop even a self-contained transfer. This procedure offers no way to promote the backup alone.

| Owner | What the transfer checks |
| --- | --- |
| Files and datasets | The listed references must work in the original scopes before a fresh destination is created. Later retained bindings also need matching evidence and readable content. If `datasets` is supplied, the reader and writer aliases must refer to that same object. |
| Journal | The original must cover the saved tail and any partially merged tail. The retained overlap must agree. Later retirements still count. A saved fact cannot revive a retired permission. |
| Source index | The saved or partially advanced index must belong to that stream. Its replay and acknowledgement must reach the recovered tail. |
| Effects | A surviving ledger must agree in scope and history. A saved unknown can have a later verified settlement under the same claim. If the original database is absent, the saved receipts may be used subject to the remaining checks. |
| Notifications | Compare the subscription positions, consumed items and pending messages. A vanished pending item needs matching confirmation. A missing original queue blocks transfer if the journal advanced or the chosen ledger shows a changed notification receipt. |

Suppose the package ends at 2 and the original now ends at 8. A journal retaining everything after 2 can supply 3 through 8. One retaining only after 3 has already lost position 3. Even a complete file inventory cannot fill that gap. The latter case can fail with `recovery.authoritative_suffix_expired`. In the first case, success still depends on the other owners.

When all prerequisites and permissions are in place, the transfer call is below. Here `providers` includes the required original storage providers, or is an empty mapping when none are needed. Keep the returned handles for section 7.

```python
from stratbox.core.recovery import restore_recovery_package

restored = restore_recovery_package(
    package, destination, providers=providers,
    payload_codecs=codecs, limits=limits,
)
```

If the call raises or the reply is lost, keep both directories. An exception can occur after the old writer has closed.

## 6. Which directory can I use after an interruption?

Read the records in place before opening a profile or requesting a transfer. Compare them with the trusted package ID and original stream. Check the exact destination journal recorded at the original location. The code writes these records in order. Actual survival after a storage failure depends on the medium.

1. The destination receives `restore-in-progress.json`. Its phase can progress from `copy` through `journal_merging` and `journal_ready` to `projection_ready`.
2. The program writes `journal/writer-closed.json` under the original profile with the stream, package, destination journal in `transferred_to` and recovered tail.
3. The destination receives `recovery.json` with `state="ready"`, `effect_namespace="closed"` and the recovery positions.
4. The destination progress marker is removed before the final return.

| What survived | How to proceed |
| --- | --- |
| Destination exists, no progress marker, no ready record | A failure can precede marker creation. Even an empty existing directory can raise `FileExistsError`. Preserve the evidence and establish ownership first. |
| Matching progress, no original closure record | The transfer is incomplete. Progress alone cannot prove the original writer is excluded. Keep it stopped for an authorized attempt to resume with the same package and destination. Changed owners can still block resumption. |
| Matching original closure and matching progress | The original writer is already excluded. Only the matching package, stream and destination can pass the transfer check. Resume there, even if a ready record appeared before the interruption. The remaining checks must still pass. |
| Matching closure and ready record, no progress marker | The transfer may have finished before the reply was lost. Reconcile package, path, positions and the current destination owner. A repeat into the same completed directory can raise `FileExistsError`. A second destination cannot take the old writer. |
| Missing original, inconsistent IDs, unexpected paths or conflicting positions | Stop the handover and preserve both sides for investigation. No single marker resolves contradictory evidence. |

A regular profile opening can refuse the destination with `profile.restore_incomplete` or the original with `profile.writer_namespace_closed`. Leave these records intact. Resumption uses the transfer call with the original arguments. It can fail if an earlier partial receipt ledger conflicts with a later settlement. A ready record cannot return a lost in-memory handle or establish that a previous caller has let go of it.

## 7. What can I do with the returned owners?

After a successful call, inspect the returned evidence. Once you finish using it, release the owners even if an inspection fails. This example starts no session.

```python
store = restored["store"]
owners = restored["providers"]
try:
    recovery = restored["recovery"]
    print(recovery["original_cut_tail"], recovery["recovered_tail"])
    print(recovery["source_state_applied_through"])
    print(recovery["effect_authority"], recovery.get("notification_authority"))
    print(store.journal.checkpoint().stream_id)
    print(owners["effect_state"].recovery_metadata()["namespace_state"])
finally:
    try:
        owners["source_state"].close()
    finally:
        store.close()
```

In the successful 2-to-8 example, expect 2, 8 and 8 for the three positions. Check `surviving_original` or `backup_cut` separately for effects and notifications. A saved package check says nothing about a publication first made after position 2. Verify its exact transition and associated receipts before relying on its delivery. The recovered journal's integrity check alone does not repeat the full comparison of packaged products with effects at that later position.

The returned store owns the writer for the same journal stream. The old journal can still be readable. The recovered effect ledger is **closed to fresh claims and new attempts on rejected claims**. A confirmed receipt remains evidence. An unknown can be reconciled using evidence for that exact claim. An absent entry could represent an external action after the backup. Giving the action a new identifier cannot resolve that uncertainty.

If you need an SDK session before cleanup, use `StrategyBox(providers=owners, store=store)` from `stratbox.sdk` with the matching configuration. Close results and drain that session before closing the returned source state and store. Manage the lifetime of your separately supplied providers. The transfer itself sends no notice and makes no new named delivery.

## Related reading

- [Check a saved result and its named copy](02-Current-retained-result-checks.md).
- [Inspect an affected subscription](01-Current-publication-notices.md).
- [Read a retained journal interval](../05-Execution-and-evidence/03-Current-execution-observations.md#4-how-far-back-should-i-read).
- [Check the operations available from a provider](../../06-Plugins/01-Discovery-and-activation/02-Current-provider-operation-checks.md).
- [Check a publication after backup](../06-Edition-and-delivery/01-Current-product-editions.md#4-did-the-publication-commit).
