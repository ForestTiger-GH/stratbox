# Which notebook cell can I repeat?

**Save the run ID and the first diagnostic before repeating a step.** Workspace can already import a selected original. Run can start another calculation. Results can start a transfer on the first visit and print only a summary on the next one.

This guide covers the eight trial notebooks with template revision `e082529b` in the `26.1229.1437` source edition, also distributed together as `Stratbox_Notebooks_26.1223.zip`. Count the six **code** cells, ignoring explanatory text. Check the actual task, settings, loaded library and root in your copy. A matching filename alone cannot identify them.

If a forwarded notebook has another name or an accompanying release report, [identify the client and the tested mode](../01-Discovery-and-preparation/06-Current-notebook-copies.md). For regional work [check which step requested replay](../01-Discovery-and-preparation/06-Current-notebook-copies.md#4-explain-a-second-regional-result).

For a numbered notebook in the separate checks folder, [read the local example instructions](05-Current-local-notebook-checks.md) before repeating a step. The final cell may write an archive.

For `industry_apk`, [compare the two trial dates with the four-book example](../04-Integration-and-calculation/04-Current-industry-histories.md#1-which-selection-are-you-using) before substituting local originals.

## Contents

1. Check the final selection and environment in cells 1 and 2.
2. Review the workspace and any intake in cell 3.
3. Distinguish preview, execution and opening in cell 4.
4. Understand file offers and diagnostics in cells 5 and 6.
5. Recover the same run after a failed handoff.

## 1. Check the final selection and environment in cells 1 and 2

**Cell 1 resets choices.** In these trials `PREFLIGHT_ONLY` starts true outside Colab. In Colab it can start false. Set it explicitly for inspection before proceeding. A host preview restriction still applies. Check `NETWORK`, `RUN_MODE`, `DATA_ROOT` and `REUSE`. The reuse choice starts at `missing` in Colab and `validate` elsewhere. A temporary hosted data root can disappear with the session.

In six notebooks `QUICK_TEST` starts from `IN_COLAB`. Its block follows the main choices. Read the resulting settings **after** that block. To use the full selection, change the switch before the block runs and check the new scope and cost.

| `TASK` | Selection in the short trial or place to check |
| --- | --- |
| `dbf_csv` | Form 101 on 1 April 2026 |
| `escrow_history` | Issue of 1 June 2026 |
| `cbr_originals` | One source, `cbr.funding.dep_corp` |
| `banking_forms` | One bank for form 101 on 1 April 2026 |
| `industry_apk` | Debt on 1 January and issuance on 1 August 2026 |
| `frank_rg` | No short override. Check the expected families and available reports. |
| `regional_mart` | `ru-core-escrow` replaces `ru-macro` and sets one network target. Local sources can still contribute. |
| `kep2` | No short override. Check the local issue and specify the month for replay. |

The initial worker request is four except for twelve in `cbr_originals`. Worker count cannot predict downloads. With enough remote misses, the managed collector's `command.material.receive` batch has room for at most eight jobs under the capture adapter. With direct `cbr` access a single wrapper permits at most two concurrent exchanges. The short trial selects only one source. Reuse, waiting and access limits can reduce traffic further. See [the work counts](01-Current-work-accounting.md#5-what-did-the-notebook-count).

**Cell 2 checks the launcher and library.** Confirm the task, selected kernel, source or installation, reported version and required capabilities. Hosted startup may retrieve code where allowed. A preview of the data task gives no general offline guarantee for startup. Opening a saved run in a cold session still requires a usable library. If source or environment verification fails, read cell 6, resolve that cause and repeat setup in the correct kernel. Keep the configured access policy. For a provider conflict [check which implementation was selected](../../06-Plugins/01-Discovery-and-activation/01-Current-provider-discovery.md#3-which-path-is-active).

For a failure before provider activation, [identify the settings choice](../../06-Plugins/01-Discovery-and-activation/03-Current-launch-settings.md). A valid first group of fields can coexist with a missing or invalid field in another group. Preserve the first stage and code without copying values.

If the reported version matches but a file or explanation differs, [identify the actual source copy](../01-Discovery-and-preparation/05-Current-library-copy.md). A changed source can also stop a later step before it shows the result.

## 2. Review the workspace and any intake in cell 3

Wait for any active `task_handle` to finish. Record earlier evidence and finish transfers first. Reviewing can close earlier state and clear temporary offers. Check the root, folder choices, permissions and dependencies in the new report. A successful write permission check gives no delivery receipt.

The seven ordinary clients can request creation of a data space for new work even in preview. Folder creation for manual upload is a separate choice. For a shared directory with authorised intake, use `MANUAL_INPUTS` only for selected originals in the task's incoming folders.

1. In preview, map each exact relative name to `None` and inspect the returned size and digest. Check the source, period and actual names. The selection is limited to 32 entries.
2. To approve a specific original, use its pair `(size_in_bytes, sha256)` with an integer from zero through 268,435,456 and 64 lowercase hexadecimal digits. Review the chosen directory and data again before enabling execution.
3. Outside preview, this **same workspace step** can import new originals. If a later folder or Run fails, check what was imported before making another selection. Stop on unresolved or conflicting files.

A shared candidate must still be unclaimed by a release, in the chosen incoming collection and eligible for the task. Preview can read the entire candidate. A matching name cannot substitute for the approved byte count and digest. After a change, return to preview and review the new file before admitting it.

Keep `MANUAL_INPUTS` empty for a saved run, a rebuild or `regional_mart`. The regional client reviews local inputs offline and skips that inspection for a saved run. If a review fails, correct the first error before continuing. Changes to reviewed settings, effects, providers or the workspace can require a new review. A changed environment or host scope may require restarting the kernel.

## 3. Distinguish preview, execution and opening in cell 4

| Intended action | What to set and what to expect |
| --- | --- |
| Preview a new task | Keep `OPEN_RUN_ID=None` and `PREFLIGHT_ONLY=True`. Read `preflight.items` and `preflight.gaps` beyond the printed sample. No new task result is returned. |
| Start new work | With authority, set `PREFLIGHT_ONLY=False` and repeat Workspace before Run. The ordinary client prepares and reviews the plan, then submits or runs that plan. It can resolve choices again. |
| Verify a saved result | Provide its exact `OPEN_RUN_ID`, keep preview enabled, leave `RESUME_PUBLICATION=False` and review again. The underlying open checks the saved files. Preview then returns no result for display or transfer. |
| Read that result again | Use its ID, with preview off and resumption off. Review the settings first. This opens the selected run with publisher access disabled on the task path. |

For a new ordinary task, `DISCOVER=True` can spend an index request even in preview. See [discovery and review](../01-Discovery-and-preparation/04-Current-review-and-submission.md#3-identify-access-during-discovery-and-the-life-of-an-observation). With progress enabled, preserve `task_handle.run_id`. If display stops, obtain `task_handle.result()` on that handle. An interrupt can request cancellation while active work closes. Check its actual outcome and any confirmed files before repeating. Without progress the ordinary call runs synchronously.

The regional client runs synchronously and checks the books and offers during **cell 4**. With `REPLAY` enabled, a new calculation with usable books can also cause offline work from its snapshot. Record both result and input snapshot identities. See [how to check the edition](../06-Edition-and-delivery/04-Current-regional-period-books.md#4-reopen-the-exact-result).

## 4. Understand file offers and diagnostics in cells 5 and 6

**Results, cell 5.** For the ordinary path, compare execution, coverage, primary files, metadata and reports. The first presentation enters the presented state before completing these checks. If presentation then fails, repeating the cell can show only the run ID and outcome. A changed environment can still stop it. A regional result already handled its files in cell 4. Cell 5 closes the remaining client state on that path.

- `DOWNLOAD_ZIP=True` with run downloads selects replay for `dbf_csv` and `cbr_originals`, exact mode for the other ordinary tasks. A `ZIP_FOLDER` selection has its own membership. Use `ZIP_MEMBER_IDS` only with that folder where permitted.
- In Colab the ordinary ZIP choice can offer the archive even with `AUTO_DOWNLOAD=False`. A regional `COVERAGE_ZIP` packages the books and coverage. Regional browser offers require `AUTO_DOWNLOAD`. Respect any export restrictions.
- An offer counts an attempted handoff. Verify the received bytes and membership separately. The temporary session can survive data space closure. Its default 3,600 seconds include preparation. It can end earlier on close or reset. Finish the transfer before calling `download_session.close()` when that session exists.

On a shared root the client checks export separately from publication. Outside preview, any of `DOWNLOAD_ZIP`, `COVERAGE_ZIP` or `AUTO_DOWNLOAD` requires the host export grant. In that case leave `ZIP_FOLDER` and `ZIP_MEMBER_IDS` unset. A shared `ARCHIVE_FOLDER` override is refused even in preview. An allowed release or a saved run alone cannot authorize an export.

**Diagnostics, cell 6.** This reads the in-memory startup and failure report. Use it even if an earlier step stopped. Preserve the first failure, run ID and relevant details before resetting the client. A printed path cannot extend a temporary offer.

## 5. Recover the same run after a failed handoff

For a lost browser offer use the saved-result route in §3 with the original root, task and ID. Check the selected files again and request a fresh permitted offer. If the original root or receipt is gone, a new calculation cannot attest to the earlier delivery.

For a shared publication, compare the report's run ID, `confirmed` and `total`, any uncertain or pending files, release evidence and the expected primary paths. `PUBLICATION_UNCONFIRMED` can coexist with confirmed individual files. Preserve them and resolve any uncertainty with the destination owner. A later successful summary alone cannot prove the whole release.

If every selected file is confirmed but the release is missing, [inspect the manifest and the actual paths](../06-Edition-and-delivery/05-Current-shared-publication.md#4-inspect-the-release-as-a-recipient) before another send. A partial computation can transfer source files without sealing a release.

Only to publish that saved run again with authority, use the exact ID and `RESUME_PUBLICATION=True` with a shared destination, preview off and a fresh review. This can write to the destination. It is a different action from reopening to inspect files, downloading another copy or [resuming a managed batch](../07-Monitoring-and-recovery/05-Current-source-batch-recovery.md).
