# Current Desktop diagnostics and source revision

**To check the source revision in an open window, read Settings → System.** The **Source commit** line is already there. Opening **Diagnostics** or pressing **Copy diagnostics** asks Desktop to check the workspace again. Either action can create and remove a temporary file.

This guide covers Strategy Box Windows `0.2.1` at `4348d8f3` and `152986be` with the supplied Standard workspace. The menu names below are English translations. The instructions describe the application paths at those revisions. If the window never opened, start with [managed startup refusal](01-Current-local-continuity.md#managed-startup-refusal). For a read-only investigation use an existing authorized record. Even starting the application can create files.

## Contents

1. Choose the action that answers the question.
2. Compare the time of the checks and interpret a missing row.
3. Identify the source revision and the limits of a clean status.
4. Keep evidence for the original request.

## 1. Which action do I need?

Select the button with your initial at the top of the window to open the user menu. Before requesting fresh evidence, check that you may inspect the workspace and perform the temporary write and removal. For a live check, confirm the selected directory in **Settings → Workspace** first.

| Question | Action | What happens |
| --- | --- | --- |
| Which source revision does this window show? | **Settings → System** | Read **Source commit**. The page uses information collected when the application context was built. |
| Which location was selected? | **Settings → Workspace** | Compare the selector, workspace root, schema and status. **Copy workspace path** copies just the stored root when present. It does not check whether that directory still exists. |
| What can Desktop see there now? | User menu → **Diagnostics** | Desktop checks the workspace before opening a read-only text viewer. This menu action creates no scenario case. |
| Can I copy that exact inspection? | Keep the original text if permitted. | **Settings → System → Copy diagnostics** builds another report and sends it to the clipboard. It can replace an earlier copy. The two reports can differ. |

**Refresh status** updates presence and the views. It gives no new Git reading. For a JSON report from a separate command, [check which diagnostic mode ran](01-Current-local-continuity.md#when-a-diagnostic-passes-with-failed-checks). The menu text gives no package checklist or command exit status.

## 2. Why did the two reports disagree?

The heading takes the workspace root, selector, launch state and source commit from the open application. The optional health summary comes from the session information it holds. The **Workspace diagnostics** rows check the stored selector again. Compare these rows separately from the heading.

Suppose the directory was available when the window opened. You view a report, the directory becomes unavailable, then you copy diagnostics. The copied heading can still name the same workspace. The new selector or root check can fail and the write row can be absent. Preserve the order of the two readings. The old heading alone cannot establish that the directory is accessible now.

Read down the report before relying on any one row.

1. Check selector and workspace availability. A missing or unresolved root can stop the checks before listing or writing. An absent row leaves that check unconfirmed.
2. **Read access** counts visible entries. A failed count can still be followed by a write attempt. Check `input` and `output` individually. The menu report can warn about a missing directory without creating it.
3. **Write access** at an available root under Standard workspace tries to create a temporary file and remove it. Each new text request can repeat this. Success covers that small check. It leaves replacement of a particular workbook untested. If the detail says the write was skipped, even an OK label gives no write evidence.
4. A failure during creation or removal leads to another cleanup attempt. A failed row is compatible with either successful cleanup or a remaining file. Have the authorized operator check the actual location before another request. A failed check gives no authority to remove an unidentified file.

## 3. What does Source commit identify?

Desktop collects Git information for the application source. In managed use it takes the source root from the launch context. In development it derives the location from the application module. Picking a different folder for data does not identify a different application revision.

The window and copied text show a short revision. In a normal JSON report, find `details.version` and compare `product_root`, `commit`, `commit_short`, `branch`, `dirty` and `last_commit_time`. Use the last commit time only to date the source change. Record the time of the workspace check separately.

- Two working copies can show the same short revision while one has changes. A true `dirty` flag records nonempty status output. A false flag with known values means the status reading returned no text after trimming.
- If any Git query raises an error, Desktop keeps the product root and can show `unknown` for all four text readings with `dirty` set to false. Even a failure reading only the last commit time can produce this result. Treat the revision and change status as unconfirmed.
- The queries are separate. If the source changed during collection, verify the revision with the installation owner. Neither a short revision nor a successful package discovery identifies the exact core package used by a previous calculation.

## 4. What evidence should I keep?

Record the entry, action, order of observations, relevant check and the result you need to explain. For an authorized handoff, review the text before sending an excerpt. It can include account and host names, session and node identifiers, local paths, health details and errors. A clipboard copy alone establishes no delivery to another person.

For a diagnostic started as a scenario, find [the case and its log](01-Current-local-continuity.md#which-log-belongs-to-this-case). For a missing analytical result, [identify the original execution](01-Current-local-continuity.md#5-restart-and-interrupted-history) before submitting work again. A new workspace check cannot settle whether that earlier run wrote its result.
