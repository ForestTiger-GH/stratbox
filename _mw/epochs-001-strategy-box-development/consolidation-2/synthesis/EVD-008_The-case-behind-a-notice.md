# The case behind a notice

An analyst can see three different things at once. A notice reports a completed assignment. The drawer still identifies a failed case. The launch control offers a different calculation. Each can reflect the correct state of its own record. Inspecting the old case cannot by itself prepare a repeat of that case.

## Work 05 · Which clues can alter the decision to repeat?

Reopen the local history task under DEC-001, 009, 064 and 069 at 9a067a52dea6bda010487b76d0fcb3d6a53a9820. SYN-109 §4 is the trigger, blob fd5f5c60baf7af34f5bc50f421c0100a98d32e7a. The guide and entry still match coverage/EVD-004. Resolve W and H from coverage/EVD-002 and V from sources/SRC-007. W and V have the same src/stratbox_windows tree 61dd6881f43856ed5645aa0489ee505fa82afffc. Use source behavior after successful permitted entry. No evidence of actual deployment or Qt event timing. Do not assume the managed pairing works.

Start from the user who lost a run, then reverse from every central message producer, both selections and the three related panels. A finding matters when it changes the choice to open, trust, investigate or resubmit. Compared all 148 V source Python files with their pinned bytes and inspected literal calls, writes, signal connections and the actual construction routes. In this scope one call each to visible and recent leads to the central list, two explicit assignment selection paths converge on one creation site, and seven calls create operational events. Three in the main window concern the system, background and assignments. Four in the runner concern cases and steps. No attribute write to unread in the syntax scan. This cannot exclude outside writes, reflective behavior, imported histories or other software. The two calls named mark_running concern the application and its session.

| Question from the view | Disposition after reverse inspection |
| --- | --- |
| Which case is under discussion and what would run? | Include restored preference, ordinary selection, failed lookup, form, drawer, catalogue and submit. The right drawer can show different subjects on different tabs. |
| Why does a success or empty screen disagree with history? | Include case and notice filters, event window, rendering, count, sort, assignment creation and action. Compare the separate bounded export. |
| Did the automation continue and did someone inspect the result? | Include local state, defaults, last recorded account, no identifier, toggling, refresh and re-entry. No independent remote observer. |
| Was an analytical job accepted or a file delivered? | Retain coverage/EVD-002 to 004, including the lost reference, reader and permission stops. No new question about the internals of the core. |

The countercheck started from actual writes to scenario and case selection, input reads at submission and persistence on each assignment signal. It adds a material distinction missed by a search for message text alone. No further distinct source of a central case or notice is required for the local reading. The controller admits the first three questions together under the same continuity task. Stop the study at evidence for the original case and the inputs to a possible fresh submission. Limit claims to the client and the named paths. External action, user behavior, event scheduling frequency, future service design and installed assurances remain outside.

## Work 06 · Which state supplies each answer?

Use relative paths under the Windows source above. A denotes application, Q presentation/qt_desktop and M Q/shell/main_window.py. Keep the conditions of entry and the initial profile in coverage/EVD-002. Terms such as Success below are translations of the visible filters.

### The case and the next request

The installed profile is unknown. In a successful full construction use the four explicit choices from SYN-109 §2. Q/panels/atomic_scenarios_panel.py 33–65 and scenario_blocks_panel.py 29–42 take different subsets. No composite qualifies. A/scenarios/models.py 48–71 and registry.py 11–42 determine menu identity and order. The first is collection of originals, by group order and then order within that group. M 23,95–126 can replace an unavailable remembered identifier with the first choice and save it. A remembered identifier can also survive while the available parameters change.

| Transition | Written and consumed state |
| --- | --- |
| Select a scenario | M 112–126 changes the selected scenario, parameter form, bottom card, preference and runtime hint. Q/shell/right_drawer.py 110–115 chooses the form. It does not select the historical case. |
| Edit or restore a form | Q/panels/parameters_panel.py 31–117 loads by scenario, may collect on setup or change, validates and can persist valid values through runtime/user_preferences.py 32–37,73–74 without submission. M 150–165 omits false or empty values. Q/components/scenario_composer.py 85–124 keeps at most two comma-separated parts and can truncate again. A comma in one value can consume the second slot. |
| Select a case | M 128–141 and Q/shell/right_drawer.py 100–108 select Case and its log and artifact filters. They do not change the scenario in M or reload old parameters. A missing case returns before changing the drawer. The selected case can therefore stay on an earlier subject. |
| Request a run | Q/components/scenario_composer.py 64–78,126–133, M 58,143–148,167–200 and Q/scenario_coordinator.py 65–76. After the guards the request uses the currently selected scenario and the values collected from the corresponding form. A fresh case replaces the drawer selection on the normal return. A click is no evidence for the older execution. |

With four scenario choices let the assignment refer to one choice, the previous drawer to another or the same, and the composer to any. For each of 64 triples consider first a present link to a stored case, then a link to a missing case. With the case present the drawer and composer agree on the scenario in 16 triples. With the case missing they also agree in 16, but in 12 of these both point to a different scenario from the desired one. Even the other four agreements cannot prove the identity of an attempt. This enumerates possible selection labels under fixed assumptions, without claiming their frequency or the availability of a live action.

### How an assignment creates a notice

A/scenarios/runner.py 45–58 takes the context author. M 65–73,202–212 can create a local assignment to that author before the worker starts if the ID is present and the case has none. Q/panels/assignments_panel.py 24–81 fills separate lists from A/assignments/store.py 23–45. Active rows show title, assignee and author. Completed rows show title and time. Only the active list connects double-click to the opening handler. The selected active ID has two uses.

