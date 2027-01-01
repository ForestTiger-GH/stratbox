# Did the shared directory receive the release?

**A report of two confirmed files out of two can coexist with a missing release.** First compare the selected files with the task you requested. Then check the publication report, the release manifest and the files at its actual paths. After a lost reply start with §3. Leave resumption off while investigating.

This guide covers a managed `DataSpace` using `SharedRoot` in Stratbox `26.1229.1437`. It describes the Python checks in the source edition. A shared release is a manifest for a selection of files. A [published product slot](01-Current-product-editions.md), a [standalone workspace](../07-Monitoring-and-recovery/06-Current-workspace-result-recovery.md) and a [browser offer](../05-Execution-and-evidence/04-Current-notebook-steps.md#4-understand-file-offers-and-diagnostics-in-cells-5-and-6) have different evidence.

## Contents

1. Check what the sender could publish.
2. Recover the selected files and the attempt.
3. Locate a lost reply.
4. Inspect the release as a recipient.
5. Explain an empty intake and decide whether to resume.

## 1. Check what the sender could publish

Keep the original task ID, run ID, request, effective options, space, authorized directory scope and task binding. A task-bound root can use a separate local cache and journal from another task pointing at the same directory. Check the original binding before interpreting an empty history. A changed scope, revoked permission or uncertain location is a reason to stop.

The five possible publication roles and the [eight task outputs](../01-Discovery-and-preparation/02-Current-analytical-task-catalogue.md#2-read-the-eight-entries-and-choose-a-set-of-parameters) answer different questions.

| Role | Tasks with this output | Eligible on a partial run under the default policy |
| --- | --- | --- |
| `originals` | `cbr_originals`, `frank_rg` | Yes |
| `readables` | None of the eight | Yes |
| `technical` | `dbf_csv` | Yes |
| `records` | None of the eight | Yes |
| `wiki` | `banking_forms`, `industry_apk`, `escrow_history`, `kep2`, `regional_mart` | No |

`roles=None` admits all five for consideration. A nonempty collection can restrict them. An explicit call can narrow that set. Passing a single role as a bare string fails. These are transfer roles in this version. They do not define additional stages in the data model.

The default `publication="auto"` considers succeeded and partial results on completion. With `manual` only an explicit call can send. With `never` that call is forbidden too. Set the policy before work starts. A sending notebook needs the task's output role and automatic publication for a new run. An authorized saved-run resumption can use manual or automatic publication. A successful access check makes no trial write. Preview and ordinary saved opening request no publication.

## 2. Recover the selected files and the attempt

In an **already open**, authorized managed space use the task key and original binding. These inquiries need local read access. Opening a space afresh may prepare local state and import sources.

```python
location = space.location
if location is None:
    raise ValueError("Check the original shared binding")
candidates = space.saved_runs(task, limit=10)
print([item.run_id for item in candidates])
for report in location.reports():
    if report.run_id == run_id:
        print(report.attempt, report.status, report.step,
              report.confirmed, report.total, report.uncertain)
```

The first list contains verified successes, newest local receipt modification time first. A partial result, an inconsistent receipt or an older valid run can be absent. Use the exact task and ID for `space.open_result(task, run_id)` when authorized to reopen. That call does not repeat directory publication. Check the saved selection and `result.primary()` against the requested output. Keep the original reply or exception report too.

The default transfer starts from `result.selection`. An explicit `primary=True` starts with just the primaries. Apply the role limit, exclude local evidence and remove all `wiki` members for a partial run. Under `partial="never"` even the sources stay local. Every selected edition needs all its public companions. Keeping only one of two required members stops the selection. The sender checks hidden supporting evidence locally and never adds a missing companion to make a request pass.

A task binding with `require_primary=True` adds a check on a successful run. Once the selection is nonempty and complete, the recorded task must match and coverage must be `complete` or `not_applicable`. All primaries must be present in the expected role with matching key, path, digest and size. For [regional period books](04-Current-regional-period-books.md#4-reopen-the-exact-result) check the indexed books, success and input snapshot too. This requirement differs from selecting only primaries.

`location.last` can still describe earlier work if the current call never entered selection. A local automatic skip has an empty attempt and leaves no attempt summary on disk. A recorded attempt has one replaceable summary. Its identity depends on space, directory scope, conflict policy and the frozen selection, including order and file identities. Two runs reusing that same selection can share an attempt. A later summary can obscure an earlier run. Preserve the journal and original report. Never choose by the last item yielded by `reports()`.

## 3. Locate a lost reply

Preserve `PublicationError.report` when available. Start with `status`, `step` and the run ID. The counts cover the selected files. They exclude the release manifest.

| Observation | What to check next |
| --- | --- |
| `skipped` | Read `details["code"]` for forbidden partial, no eligible files or an incomplete edition. Automatic selection made no transfer attempt. Explicit publication would raise. Invalid evidence and an unmet primary obligation can raise before an attempt. |
| `unknown` | Keep the original plan. Locate the uncertain member and ask the destination owner to check it. An unresolved lookup leaves that write uncertain. |
| `rejected` or `failed` | Preserve any confirmed prefix. Check the step, grant, prior files and conflicts. A late failure can follow actual writes. |
| `partial` | Individual permitted files were confirmed. No new release was sealed by this path. |
| `unpublished` at `seal` | The manifest could already exist. Check §4 before deciding what is missing. |
| `confirmed` | Check the denominator, requested outputs, exact release and current bytes. The report alone cannot prove present availability. |

Suppose A and B make one complete source edition. A is confirmed. The reply for B is lost after the write. A report of one confirmed and one uncertain is compatible with **both files present**. Recovery must resolve B. An already confirmed A can still fail rechecking before release. If both files pass but reading the newly created manifest fails, two confirmed and zero remaining can accompany `unpublished`. If this was a partial computation instead, two confirmed can accompany `partial` with no attempt to seal.

`written` counts creations reported back on that pass. A matching existing file can confirm without a write. A lost reply can hide a creation. `matched` is the nonnegative difference between confirmed and written. `uncertain` concerns an unsettled member. Zero uncertain cannot settle a lost manifest reply.

A different file at the requested path keeps its bytes. The default `version` policy tries a name with `--` and the first twelve digest characters before the final suffix. Under `stop` the conflict blocks the transfer. Conflicting bytes at the versioned path can also block it. A proven competing creation permits inspection of the winner. A timeout alone supplies no such proof.

For a direct recipient plan outside the managed publication, [check the requested level and acknowledgement](../../06-Plugins/02-Binding-and-use/01-Current-recipient-transfers.md#4-what-evidence-counts).

## 4. Inspect the release as a recipient

Use the authorized directory binding. These calls read the directory. They do not publish or restore a release.

```python
names = location.releases()
if release_name not in names:
    raise ValueError("Check the scope and original release evidence")
manifest = location.inventory(release_name)
for group in manifest["groups"]:
    for item in group["members"]:
        print(group["role"], item["public"], item["path"],
              item["size"], item["sha256"])
```

Obtain `release_name` from the matched report's `details["release"]` when supplied. A generic report or a failed seal can lack it. In that case compare candidate inventories with the retained selection, roles, edition membership, basis, parent relationships, destinations and byte identities. The same manifest can serve several attempts. Leave attribution open if you cannot tie it to the request.

1. `releases()` recognizes names. A listing can change after the call.
2. `inventory()` checks the manifest against its name, size limit, schema and canonical bytes. The digest covers that document. It cannot authenticate the sender or check the referenced bodies.
3. Compare every expected group and member. Use `public` for the intended name and `path` for the actual destination, which may be versioned. A referenced ancestor can be outside the selection.
4. With authorized read access, verify each actual file to the end within its declared size. Compare both byte count and full SHA-256 with the trusted expectation and manifest. Treat denied, interrupted, excessive or mismatched reads as unresolved or failed. Check whether the agreed edition is still the one you need.

A sending notebook expects a fresh matching report with a positive total, all files confirmed, release evidence and the expected primary paths in the published set under the task role. It can say `PUBLICATION_UNCONFIRMED` after real file transfers. A generic directory report may legitimately lack the extra task details.

## 5. Explain an empty intake and decide whether to resume

With creation and intake enabled, opening a shared space can restore sources. An explicit `location.refresh(space)` can change the local store. It takes one release list and can restrict the groups to the bound task's collections. Schema 1 restores only originals. Schema 2 can restore the four source roles. Neither imports `wiki` books that way. A matching local edition can avoid another remote file read. Zero imported files can therefore coexist with a nonempty release or a changed remote copy.

Within one release, the reader checks the missing selected bodies before admitting pending groups in source order. Included parents must resolve locally. Earlier releases may survive a later failure. Check the actual local editions, including interpretation and parent, before reusing them.

To inspect a run, keep resumption off. To continue publication, first resolve the original task, scope, selection, conflict policy, journal and current write permission. Use the [saved notebook route](../05-Execution-and-evidence/04-Current-notebook-steps.md#5-recover-the-same-run-after-a-failed-handoff) or the authorized original `location.publish(space, result)` call with the original options. Either can write. A missing journal or changed selection prevents assuming continuity. If a member remains uncertain, preserve the original claim for lookup. A new calculation cannot decide what happened to that write.
