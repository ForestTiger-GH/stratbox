# Which notebook did the check cover?

**Match the received notebook to the file in the report before relying on a check.** Two notebooks can request the same task and library revision yet start in different modes. Two successful passes can produce no workbook at all.

Use this guide for existing Stratbox `26.1229.1437` files and the checks defined at `9340d34e`. It distinguishes the trial, ordinary generated clients and local examples. The checks described here establish conditions to look for in trusted evidence. Their presence in the source cannot tell you whether anyone performed them on your copy.

## Contents

1. Identify a single file or a complete set.
2. Check the ZIP and its companions.
3. Read the preview and execution evidence.
4. Explain a second regional result.
5. Recover when only part of the evidence arrived.

## 1. Identify a single file or a complete set

Keep the received bytes before opening and saving a new copy. Compare their SHA-256 digest with the **client entry** in a trusted record. The digest of a ZIP or library distribution refers to a different object. For a renamed file, match its contents and task, retaining both names. A saved edit, even a change in JSON spacing, can break the exact byte match without changing a setting.

For the eight analytical clients inspect `metadata.stratbox` in the notebook JSON. Compare `task`, `revision` and `default_parallelism` to the settings and the expected generated file. Check the task and revision guard in code cell 2. A clean client has 13 total cells, six code cells with no outputs and null execution counts. An existing output means you are reading a used or edited copy. An empty output list alone says nothing about the program being proposed for execution.

For a set require each of these tasks exactly once.

| Task | Trial selection to compare |
| --- | --- |
| `banking_forms` | One selected bank and one form issue |
| `cbr_originals` | One rolling source |
| `dbf_csv` | One form issue |
| `escrow_history` | One survey date |
| `frank_rg` | Check supplied files and family selection |
| `industry_apk` | Different dates for debt and issuance |
| `kep2` | Check the supplied workbook and issue |
| `regional_mart` | Narrower profile and one network target |

The distributed trial requests `e082529b`. Six clients can shorten their selection after setting the main options. Frank and KEP2 have no such switch. In the trial, code cell 1 defaults to preview outside Colab. Ordinary generation can leave preview off there. Check the [final settings and actual selection](../05-Execution-and-evidence/04-Current-notebook-steps.md#1-check-the-final-selection-and-environment-in-cells-1-and-2) and the [loaded library](05-Current-library-copy.md#1-identify-the-original-library). The [six local examples](../05-Execution-and-evidence/05-Current-local-notebook-checks.md) have a separate purpose.

## 2. Check the ZIP and its companions

List every entry, including repeats. Compare the full relative names, order and uncompressed bytes with the intended set. Preserve the digest of the complete archive as well. A reorganized ZIP can contain identical clients.

| Evidence | Source notebook ZIP | ZIP accompanied by qualification evidence |
| --- | --- | --- |
| Member names | Eight notebooks under `notebooks/`, in filename order | Eight notebook filenames at the root, in order |
| Comparison | The source packaging check compares parsed clients to the selected generator variant and checks the guide text. It writes the selected client bytes. | The packaging check matches the recorded generator, guide and client digests and the installed check results. |
| Additional records | A returned ZIP digest. The source path alone supplies no installed qualification. | For `clients.zip`, look beside it for `clients.zip.sha256` and `clients.zip.release.json`. |
| What to retain | The selection, trial choice, revision, source files and separate guide | The original ZIP, accompanying records and access to the full qualification record when the question concerns its inputs |

The distributed `Stratbox_Notebooks_26.1223.zip` uses the first layout. The clients in that archive match the eight trial files. A matching layout in a forwarded copy is only a clue. A ZIP repacked with flat names acquires no installed evidence by that change.

For a qualified package, compare the actual ZIP name and digest with `portable_archive` and the checksum record. Check each extracted file against its entry under `notebooks.clients`. Verify the source commit and build identity for the intended version. The external report carries selected results. For the original clean-input, unchanged-source and mode checks, obtain the full report. An interrupted write or a partial transfer can leave an archive without both companions. Preserve it and record which claims are still open.

## 3. Read the preview and execution evidence

Read the scope before using a run count. The ordinary full check generates the regular clients. A separate trial exercise uses the short settings and controlled inputs. A simulated hosted selection does not establish that a hosted service installed anything or that a live publisher returned a particular file.

**Preview.** In `kernel_runs` expect two full profiles, `wheel` and `sdist`, plus eight `name_<task>` profiles. Each full entry covers all eight tasks. Each named one covers its own task. That makes 24 profile and task combinations. Direct installations have a corresponding archive digest. A name-based installation lacks that direct archive proof. Check the build, version, Python, selected dependencies and actual task keys in each profile.

For each combination the offline check asks a local kernel to process six cells twice. The second pass uses the same kernel. Look for `scope` equal to `offline_preview`, `before_tests` true and the client values `phase` equal to `previewed`, `runs` equal to two, `unchanged` true and `blocked_attempts` zero. There is a plan and no task product. A missing KEP2 input can be an expected observation in a successful preview. The ordering applies to the installation being checked.

**Controlled task results.** In the external report inspect `client_runs` separately for `wheel` and `sdist`. Require all eight tasks in each. For every row match the client digest and the installation archive digest. Inspect `verified`, `reopened`, `outputs`, `runs`, `zip_members` and the actual outcome. The count threshold here is at least two. The supplied examples record two. A repeated row from another profile cannot fill a missing task.

For the seven ordinary cases the controlled exercise expects successful complete results with progress on and off, then reopens the saved result in another workspace. It compares available files and their bytes. Reopening checks an existing result. It supplies no new observation of the original publication. A positive file count or temporary transfer offer also leaves actual receipt by a different person open.

## 4. Explain a second regional result

The regional check deliberately supplies a limited local input. It expects a **partial** edition with values, three workbooks and coverage evidence. A failed claim of full population coverage is compatible with a successful test of that behavior.

Follow the order in the client.

1. In a new calculation with replay enabled, code cell 4 builds the edition and can request another calculation offline against its input snapshot. Record the original run ID, snapshot and files.
2. Check the separate replay result. Seeing the same paths can help identify the intended books. It cannot prove that every value, blank or coverage statement agrees.
3. Code cell 5 closes the remaining client state on this route. Its replay heading does not initiate a second calculation.
4. With a saved run ID, [reopen the exact result](../06-Edition-and-delivery/04-Current-regional-period-books.md#4-reopen-the-exact-result). Compare the original snapshot and downloads. Reopening excludes a fresh replay on this route.

The reported `runs` field comes from a common summary. It cannot answer how many independent source collections occurred. For a second acquisition, find separate source observations. For a claim of equal figures, compare the relevant cells, dates, methods and coverage.

## 5. Recover when only part of the evidence arrived

- **One renamed client.** With an exact byte match you can identify the file. Withhold conclusions about the other seven and the original container.
- **An edited copy.** Retain it separately. Locate the original client and identify the changed settings and content. Avoid assigning the earlier check to the edit.
- **A ZIP and checksum only.** Check the byte match against a trusted reference. Obtain the corresponding report before relying on any installed result.
- **A saved product only.** For a question about a particular figure inspect its own scope and evidence. To reopen the calculation, locate the [saved run and complete data root](../05-Execution-and-evidence/04-Current-notebook-steps.md#5-recover-the-same-run-after-a-failed-handoff). A clean notebook cannot restore those observations.