- Double-click emits assignment selection, then requests its linked case if present. It does not call complete. Q/shell/left_panel.py 54–57 and M 54–57,281–306 route the selection to an assignment update notice and save. This can write to local history during what appears to be inspection. If the case is missing, the previous drawer contents cannot identify the intended case.
- Complete selected changes the local record and sets its completion time. It refreshes the list and emits assignment selection. A/assignments/models.py 61–106 and M 281–306 do not test execution success, completion of an inspection or the identity of a remote reviewer. The event status is success for a completed assignment and information otherwise. The event carries the assignment's author and case link. Its body has the title and status. Repeated titles do not identify separate runs.

A/history/persistence.py 41–69,122–143 writes events second and assignments fifth. If the prior save had the active assignment and an attempt to save completion stopped after the second, third or fourth replacement, the new notice can coexist with the earlier active assignment on reload. Assume complete individual replacements and no intervening save. A subsequent save, damaged input, omitted rows, or unrelated writer requires a fresh account. Under 72–120 reconciling an execution cannot prove that review was completed. Simply opening the assignment again can add another event. An observer restricted to a read-only copy cannot use that as a passive inspection method.

### Filters, order and blanks

Q/shell/center_panel.py 45–98 calls A/cases/store.py 22–42 over the stored cases. For notices it takes the last 100 **events** by recorded creation via A/events/store.py 17–27 before retaining system, background and assignment notices. A/scenarios/runner.py 140–267 supplies ordinary lifecycle events which can occupy positions without becoming notices. Compare an assignment event followed by 99 then 100 such events with distinct increasing times. The last one expels the assignment even under All. No corresponding hundred-case limit here.

| Filter | Cases | Eligible notices inside the event window |
| --- | --- | --- |
| All | Any status, subject to selected author | All eligible kinds regardless of participant selection |
| Mine | Requires a nonempty current ID and matching author | Author absent or matching current ID |
| Running | Prepared, queued or running | Running |
| Success | Success or warning | Success or warning |
| Errors | Failed | Error |
| Unread | Stored unread flag | Stored unread flag |

Except for Mine, an effective selected author restricts cases. It does not similarly restrict notices. At Q/shell/body.py 76–79, M 276–279, runtime/config.py 30–37,66–85 and runtime/user_preferences.py 39–74 the preferences can outlive the session. Do not infer the effective selection from a stale row. At presentation/common/scenario_chat/projector.py 73–139 and A/cases/models.py 116–127, the case time can be its finish, then start, then creation in priority order. The sort key uses creation. Q/scenario_chat/widgets.py 154–192,219–255,307–313,417–488 renders a case differently from a notice. A notice displays author, time and summary. The case click connection belongs to the case bubble. An empty set can cause a general ready prompt. The count of new message rows while scrolled away is separate from stored unread flags.

For a reproducible check construct one case and one retained assignment notice attributed to A, the current user. Vary selected author over none, A and B, seven case states per A/cases/models.py 10, both unread flags independently and active versus completed assignment. These are 168 constructed inputs per filter. Allow arbitrary loaded flags and states to test the predicates, without claiming ordinary UI reachability of every input.

| Filter | Both | Case only | Notice only | Neither |
| --- | ---: | ---: | ---: | ---: |
| All | 112 | 0 | 56 | 0 |
| Mine | 168 | 0 | 0 | 0 |
| Running | 0 | 48 | 0 | 120 |
| Success | 16 | 16 | 68 | 68 |
| Errors | 0 | 16 | 0 | 152 |
| Unread | 28 | 28 | 56 | 56 |

A failed case and a completed assignment pass opposite filters. Their events need not be adjacent. Q/panels/case_panel.py 101–119 uses all stored events linked to the case for its count. A/scenarios/history_export.py 12–52 takes cases in reverse order after the caller supplies the permitted set. It takes the **first** ten times page size linked events across that page in ascending creation order, with no event continuation. For a one-case page, assume four lifecycle events, then seven openings of its still active assignment, then completion, all retained with distinct increasing times. Only the first six openings fit after the four lifecycle events. The central view can show all eight notices and the case count can report twelve events. A page of size two with just this case authorised can include all twelve. Neither projection establishes permission outside its own use.

### A clock and a switch

Q/panels/background_panel.py 31–47, Q/components/background_strip.py 21–37 and M 258–275 show enabled entries and emit a notice when toggled. A/background/registry.py 6–26, models.py 10–47 and store.py 8–72 give all three entries disabled defaults. Toggling on sets idle and leaves the next run time unset on the initial path. The strip takes enabled states. No assignment to a scheduler is found through these controls. A saved notice can survive startup while the rebuilt store starts disabled. A process outside these controls is not assessed.

Runtime/bootstrap.py 83–154 loads the five histories after creating the current participant and background stores. M 242–256,308–313 and A/presence/service.py 22–93 can register a finishing case even on failure. Refresh can mark the current participant online using the local clock. Q/panels/participants_panel.py 29–48 displays that record. Previously saved cases are not all replayed into this counter at bootstrap. In development without activation or user state, runtime/context.py 90–140,204–205 yields no current user ID. Presence can seed local-user while a case with no author registers under unknown. That case gets no automatic assignment on this path and cannot pass Mine. An authorless background notice can still pass. No notification delivery or current network contact is implied.

### Disposition

Use the existing guide for launch, inquiry, work identity, access and file verification. Expand the checks for which subject the drawer and bottom control identify, the risk of a write on inspection, the local clock and toggle, warning and notice selection, and the different export bound. These observations cannot settle which actual events were retained, effective permission, available hardware, user intention, cause of a previous failure, or behavior of a connected host. Reopen for changed signal routing, catalogue, saved state, actor source, filter, event order, click behavior, local lifetime, new current duties or operating evidence.
