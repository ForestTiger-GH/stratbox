# Current Desktop case history and local recovery

**Find the original run before you repeat a request.** A Desktop case can say *running* before an analytical task starts. A task can write a file before Desktop saves its run identifier. After an interruption the same case card can fit either sequence.

This guide covers local foreground work in Strategy Box Windows `0.2.1` at `4348d8f3`. It describes the implementation and expected behavior for an analyst and a workspace operator. The application specifies Stratbox `26.1221.2053`. The core behavior described here uses the corresponding version at `e16defe2`. Stratbox `26.1229.1437` at `8dd5bc5f` is a separate revision. Check the actual environment before applying these instructions. No installed combination or live recovery is certified here.

## Contents

1. Launch options, managed startup refusal and the workspace that holds the run.
   Compare the two diagnostic commands and their effects.
   Check what the host name and online label tell you.
2. An offline workbook request and the points where it can be refused.
   Check the selected task when Cascades is empty.
3. Case identity, progress and loss of the live view.
   Interpret two participant rows for a single user.
   Check why a notice under Mine can appear on the incoming side.
   Distinguish a background switch from a publication check.
4. Cancellation and the effect of closing the window.
5. Restart, interrupted cases and missing references.
   Trace a workbook that remains after the case disappears.
   Interpret a session marked resumable after a clean exit.
6. Result coverage and verified file opening.
   Match a step to its workbook when their operation IDs differ.
7. History limits and loss of access.

## 1. Launch and workspace identity

Use the original installation, runtime history and workspace for recovery. Confirm permission to read the inputs and write local state, working files and results **before launch**. Startup can create directories and reconcile old executions. An operator limited to reading a snapshot should stop before that step.

| Entry | Action | Check |
| --- | --- | --- |
| AppDock | Check the pairing below before opening Desktop in its assigned environment. | The entry checks the activation context, world, surface, package bindings and shared environment. A configuration refusal can exit with code 2 before the window opens. Check the activation and bindings with the environment owner. |
| Standalone development | Outside an active AppDock context, use `python -m stratbox_windows --standalone-dev-root "C:\Analysis"` with your approved directory in place of the example. | The supplied directory is the workspace. A present AppDock activation takes precedence. Without either input startup fails. Switching entry routes can change where Desktop looks for history. |
| Diagnostics | The managed check uses the same entry with `--diagnose`. Use `--no-gui` for ordinary diagnostics with the appropriate launch inputs. | A completed diagnostic prints JSON and exits with 0 for success or 2 for failure. It skips building the analytical scenario list. Even a successful managed preflight can leave the chosen workspace unavailable. A successful check alone cannot establish that the workbook request will run. |

### Managed startup refusal

**Check the runtime context even if the connector passed.** The connector and the surface launch declaration use version `4.0`. The actual input at launch is a separate document labelled `3.0`. Windows `0.2.1` at `4348d8f3` and `152986be` has the same reader. A context conforming to the public AppDock schema at `dc88d341`, passed directly to that managed entry, cannot reach the application. This conclusion concerns those revisions. The version label alone cannot identify your installation.

The reader checks fields before it checks the required bindings. Look for the first reported error. The following cases assume the earlier checks passed.

| Reported problem | What it means for this launch |
| --- | --- |
| Unsupported `workspace.data_root_identity` | With status `available` the schema requires both a path and this identity. The reader rejects the identity. This refusal gives no evidence that the directory or its contents are damaged. |
| Unsupported `incarnation` and `world_instance_id` under `node` | The schema permits this pair together. The reader accepts neither name. A node without these extra fields can get farther. |
| Unsupported `payload_digest_policy` in `runtime_packages` | The schema requires that field on **every** package. The reader rejects it even when the package names and digest strings are correct. |
| Missing runtime binding | The schema permits an omitted or empty package list. Desktop requires both `stratbox-core-python` and `stratbox-windows-python` in one environment. With no packages it reports the missing core binding first. |

The last two rows cover every package list allowed by this schema. A change of directory alone cannot resolve the conflict. A missing or unreadable context, wrong world or surface, and inconsistent bindings can also cause refusal on their respective paths.

**Read the message as well as the exit code.** At this early refusal the entry prints an error and exits with `2` before the window opens. Even `--diagnose` produces no application JSON report on that branch. A completed diagnostic with a JSON report and code `2` reached a later check. A managed preflight that reports success in degraded mode can still lack a usable workspace.

Record the entry used, both revisions and the failing field or binding name. Ask the environment owner to confirm a compatible pairing. Keep the supplied context intact. Switching to a development root can lead to different history. This entry refusal starts no new case through that invocation. An earlier request can still need investigation under §5.

### When a diagnostic passes with failed checks

**Read the report for the command you ran.** Both modes can change local files. Startup can create application storage, logs, default settings, the workspace and its `input` and `output` directories. With the supplied workspace profile, the check tries to create and remove a temporary file at an available root. Even a failed check can leave a file behind. For a read-only review, inspect an existing authorized report and the original run evidence.

1. Identify the entry, flags and workspace. With both flags the application chooses `--diagnose`. Only the managed entry performs the binding checks above. Selecting the flag alone does not establish a managed launch.
2. In the JSON look for `ok`, `message` and `details`. If initialization failed before a report was printed, follow the startup checks above. If `details` contains an error and a log reference without the normal checks, investigate that invocation first. A missing row is no evidence of a pass.
3. For a complete report compare `details.run_mode`, `details.workspace_root_path`, `details.workspace_status.available` and `details.workspace_diagnostics.items`. Inspect the individual `read_access` and `write_access` rows where present. Read the failure detail. The write check includes removal. A workspace failure can end the checks before either row exists.

