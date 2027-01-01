# Current Desktop scenario forms and saved settings

**Check the full form before using the arrow.** Desktop can save a draft as you type. Opening the same scenario later can change it again. In the regional form, an empty territory field can come back as Russia even if your earlier request contained no territory at all.

This guide describes the local window in Strategy Box Windows `0.2.1` at `152986be` with its specified Stratbox `26.1221.2053` at `e16defe2`. It follows the implementation. Check the actual installation, workspace and permissions. Control names are English translations.

## Contents

1. Identify the draft being prepared and the case being inspected.
2. Check regional scope after leaving a form.
3. Recover from an incomplete edit or a refused submission.
4. Understand what Settings changes in the open window.
5. Find the right copy of the saved preferences and check what survived a failed save.

## 1. Which form will the arrow use?

If you need to explain an earlier run, start with the original case. If the current draft matters too, record its full values in an approved place **before changing scenarios**.

1. Read the title on the bottom card. Open **⋮** beside it if necessary and choose **Parameters**. For a different task use **Scenarios** on the left, choose that task and check the title again.
2. Check the workspace on the workspace page of **Settings** in the user menu. Compare the result directory and any input directories with this workspace. A saved path can still name an earlier location. A listed task can lack an available workspace.
3. Read the whole form, including the advanced fields. Check unchecked boxes too. The summary drops empty and false values, splits on commas and keeps at most two parts. A result path like `exports/June, final` can use both parts by itself.
4. For a previous attempt, open the case in history. **Case**, **Logs** and **Artifacts** follow that selection. Return to **Parameters** to see what the arrow will use. An old escrow case can stand beside a regional form. Changing the form after a case is queued leaves the queued request with its own copy.

| Selected task | Fields to check before a new request |
| --- | --- |
| Source file collection | Result directory, source IDs, permission for a partial result and refresh. A blank list can select the standard set. |
| Escrow history | Result directory, both date bounds, regions, format, inclusion of originals, permission for a partial result, required issues and refresh. Also check the offline folder and the saved publication index. |
| Regional books | Result directory, data directory, both date bounds, territory codes and permission for a partial result. The request uses local inputs. |
| Technical diagnostics | No task fields. The diagnostic concerns the environment. |