| Mode | What determines a positive result on a normal return | What can still be wrong |
| --- | --- | --- |
| Ordinary diagnostics with `--no-gui` and no `--diagnose` | The workspace report has no failed item of severity `error` and `details.packages.stratbox` is true. | A missing directory flagged as a warning, another missing package or a failed internal import can accompany exit code 0. |
| Preflight with `--diagnose` | All six packages are discoverable, the included internal imports pass and the workspace is available or the managed exception below applies. | With the directory available, a failed read or write probe can appear even at exit code 0. Preflight does not require the entire workspace report to pass. |

For the managed exception check `details.degraded_preflight_allowed`. It requires managed mode and an unavailable data selector at the earlier context check. Compare `details.data_root_status.available` with `details.workspace_resolution.selector_status.available` from the later resolution. If the workspace is available by then, the flag can be true even when the message omits degraded mode. If the workspace remains unavailable, a degraded success still leaves the analyst without that workspace.

Inspect `details.packages` for `stratbox`, `pandas`, `openpyxl`, `xlsxwriter`, `requests` and `PySide6`. A package name can be found even if a dependent module fails to load. Check the entries in `details.internal_imports` separately. The adapter check depends on discovery of `stratbox`, and four window and panel checks depend on discovery of `PySide6`. A missing package can take precedence over a failed import in the message.