If the previous choice has disappeared, Desktop can select the first registered scenario and save that change during startup. Check [the fallback from a saved cascade](../04-Local-history-and-restart/01-Current-local-continuity.md#why-is-cascades-empty-with-a-task-ready-to-run) before treating the selection as evidence of a past run.

## 2. Why did Russia reappear?

Consider regional books for 1–30 June 2026. Assume acceptable directories and dates, ordinary successful saves and no other edits. The territory field starts with `iso3166-1-alpha2:RU`. You clear it. The form accepts the blank because its four required entries are the two directories and two dates.

| Territory field you leave | If sent from that form | After switching to another scenario and back |
| --- | --- | --- |
| Blank or spaces only | Empty list | `iso3166-1-alpha2:RU` |
| One comma | Empty list | One comma, still an empty list when sent |
| `iso3166-1-alpha2:RU` | One country code | The same country code |

Two conversions explain the difference. Desktop trims the field for storage. When rebuilding the form it applies a remembered value only if it is neither null nor empty text. A saved comma survives. A blank leaves the initial country code in place, and the rebuilt form can save that code immediately. When preparing a request, Desktop splits on commas and drops empty parts. It supplies the resulting list even when the list is empty.

**An empty list does not request all territories.** The window can accept zero entries in its list check. The regional calculation requires 1 to 32 territory identifiers. It also checks the period and territory definitions. Even 33 distinct names can pass the window's size check and fail the regional count. Passing either count establishes no coverage.

For a new calculation enter the intended codes explicitly, check the full field again and verify the period. For a dispute about the earlier one, find the [case parameters in the original history](../04-Local-history-and-restart/01-Current-local-continuity.md#what-will-the-next-request-include). Match the case ID and `scenario.atomic.regional.mart.build`. Check the original `geography` field, including whether the key exists. A stored blank, a comma and a missing key are three different records. Compare the run and its actual output before reporting coverage.

## 3. Which edits survived a refusal?

A change to one field makes Desktop collect the entire form. It can do this again just to refresh the summary. Successful collection can save every field before you use the arrow. An enabled arrow tells you little about validity.

Suppose an escrow form has a result directory and a start date of 1 June 2026. You want 1 July.

| What happened | What to expect and check |
| --- | --- |
| You clear the directory in one edit, then replace the date while the directory is blank. | The missing required directory blocks both whole-form updates. Switching away can lose the new date. If you still see the desired date, correct the directory and check both fields before leaving. |
| With the directory present you enter only `2026-0`. | This can be saved as text. A later date check can reject the request after a local case exists. Correct the full date and inspect that case before another attempt. |
| You complete the form and a preference write fails during collection for the arrow. | The new values can already be in memory. Desktop tries to open **Parameters**. That action can save the values again even though the submission stopped before creating a case. A continuing write failure can disrupt the warning too. |

When typing, each intermediate value matters. Deleting a path a character at a time can leave a shortened path as the last saved nonempty value. Closing the window can save its size with the existing preferences. It offers no final reconciliation of unfinished fields.

If a write failed, preserve the displayed values and available evidence within your access rights. Resolve the storage problem before relying on another save. If the point of refusal is uncertain, [locate the original attempt](../04-Local-history-and-restart/01-Current-local-continuity.md#3-case-identity-and-lost-observation) first. Finding a saved draft cannot tell you whether it ran.

## 4. Why does Settings show another tab?

User settings save when changed. Closing the dialog refreshes information in the window. It can leave the live left panel and the current details tab in place.

- **Left panel.** Choose a start mode in Settings, then use a different mode on the rail. The later rail choice can become the saved one.
- **Right panel.** The panel starts closed even with the opening option checked. The dots toggle the live panel. Wait for it to settle and check the tab title.
- **Details tab.** Set the preferred tab to **Parameters** while **Logs** is open. Logs can stay visible. Opening a case next selects and saves **Case**. A refusal during collection can select and save **Parameters** instead.

An unrecognized nonempty tab name has two different fallbacks. Settings can show **Case** while opening the drawer shows **Logs**. Reading the two controls alone leaves the old name in place. Select the intended tab directly in the drawer and check the effect. A similar discrepancy on the left can show Explorer with no active rail button.

## 5. Which settings file belongs to this window?

For operators with permission to inspect local records, preserve the relevant copy before another launch or further changes. These records can contain paths and selections. Keep them within their approved audience.

- On a managed launch, look for `app.json` in the installation system directory supplied for application storage, falling back to the managed system root. A different workspace selection can use the same preferences.
- In standalone development, look under the explicit developer root at `.stratbox_windows/system/app.json`. Check the launch mode before assuming the developer location applies.

A missing file can be created with defaults. An existing unreadable file, invalid JSON or a top-level value other than an object can stop startup. Bad numeric settings can also prevent loading. Preserve the original and confirm a known usable copy with the environment owner before any recovery. Deleting the file can discard the very evidence you need.

**A launch can change the evidence.** The window can save its start mode and selected scenario while it is still being built. Even a readable file can cause startup to fail if Desktop cannot write it back. The absence of a window tells you little about the previous run.

Look for `last_scenario_id` and the matching entry in `scenario_form_values`. The selection and the forms have separate fallback rules. A missing or empty selection can fall back to `last_operation_id`. An empty scenario dictionary still takes precedence over `operation_form_values`. The older dictionary is used only if the scenario dictionary is absent or has the wrong type. A bare operation key gains the prefix `scenario.atomic.`. If two dictionaries under different keys then refer to one scenario, the later entry in the chosen map wins.

Check the field types in a preserved copy. The Boolean `false` clears a checkbox. The text `"false"` can turn it on. An unknown escrow format can leave the initial **ZIP** choice in place. Inspect the option to include originals before sharing anything.

Desktop writes the whole preferences file from memory. Another window with an older copy could overwrite a later choice if both write there. A partial write can leave the file unreadable. Use the original case, input edition and delivery evidence for a past result. Reconstruct the intended next form separately.

### Why did my choice survive a failed save?

Suppose the saved start tab is **Case**. In Settings you select **Parameters** and the save fails. Before trying another control, note the visible choice, the time and which window you used. If the stored choice matters, ask an authorized operator to preserve the file first. The following possibilities explain an earlier incident. Trying them on the original can replace the evidence.

| Sequence | What a later reader can find |
| --- | --- |
| The save stops before it changes the file. | The file still says `case`. The open window can already hold `parameters` as its preference while showing a different tab. |
| The same window stays usable. Storage recovers and a change to the **Running** filter saves successfully. | That write can carry `parameters` into `shell.right_inspector_tab` along with `running` in `chat.filter_mode`. Finding both values later cannot tell you when the tab choice first reached the file. |
| The write stops after replacing only part of the text. | Desktop can fail to read the file on the next launch. Treat both the earlier value and the intended change as unconfirmed until you have a usable copy. |

**Window size has different timing.** If the saved width was 1,440 and you resize to 1,777, a filter change before closing can still save 1,440. Desktop reads the current dimensions for the [save during closure](../04-Local-history-and-restart/01-Current-local-continuity.md#what-survived-an-interrupted-close). On startup it requests the dimensions in the loaded settings. A missing width can also give the default of 1,440. The size on screen alone cannot identify which file was used.

## Related reading

- [Workspace and launch identity](../04-Local-history-and-restart/01-Current-local-continuity.md#1-launch-and-workspace-identity)
- [Task names and the Windows library version](../../01-Stratbox/01-Discovery-and-preparation/02-Current-analytical-task-catalogue.md#5-match-a-windows-choice-to-the-correct-library)
- [What an escrow ZIP can contain](../04-Local-history-and-restart/01-Current-local-continuity.md#why-a-workbook-can-open-after-a-zip-request)