If an import needed for the request failed, confirm the active installation with the environment owner. If a probe failed, confirm the selected directory and the required access, including removal of a test file. Recheck under the intended entry when authorized. Neither command-line diagnostic creates a scenario case. Repeated checks can name the same operation log, so retain the relevant time and report. Review details for local paths and account information before sharing a permitted excerpt. For a GUI diagnostic started as a scenario, use the case and [its log](#which-log-belongs-to-this-case). For a missing analytical result, return to its original run under §5.

### Workspace after successful entry

Desktop declares Python 3.11 or later, PySide6 6.6 or later and the core extras `http`, `dataframe` and `excel`. The escrow task also lists `excel-legacy` among its local extras. Verify support for the actual workbook format. The Desktop package declaration alone leaves that extra unconfirmed. Passing the managed entry checks cannot verify installed package contents.

Managed startup reads the context again when constructing the application environment. If the selection changed, verify it before any new work. In Settings, open the workspace page. Compare the **workspace root**, schema, data root selector and status. In a managed session a selected data root can override the activation selection. A schema can derive a workspace below a selector. Use the resulting workspace root for every path below. Availability means the directory exists. A schema's writable flag alone gives no evidence that a write will succeed.

The local client uses the SHA-256 digest of the resolved root path string as its workspace identifier. Moving a tree can break the match. Replacing the contents at the same path can preserve it. Check the original data and access separately.

### Can another device connect to this window?

**This Desktop entry runs locally.** Windows 0.2.1 at `4348d8f3` and `152986be` offers no way here to attach a second Windows installation or an Android client to your running case. This remains true when AppDock starts the window. Opening a copy of the workbook elsewhere gives the other reader that copy.

Open the user menu and choose **Node**. Read **Mode**, **Host**, **Node**, **Session** and **Workspace** separately. Desktop can show a host name even in standalone development. It takes the first available name from loaded user state, the activation node, `COMPUTERNAME` and `HOSTNAME`. A dash can mean none supplied a name. The node and session identifiers can come from a different record. The label cannot tell you whether a service is listening there or who can join.

In **Participants** on the left, the current user starts **online**. **Refresh state** in the user menu updates that row's time from the local clock. The time can advance with no contact from another device. [Two rows can even represent one person](#why-can-one-person-appear-twice).

To check an interrupted request, stay with the original workspace and [identify the case and run](#3-case-identity-and-lost-observation). If someone reports a separate shared service, confirm the service, your access and the exact accepted request there before relying on its status. A matching name, recent time or missing participant gives no reason to repeat the calculation.

## 2. Offline escrow history and early refusal

For a single issue, prepare one valid escrow publication dated 1 June 2026 in an input directory under the workspace. On the left rail choose **Scenarios**, then select the escrow account history scenario. If the details drawer is hidden, use **⋮** beside the scenario card at the bottom of the center panel. Choose **Parameters** in the right drawer. Control names here are English translations of the window labels. The scenario `scenario.atomic.escrow.history.export` runs one step, `step.main`, for the analytical task `escrow_history`. The field names below identify the underlying settings. Check the full right-hand parameter panel because earlier values can be restored and the center summary abbreviates them.

The startup setting for opening the right panel can be checked while the drawer starts closed. Desktop reads the preferred tab separately. Check the visible tab when you open the drawer. Selecting a valid case can switch it back to **Case**.

| Setting | Example choice | Effect |
| --- | --- | --- |
| Result directory, `target_dir` | Select a writable `exports` directory inside the workspace. | The client records the output scope relative to the workspace. Keep inputs and results outside the reserved `.stratbox-desktop` profile. |
| Required issues, `issues` | Enter `2026-06-01`. Leave the start and end dates empty and the region list blank. | The issue list supplies the dates required. Blank regions take the geographic basis from the latest requested issue. Use distinct comma-separated ISO dates within any bounds you do set. |
| Offline originals, `originals_dir` | Under advanced settings choose the folder containing `escrow_01062026.xlsx`. Leave `publication_index` empty. | Desktop scans the immediate directory. It recognizes XLSX names with an ISO date in the stem or the exact `escrow_DDMMYYYY` stem. It needs 1 to 1,000 recognized files with distinct dates. A recognized name does not validate the contents. |
| Source refresh, `refresh` | Turn it off. | The folder selects offline mode. A saved publication index also selects offline mode and must be an existing `.htm` or `.html` file in the workspace. Clearing both offline fields with refresh off selects update mode. |
| Output and partial results | Select `XLSX` for `output_format`. Enable `allow_partial` for the comparisons in §6. | A workbook with incomplete coverage may be returned. Clear the partial option if incomplete history must block delivery. |

### Before using the run arrow

**Check the title at the bottom of the window, even if the correct case is open on the right.** Selecting a case changes the case details, logs and artifact list. The bottom card and **Parameters** still belong to the scenario selected for the next request. You can be looking at an old escrow case with regional books ready to run.

On startup Desktop tries the saved scenario. If that entry has disappeared it can select the first registered choice instead. In the full catalogue here the choices are source collection, escrow history, regional books and diagnostics. All four have a single step. The **Cascades** panel can be empty.

### Why is Cascades empty with a task ready to run?

The left panel and the bottom card answer different questions. **Cascades** lists composite scenarios. This Windows catalogue supplies none. Switching to **Cascades** leaves the selection on the card in place.

Suppose Desktop reads a saved selection of `scenario.cbr.full_update`. That earlier choice combined collection of Bank of Russia files with preparation of escrow history. Here the identifier is missing from the catalogue. Desktop selects the **source file collector** first and can save that choice before you click the arrow. The collector requests `cbr_originals` alone. Its form can restore values saved for the collector. Settings saved only under the old combined choice do not carry over to that form.

If you need escrow history, open **Scenarios**, choose **escrow account history** and confirm the title on the bottom card. A valid saved escrow selection can already be there, even with the same empty panel. If you need both results, check the evidence for each separately. A saved collector choice neither proves a collection ran nor accounts for the history.

For a new request, choose the intended scenario explicitly. Check its title and every relevant value in **Parameters**, including the advanced fields. The bottom summary keeps at most two comma-separated parts, so a list of dates can crowd out another setting. A valid edit can be remembered before you run anything. If you are looking for an earlier result, leave the arrow alone and continue with §3.

For the new escrow request, use the **→** run control once. Follow the point of refusal before deciding to submit again.

- A busy window refuses another scenario. A closing window stops accepting work. A blank required result directory can return you to the parameter form before case creation. Saved preferences alone show no submission.
- After case creation the worker can reject an unavailable workspace, duplicate workbook dates, a refresh request with offline files, an out-of-range issue or a path outside the root. The case and step can already show a start. Inspect the step message. A specific rejection during request construction or preflight precedes analytical submission. Correct that input before trying again.
- An admissible analytical preflight confirms the request checks. It reserves no run, verifies no workbook data and guarantees no delivery. A generic failed case or a missing reply leaves the failure point open. Use §§3–5 before any repeat.

The **⋮** button can still open details while the arrow is disabled. The arrow can also look ready again while Desktop is finishing the previous worker thread. If the window asks you to wait for the current scenario, that click stopped before it created a new case. Wait for the worker to finish. If the outcome of an earlier click is unclear, [identify the original attempt](#3-case-identity-and-lost-observation) first.

### What will the next request include?

For the June example, keep three records apart. **Parameters** shows the values for the next request. The **Case** summary describes a previous attempt and omits empty and false values. The actual request depends on what Desktop found when it read the folder. To check a disputed option, an authorized operator can inspect the original case's `params` in a preserved copy of `cases.json` in the [history directory](#5-restart-and-interrupted-history). Match the case ID and scenario, then look for the actual field, such as `allow_partial`. An explicit false differs from a missing field. Neither the saved form nor that dictionary proves which input bytes the worker read.

Suppose the first folder contained only `escrow_01062026.xlsx`. If it now also contains `copy_2026-06-01.xlsx`, a new request using this folder will find the same date twice. Check the directory before trying again. Replacing the first file under the old name can instead change the calculation without producing a duplicate. To reproduce the earlier result, establish the original edition and file contents first.

Check both output controls even when you intend to change just one. For this local escrow task the catalogue default is ZIP with originals selected. Earlier choices can restore different values.

| Current choice | What to check after the run |
| --- | --- |
| XLSX | Look for the workbook. The option to include originals in ZIP has no effect on this output. |
| ZIP with originals cleared | Look for the separate workbook and the archive. Check the workbook and `escrow-report.json` inside the archive. |
| ZIP with originals selected | Also compare the files under `sources/` in the archive with the requested issues. If a source is missing, check coverage and the partial result setting. |

[Check the original output format](#why-a-workbook-can-open-after-a-zip-request) if only a workbook appears.

Desktop can receive a workbook even if the later archive step fails. A partial archive can have a name ending in `_PARTIAL.zip`. [Verify each delivery](#6-result-coverage-and-file-handoff) and inspect the actual members before sharing. Permission to send a calculated workbook may cover neither the underlying files nor the report.

## 3. Case identity and lost observation

If you still see the case, take note of its details before starting a search. A filter click can move you away from it.

Start with **All** in the top bar. This removes status restrictions but can still filter by the author selected in **Participants** on the left. Check the original participant. For your own work **Mine** uses the current user ID and can show nothing when that ID is unknown. Match the scenario, time and author, then check the run ID where available.

**Running** includes prepared, queued and running cases. A warning can disappear from that list. **Success** includes warnings and successful cases together. **Errors** selects failed cases only. **Unread** tests a stored flag. Opening the card alone does not establish a change to that flag. Always inspect the actual outcome.

Select the original card in the center history. In the case panel compare scenario, author, parameter summary, step status and message. Once an execution view exists, the execution details include a run ID. Keep that ID with the original workspace, task and output scope. A scenario identifies a reusable choice, a case identifies one Desktop attempt and a run identifies an execution.

| Last evidence | What could have happened | Next check |
| --- | --- | --- |
| Only the form or a local assignment is visible | Desktop can create a review assignment for the identified author when the case is queued, before its worker starts. | Find the original case. An assignment, presence indication, background setting or surface hint supplies no confirmation of a running task. |
| A queued case or a running step has no execution details | The worker may still be checking inputs. It may also have submitted successfully while Desktop has yet to store the reference. | If the original process is alive, return to that case and wait for an update. If it has stopped, use §5. Preserve uncertainty unless there is positive evidence of an early refusal. |
| The execution details contain a run ID | The local client obtained a handle. The core starts a worker thread before returning it. The saved reference combines workspace ID, kind `analytical_task`, task ID, run ID and output scope. | Record the identity while authorized. Compare the same run on return. A reference alone gives no final outcome. |
| A completion event appears | Cancellation and partial results can also produce a completion event. | Read the final step and execution outcome, then coverage and deliveries in §6. |

Selecting another case changes the view. It sends no cancellation. The worker checks for results and progress with a half-second sleep between unfinished polls. The display can skip unchanged observations. A percentage requires an exact positive logical command total. An open total, different update revisions or a missing estimate prevents a reliable time-to-completion inference. Even all commands settled can leave result confirmation outstanding.

A case and step key prevents repeat submission under that key in the same live client. A fresh case or client can bypass that protection. A new run changes the delivery identity even with identical inputs. Losing the window or access to it supplies no proof that an independent process accepted responsibility for the work.

### Where did the case go after a refresh?

**Before touching the filters, identify the card you were reading.** Keep the author, scenario, step and any run ID you are allowed to record. Even a click on the active filter asks Desktop to return to the bottom. A change of filter or effective author also resets the view.

An ordinary update with the same filter and author behaves differently. Within 12 scroll units of the old bottom, including the boundary, Desktop tries to follow the end. Farther away it tries to keep the old scroll value up to the new maximum. If an earlier card grows, a different line can occupy that position. If you interrupt a scroll, Desktop can calculate the next wheel movement from the old destination. Check the visible card again.

| What you see | How to check it |
| --- | --- |
| The **↓** button in the history | Its tooltip counts rows added while you were away from the bottom. A row can leave without subtracting from that count. Pressing **↓** clears the count before the movement ends. Check where you landed. **Unread** uses separate saved flags. |
| No new row when a case finishes | Under **All** the same card can change in place. Under **Success** an existing case can enter the list for the first time and count as an addition. Check the outcome even if there is no arrow. |
| The drawer is moving or showing another case | Select the case card itself to request the **Case** tab. Two quick presses of **⋮** can both request opening. Use **✕** to close the drawer. Check the selected step and run ID again after the panel settles. |

**Read the command counts in the Case summary above the bar.** The bar hides its own number. If the total is exact, the summary can say *two of three*. For an open total, *two completed, three known* leaves room for more commands. With no known count the command line can be absent. A result can arrive before the first progress update.

For a running case with an execution view outside the finished and interrupted phases, the bar needs an exact positive total to show a fraction. It uses completed commands, falling back to settled commands if the completed count is absent, then to zero. Two of three sets the bar to 66 percent after rounding down. The third command could take longer than the first two together. Even a summary of *zero of zero* gives no percentage.

If the bar disappears, return to the original case and read its step message and execution outcome. Use §4 for a pending cancellation and §§5–6 for a missing reference or file. If two attempts still fit, leave the outcome unresolved. The **→** control at the bottom requests a new run and cannot recover the earlier observation.

### A completed assignment beside a missing case

A notice under **Success** can mean that someone marked a local review assignment complete. The calculation itself can have failed. Look for the case card with the scenario title, status and steps. The notice shows an author label, time and message. A matching title and minute can occur on more than one attempt.

1. Check **Assignments** on the left. A queued case with an author ID can create a review assigned to that author. In standalone development the case can have no author ID, so no automatic review appears.
2. **Opening an active assignment can write history.** If you have permission to change local history, double-clicking an active row records an update notice and requests the linked case where available. The assignment can remain active. With no matching case the drawer can still show the previous one. Check the scenario, author, steps and run ID again. For read-only inspection use an authorized copy of the records outside this interaction.
3. **Complete selected** changes the local assignment and can add a success notice. It checks neither the result nor anyone else's review. An interrupted save can leave the notice on disk while the assignment is still active on return. Do not mark a review complete just to find a missing run.

Use **All** and check the participant restriction on cases. A selected participant can narrow the case list while notices from other authors remain. **Mine** can show notices with no author ID even when it finds no cases. A case can display its finish time even though Desktop sorts it by creation time. Look earlier in the list too. A general ready message can fill an empty view.

Desktop keeps the last **100 events** by recorded creation time for this view, then selects system, background and assignment notices and applies the notice filter. Even events that never appear separately in chat can push a notice out. The limit applies to this event selection. The case card list uses a different selection and the event count in **Case** includes all retained events linked to that case. See §7 for the separate history export.

Two more local indicators can survive differently from the case.

- **Background.** [Check what enabled means](#is-the-publication-monitor-actually-checking) before interpreting the button or a saved notice as evidence of a publication check.
- **Participants.** Refresh can update the current participant's time locally. A failed case can add to a participant's count. Restart rebuilds the list without counting every saved case again. An online label proves no remote contact or receipt of an assignment.

If the original case or result remains uncertain, follow §5. Check access under §7 before investigating or making any change.

### Why can one person appear twice?

**A standalone run can put the count on a different row from the online label.** Desktop starts a row for the current user even without a user ID. When a case finishes without an author ID, Desktop counts it under a second entry. The panel displays names. The keys below explain how it groups the rows.

| After one case finishes in a fresh window | Online row | Other row |
| --- | --- | --- |
| The case has the current user's nonempty ID | Count 1 | None needed |
| Standalone development with no user ID | `local-user` with no count shown | `unknown` with count 1 and no online label |

The count increases when Desktop handles a finished case, including a failure or cancellation. A refusal before a case is created adds nothing. With no ID, a second finished case raises the second row to 2. A refresh can advance the first row's time while the second keeps the last case time. Restart builds the list afresh. The second row and count can disappear while both case cards remain.

**Check the cards before selecting a participant.** Selection can save an author filter. Neither fallback key matches an absent author ID on a case. With either key in effect even **All** can hide both cards. **Mine** also finds no cases without a current ID. If **All** is unrestricted, check the cards there. If a restriction may remain, have an authorized operator compare `case_id` and `author_id` in a preserved copy of [the original history](#5-restart-and-interrupted-history) in `cases.json`. Use the case status, steps and run ID to check what finished.

### Why is my own notice incoming?

**Mine** filters by the recorded author ID. The side of a message also depends on the kind of actor. In the usual left-to-right layout incoming rows appear on the left. No second user is necessary.

| Record | Why it can appear under Mine | How it appears |
| --- | --- | --- |
| Your case, with your current ID | The case author matches you | Outgoing, with a user badge |
| Startup notice when the event list was empty | Desktop used your current ID | Incoming system notice, possibly with your own account name |
| Update of your automatic review assignment | The notice carries the assignment author's ID | Incoming system notice. Without a separate display name it says *System*. |
| Background switch changed locally | This notice has no author ID | Incoming background notice |

With no current user ID, **Mine** can show notices with no author but no cases. With a current ID, notices attributed to a different ID fall outside that filter. System, background and AI notices are always placed on the incoming side. A notice attributed to a user or host user is outgoing only for a matching, known current ID.

A badge describes a display rule. For example, a saved notice with actor kind `ai` and no author label can show **AI** beside *System*. This version can read that category. The scenario launch described here takes its choice and fields from the form. It supplies no evidence of an assistant call, contact with another computer or a decision by someone else.

For a read-only inquiry, use a permitted copy of `events.json` in the [original history directory](#5-restart-and-interrupted-history). Compare the time, body and type of notice. If you can identify one event, check `event_id`, `kind`, `actor_kind`, `author_id`, `author_label` and any `case_id`. An unknown actor kind can be displayed as a system event after loading. The displayed minute and name alone can match several events. A generic prompt can also fill an empty view without an event. If the link to a case is missing or ambiguous, leave it unresolved. Use the case's own status and run evidence for the calculation.

### Is the publication monitor actually checking?

**In this version, switching on the Bank of Russia publication monitor changes a local setting and creates a notice. The switch does not check the publisher or schedule a check.** The workspace consistency and cache refresh switches use the same path.

Open **Background** on the left. Read the status and the last and next check fields together. Avoid toggling the box as a test. That action changes the evidence.

| What you see | What explains it |
| --- | --- |
| Enabled, never run, no next check | Turning the switch on sets the process to idle. The tooltip can report that it was enabled. Neither time is set by the switch. |
| A button above the chat, even under **Running** | The strip lists enabled processes independently of the chat filter. Clicking a button opens the common Background panel. |
| An incoming notice under **Mine** but none under **Running** | The switch creates an informational notice without an author ID. The notice can drop out of the [recent event selection](#a-completed-assignment-beside-a-missing-case). |
| An earlier notice says enabled, but the box is clear | Desktop rebuilds the local stores with all three switches off. Saved events can return. Even the choice of panel can be remembered separately. |

For a specific notice, use the [event check](#why-is-my-own-notice-incoming). Look for `kind` equal to `background_notice` and `process_id` inside `meta`. For the Bank of Russia switch the identifier is `monitor_cbr_publications`. For an intact event, the time records the change to the setting. If a date was unreadable, loading the event can substitute the current time. Silence afterward leaves any new publication unconfirmed.

If a separate process was supposed to check the source, ask for its feed, last attempted observation and result. For an existing Stratbox `26.1229.1437` SDK subscription, [inspect the original profile and route](../../01-Stratbox/07-Monitoring-and-recovery/01-Current-publication-notices.md#1-find-the-affected-subscription). That is a separate version and caller. A Desktop switch creates no such subscription.

### Which log belongs to this case?

**An empty log list is normal for the escrow request described here.** This analytical step returns its status without supplying an operation log to the case. Check **Steps** and, where available, **Execution**. A diagnostics scenario can supply an operation log even when it fails. Its presence says nothing about the escrow result.

Before inspecting a log, confirm your access to that file. Select the original case again after a restart. In the right drawer, **Logs** can list all retained log records until a case is selected. Check the title of the list and select the intended row by time, title and path after each change of case or refresh.

| Control | What it shows |
| --- | --- |
| **Open first log** in **Case** | Requests the matching log with the latest recorded creation time. A missing or unreadable time can be replaced by the time of loading. If the file is gone, its parent folder can open instead. |
| A row in **Logs** | Reads the file and shows at most the last 300 lines. A warning on line one of a 301-line log disappears from this preview. A missing file, an empty file and a read error can each produce a message instead. |
| **Show log in folder** | Normally opens the containing folder. The folder can remain after the file is gone. |

If an earlier warning matters, inspect the complete authorized copy for the correct step. Desktop saves the log reference separately from the file contents. A log listed as an artifact follows its own location check. Use §6 for evidence of workbook delivery.

## 4. Cancellation and window closure

For a deliberate stop, select the running case and use its cancellation control. The control appears with an execution view outside the finished and interrupted phases. It becomes disabled when the view records a cancellation request. The coordinator directs a case-specific request only to the matching active worker.

The worker can stop before the step or after preflight and before submission. After submission it forwards a pending request once in the polling loop and keeps looking for a result. The handle can already be finished. Wait for the final outcome. A cancelled run can retain confirmed files. Check those files before interpreting the effect or starting a replacement.

**Closing a busy window requests cancellation too.** The window stops accepting work, defers close while the worker is busy and tries again when idle. This can act before a case cancellation button appears. Client shutdown requests cancellation of remaining active handles and waits for their results. Normal close saves local history. There is no fixed time bound here. Forced termination can bypass both the wait and the save. Treat the next launch as recovery.

### Did the stop reach the calculation?

A click sets a request for the matching worker. The button reflects the last view received. It can still look active after the calculation has stopped accepting cancellation and before its final result reaches the window. A second click cannot extend that interval.

| What you can see | How to check it |
| --- | --- |
| Cancelled case, step still pending | The worker can see the stop before entering the step. Look for the step start and a run ID. A missing reference in an interrupted history alone cannot prove this sequence. |
| Cancelled step with no run ID | The request can arrive after a successful preliminary check and before analytical submission. A refusal of the input can instead take effect before the worker checks the stop. Read the step message. |
| Running diagnostic with no cancellation button | The service step has no analytical execution view. Once it has entered the diagnostic, closing can leave the window waiting for that call to return. |
| Request shown or button still enabled after a click | Keep the original case selected. A forwarded request can arrive too late even while the worker is waiting for its answer. Check the final execution outcome, then each delivery. |

For a ZIP request, a confirmed workbook can survive cancellation. Check the workbook and archive separately using [the output choices](#what-will-the-next-request-include). If the archive's status is unknown, preserve that uncertainty even if the case says cancelled. [Recover the original run](#5-restart-and-interrupted-history) before starting a replacement.

## 5. Restart and interrupted history

Return to the same authorized environment and output location. If managed startup stops before the window opens, check §1 first. That refusal leaves the earlier outcome unresolved. On startup Desktop loads its local case, event, artifact, log and assignment lists. It checks queued and running cases and any case with an interrupted execution view. **This is a result lookup.** It does not resume a thread or submit a replacement.

If the card has disappeared, switch the saved top filter to **All** and check the author selected in **Participants**. Match the original scenario, time and run ID if known. A case that changed from running to warning can now appear under **Success** and be absent under both **Running** and **Errors**. Its presence there gives no assurance of a successful run.

| Lookup condition | Recorded result | Safe response |
| --- | --- | --- |
| A full analytical reference matches a finished result | Desktop replaces the execution view, maps the outcome to the case, updates running or interrupted steps and merges recovered file references. Pending, failed or warning steps can keep the case at warning even after a successful run. | Compare run ID, steps, coverage and current file checks. Older file entries can remain in the merged list. |
| The reference exists but the root differs, the workspace is unavailable or the result cannot be confirmed | A handled lookup failure leaves a warning. An unfinished view becomes interrupted and loses active work and its estimate. Running steps become interrupted. | Check the actual root and original access. A later startup with the interrupted reference and correct workspace can try again. A displayed finish time can mark reconciliation itself. |
| The eligible case has no execution reference | Desktop records a warning. It has no execution identity for an exact lookup. After this change the warning alone does not trigger another startup check. | Keep the outcome unresolved. Ask an authorized operator to reconcile the original records and any deliveries. Repeating the request creates a separate attempt. |
| A direct action has lost its live handle and cached view | A fresh client cannot reopen that kind through the analytical result route. | Use evidence specific to that action. A run ID alone is insufficient. |
| A failed case already has a finished view | Ordinary startup skips it. A handle exception can be cached as a finished failure even if delivery occurred before the final record failed to close. | Where effects matter, request an authorized check of the exact analytical run before repeating it. Restart alone may leave the failure unchanged. |

For an operator with access to the original analytical workspace, the core lookup is `open_result(task, run_id)` with the same profile and output root. For this example the profile is `.stratbox-desktop/analytical` under the workspace and the output root is `exports`. The recovery path checks stored identity and delivery evidence and can update the checkpoint or final manifest. It requires permission for those changes. An exact reopen can sometimes recover a successful delivery after a failed handle return. If proof is missing or inconsistent, retain the unresolved status and avoid editing history, guessing identifiers or replaying the work.

Desktop stores its five history files under `runtime/history` in the managed application storage area, or under `.stratbox_windows/system/runtime/history` relative to the standalone development root. This location is separate from the analytical profile used for core lookup. Check the original storage selection if the history looks empty.

The five history files are replaced separately. A damaged list can appear empty, a malformed row can be skipped and a missing case ID can be regenerated. A missing case, event or assignment therefore cannot rule out a core run. No single save covers both histories.

### Why is the workbook listed without its case?

**The workbook record can survive even if Desktop skipped the case.** If the missing entry matters, ask an authorized operator to preserve the original history before another save. Even opening a review assignment or closing an idle window can save the lists. The next successful replacement of `cases.json` writes the cases that remain in memory. An omitted entry can disappear from that file too.

In a preserved copy, look for the original `case_id` in `cases.json`. Suppose the case has status `warning` and an interrupted step. Check its `execution` field.

| What was saved | What can happen on startup |
| --- | --- |
| A valid execution view with phase `interrupted` | Desktop checks this case. With the workspace and client available it can look up the run. A finished view on the same warning would skip that check. |
| No field, `null` or a list | The warning survives without the execution view. The interrupted step alone does not trigger a lookup. |
| An object with an absent or unsupported `schema` | Desktop skips this case. Other cases in the same list can survive. This reader expects `stratbox-windows.execution/1`. Missing required fields inside that version can also prevent loading. |

If the same case ID appears twice, the last entry that can be decoded wins, even if its creation time is earlier. Treat conflicting references as unresolved. A missing ID can be replaced during loading, leaving earlier references under the old identity.

1. In the drawer, check whether **Artifacts** shows all records or only those for a selected case. The unfiltered list can still include the workbook. Selecting a missing case can leave a previous filter in place.
2. In `artifacts.json`, check the local case and scenario IDs. Follow [the step and file identifiers](#why-do-the-operation-ids-differ) where available. A saved analytical delivery can still carry `delivery.execution` with the workspace, kind, task, run and output scope. Use it as a lead for [the original delivery check](#which-run-supplied-the-file). A matching file alone cannot restore the card or establish what the user saw.
3. For [a history export](#7-history-access-and-revoked-observation), consider a reader allowed to see only this case. If the case was skipped, even the first page can say `total_cases=0` and omit both the event and the workbook. If the warning survived without a view, the export can include the workbook with no run ID on the case. The exported file entry itself omits the run reference.

Keep a missing case separate from an unverified file. If the original run cannot be identified, leave the outcome open and refer it for authorized review before repeating the request.

### Does resumable mean the run will continue?

**A clean exit can leave `resumable=true` beside a fresh heartbeat.** If the managed window opened and you may inspect the original session record, look at `state_kind`, `clean_shutdown` and `active_view` together. After a normal GUI shutdown Desktop writes `shutdown`, `true` and `closed`. That write updates `heartbeat_utc` and can retain the flag set when the window opened. Even a failed case can be followed by this combination.

This record is optional. Standalone development has no managed session writer. In a managed session the activation can supply a `runtime_state_ref` for the file. If you have an authorized copy, check it before reopening the window. Startup itself can replace the clues below. A missing, unreadable or outdated record leaves the outcome open.

| Clue in the runtime record | What can produce it |
| --- | --- |
| `active_job` names a scenario | Desktop writes the scenario ID before asking the coordinator to create a case. |
| `active_job` names case B while `surface_state.last_case_id` names A | B is active when someone opens A. The recorded case status describes A. After submission the active field can hold a case ID. Neither field supplies the analytical run ID. |
| `active_job` is empty | The worker can have finished, or someone can have selected a scenario while work continued. |
| `surface_state.last_outputs` is empty | Opening a case can clear this list even if that very case just returned a workbook. The recent artifact list can include files from other cases. |

For example, B returns a workbook. You select B again and close the window normally. The record can show a clean end, a resumable session and no last outputs. **Check the workbook under B's run ID** using [the original delivery](#which-run-supplied-the-file). A second click on the run arrow would request new work.

On return, if the event store is empty, the readiness notice can quote the saved scenario title, fall back to the last operation title or give general instructions. A scenario selection alone can supply that title. Check [the current choice](#before-using-the-run-arrow) separately. Use the lookup table above for the previous case, even if a notice names exactly the task you expected.

## 6. Result coverage and file handoff

Inspect the execution summary for the outcome and coverage. Use the details to separate known inventory, required positions, confirmed items, missing items and positions without observations. Inspect diagnostic codes when present. For the one-step scenario, `succeeded` maps to success, `partial` and `unknown` to warning, `cancelled` to cancelled and `failed` to failed. A coverage status of `unknown` can accompany a known partial execution.

These examples assume a fresh analytical profile with no retained index or other issues, the same valid June workbook, a blank region list, partial results allowed and otherwise satisfactory inputs. In the last row the explicitly supplied index lists June alone. “None” means no index was supplied.

| Required issues | Publication index | Execution | Coverage | Primary delivery |
| --- | --- | --- | --- | --- |
| 1 June 2026 | None | Succeeded | Complete | Workbook |
| 1 May and 1 June 2026 | None | Partial | Unknown | Workbook |
| 1 May and 1 June 2026 | June only | Partial | Partial | Workbook |

In an existing profile, clearing the index field can still leave an index available. When an explicitly requested issue is missing from the supplied folder, the offline lookup can consult a retained index and use a retained copy for a matching asset. It can therefore yield different coverage. Check the original profile and the run evidence. Keep the recovery profile intact. A fresh comparison belongs in a separate workspace.

With no custom region list, the latest **requested** date determines the geographic basis. If the June issue is missing and only May is usable, partial permission alone cannot supply June geography. The run can end without a workbook.

The last two requests in the table can look alike on a case card. In the fresh profile without an index the missing local May file leaves publication coverage uncertain. With the example index the available inventory establishes a gap against the two requested dates. Neither workbook justifies claiming both issues.

### Which run supplied the file?

Select the original card. In the right drawer open **Case** and look at the first line of **Execution** for the run ID. That tab needs an execution view. Compare the workspace, task and output directory from §§1–3. For this request expect `exports/escrow_history/<run_id>/Escrow Accounts.xlsx` under the original workspace. The same workbook name in two different run directories is normal.

**Open first artifact** picks the first primary delivery in the case list, falling back to the first record if none is primary. Records appear newest first by recorded time, with store order breaking ties. An enabled button means the case has a record. The file can still be missing.

The button, **Artifacts** list and chat send a path. Even with the list filtered to one case, Desktop looks for the first matching path across **all** stored records. It compares resolved path strings, falling back to the supplied strings on resolution errors. If two records resolve to the same path, the first match can belong to another case. Saving the newest records first and loading in that order can change which one wins. A successful opening after restart leaves the earlier choice uncertain.

For an analytical delivery Desktop checks the reference on the record it found against the result for **that reference's run**. It can use a cached result, consult a live execution or reopen a result as in §5. It derives the expected path from the output scope, task, run and delivery name. It checks the workspace, location, size and SHA-256 digest, closes the file and passes the path on.

| What you see | What to check before using the workbook |
| --- | --- |
| A refusal or a missing link | Check the workspace, run, recorded delivery and original location. A missing file, changed bytes or unconfirmed reference can prevent opening. Desktop takes one page of up to 50 deliveries with a 131,072-byte budget. Only available rows become references. More deliveries may exist. |
| A folder opens | If the file disappears after verification and its parent still exists, Desktop can ask Windows to open the parent. A directory listing gives no confirmation of a workbook read. |
| A workbook opens | Compare the actual location with the expected run path. Replacement after verification can change what the viewer reads. Opening directly from the workspace browser or using a copied path bypasses the delivery check. A log has a separate opening route and cannot establish delivery. |

If paths coincide, evidence conflicts or you need to establish exactly which bytes were used, preserve the discrepancy. Ask an authorized operator to match the original run under §5, including the delivery name, role, size and digest, against the copy used. Reopening can change recovery state and requires the corresponding permission. Even a match with the current file leaves a previous read unresolved if the original copy or equivalent evidence is missing. Keep that uncertainty with the analysis.

### Why do the operation IDs differ?

**A step and its workbook can have different `operation_id` values.** The step names the Desktop operation. Its analytical file record names the task submitted for execution. For an authorized history check, use a preserved copy of the same history from [the original environment](#5-restart-and-interrupted-history).

| Step event | Analytical file record |
| --- | --- |
| `escrow.history.export` | `escrow_history` |
| `cbr_file_collector.collect` | `cbr_originals` |
| `regional.mart.build` | `regional_mart` |

1. In `cases.json` identify the original `case_id` and `scenario_id`. In `events.json` look for the matching `step_completed` or `step_failed` row. Read its status and the step itself. Even a cancelled step can have a completion event marked as a warning.
2. Follow each `artifact_ids` entry to `artifact_id` in `artifacts.json`. Check the case, scenario and operation pair above. The runner sends the file list separately and includes its IDs on the step event. Waiting for an `artifact_created` event or looking only at the case completion can miss the connection.
3. For an analytical file, compare `delivery.execution` with `execution.execution` in the original case when both are available. Match `workspace_id`, `run_kind`, `action_id`, `run_id` and `output_scope`. Check the name, size, digest, role and primary flag against the run. [Verify the copy being used](#which-run-supplied-the-file). A matching pair of operation names alone could describe many runs.

Suppose the step names record A and the file list is damaged. On restart, a running case with its execution reference can recover a confirmed workbook as record B. The old event can still point to A. If the original link is missing, record that gap separately from what you can establish about the recovered delivery. Leave the historical IDs intact. A finished case with a finished execution normally skips this lookup.

### Why a workbook can open after a ZIP request

A workbook can be the primary file in two different situations. If the run requested XLSX, the workbook itself is the result. If it requested ZIP, the archive is primary when available. When Desktop receives a result with only the separate workbook available, that workbook can be primary instead. The file opened by **Open first artifact** cannot tell you which request was made.

1. Return to [the original case fields](#what-will-the-next-request-include). Check `output_format` and `include_originals_in_zip` together. The original form describes a choice even if submission failed.
2. With permission to inspect the original output, locate `manifest.json` in `exports/escrow_history/<run_id>/` for this example. Keep the report within its permitted audience. It can contain local paths. Match `task.name` to `escrow_history` and `task.run_id` to the exact run. Read `request.parameters.output_format` for the submitted choice.
3. Compare `products` by `product_key`, especially `workbook` and `archive`. Check the recorded names, roles and delivery states. A workbook produced for ZIP has role `workbook`. A standalone workbook has role `result`. The archive, when requested, has role `result`.
4. If the manifest is missing, untrusted or conflicts with the case, use [the operator inquiry](#5-restart-and-interrupted-history). If you have only a detached copy, keep the request and original delivery unresolved until they can be matched. A previously confirmed archive can disappear later.

**An unchanged workbook can also fail to open after restart.** Suppose both files were available when Desktop saved the records. The workbook reference then says it was secondary. If only the workbook is available when a fresh client checks the run, its new reference can say primary. Desktop compares the whole reference before opening the file. The old one can fail that comparison even if the workbook bytes still match. Check the original run and both files. Avoid changing the history to make the references agree.

### Which file is selected after a refresh?

**Check the full name and path again before opening or copying.** In **Explorer** the heading identifies the mounted location and can be shortened. Hover over the row for its path. Compare it with the workspace root in Settings and the intended folder. The **Type** column can come from the filename extension alone.

A refresh tries the previous folder and can return to the workspace root if that folder is unavailable. Even in the same folder, sorting or refreshing selects the first ordinary entry when one exists, skipping **Up**. Returning from Settings or receiving a case update that refreshes the window can rebuild the list too. Check the row again even if you have left the original case open.

Suppose a folder holds only these two related tables. Both can stay together.

| Full name | What to expect |
| --- | --- |
| `2026-12-01_OFFICES.csv` | Credit institutions by region, with a daily collection label for this issue. |
| `2026-12-01_OFFICES-REG.csv` | Territorial totals without the institution breakdown, with a monthly reference date. |

In ascending name order the hyphen before `REG` sorts before the dot in `.csv`. The territorial table comes first. Click **Name** again to reverse the order and the institution table comes first. The date and type still match. If you need the institution breakdown, check the exact designation and confirm the contents and edition. When a table name also carries a unit or currency, keep it with any extract that depends on it.

**An empty listing is inconclusive.** Failure to read the directory entries can leave the root blank or a subfolder showing only **Up**. If Desktop cannot open a location at all, it can show a workspace message. Check the directory and access with an authorized operator before concluding a file is gone. For a delivered workbook, return to its case and the run checks above. Opening a browser row or copying its path gives no delivery confirmation.

## 7. History access and revoked observation

A review assignment, workspace digest or previously visible case grants no access rights. If permission has been revoked, stop reading, opening, cancelling and repeating work under the former permission. Refer the unresolved outcome to a currently authorized operator. A stale card cannot establish present access, continued execution, cancellation or delivery.

For an authorized integration reader, the bounded history projection `stratbox-windows.case-history/1` relies on the caller to supply currently visible case IDs. It filters by that set and pages cases in reverse store order. The default is 25 from offset zero, with page sizes from 1 to 100. `total_cases` counts allowed cases and `next_offset` continues the case list. The event and artifact lists each stop at ten times the requested page size. Neither has a separate continuation here.

### Why chat and export differ

Each exported event carries its event ID, kind, status, linked case ID and creation time. The acting category, author ID, author label and message body are absent. Even a complete page of these records cannot tell you [which side a notice appeared on](#why-is-my-own-notice-incoming) or who approved a result.

Consider one authorized case with twelve stored events in order. Four mark the start and end of the case and its single step. The analyst then opens its active assignment seven times and marks it complete once. Assume there are no later events and the chat filter admits all notices.

The **Case** panel reports twelve events for this one case. Chat can show eight assignment notices. With a page size of one the export takes the first ten events linked to the selected case, starting at the earliest. That leaves room for just six openings. The completion is missing. A page size of two with only this case authorized can include all twelve events. With more cases the event allowance is shared across the page. A hundred newer events elsewhere can remove all eight notices from chat while the case and its linked events remain in storage.

A returned case can carry run, action, phase, outcome, coverage and diagnostic codes. An artifact entry gives a recorded delivery name, role, digest and size. The projection omits local paths and free-text event bodies. It neither rechecks file bytes nor decides whether supplied permissions are still valid. An absent row can reflect filtering, paging, a missing reference or lost history. An empty page cannot answer whether some other user ran the task or whether an earlier delivery still exists.
