# Opening a case and the Unread filter

Work 05 and 06 at a30952d578f5d70457d3680bdd2c4fedc3b68a7c. Follow SYN-161 §3 and DEC-137,141,157. The operator sees an old case and an increasing number of notices even after inspecting it. Determine the selection, what changed, how to check the original records and what evidence this supplies about another reader. This is a local Windows study. The host, networked reading, actual human attention and mobile delivery are outside its claims.

## 1. Scope and search

In stratbox-windows compare W 4348d8f3e23bd2c2787feda81d4edade282a8b6a and V 152986be30a2e0afdf4ad2732f2b3705bcb81e36. The two intervening commits add LICENSE and change README.md, pyproject.toml and scripts/check_release_integrity.py only. The 148 Python source files in src/stratbox_windows are common to these cuts. Use this base with A for application, Q for presentation/qt_desktop, S for Q/shell, C for presentation/common/scenario_chat and R for runtime. File stems below denote .py. No build, product execution, platform test, stored user data or native event ordering trial.

Search all 148 for unread, mark_read and is_read. There are fourteen lines on seven paths including the label. Extend to last_seen, receipt, read assignments, alternate marking, creation, filter mode, selected author, selection callbacks, persistence, history retrieval and assignment changes. Last seen refers to a participant or a session. The source of message flags is in the two models. Follow each forward to its consumers, then follow each visible action back to its updater. No further ordinary reader-state writer is evident in the selected code. Arbitrary external file writes, callbacks outside these readers, unspecified plug-ins, localization variants and malformed installations cannot be excluded. Restrict conclusions to the successful paths and named failure alternatives below.

Desktop How 04/01 at 995aea4a8329dc30ceff6cd6eeca10f3c8b7a597 already distinguishes the flag, arrow, selected author, notice window, assignment update and case export at 148–204,425–439. The remaining job requires their interaction. A reader must distinguish several recorded notices from several readings and understand the same apparent disagreement after reopening. Group with the existing participant and monitor questions. Mobile Science 01/02 and 02/08 address different conditional and authorized observations.

## 2. State and selection

A/cases/models 74–114,145–183 and A/events/models 28–53,59–113 give each record an unread Boolean defaulting to true. A/scenarios/runner 45–57,140–154,159–178,221–266 uses the defaults. Q/scenario_coordinator 65–76,120–144 and workers 32–69 take a prepared case to the queued store, a worker copy, subsequent updates and the final upsert. The worker's final copy may replace the earlier local object. There is no separate map of which person saw that version. A/cases/store 10–42 and A/events/store 10–27 index by their respective identifiers.

The six buttons come from S/top_bar 18–56,72–83. Even a click on the selected filter emits its name. S/body 59–60,78 connects it to R/user_preferences 39–74 and R/config 34–67,83–108 stores the chat selection separately from the flags. S/main_window 42–43 connects the same control to S/center_panel 45–98. A reset on filter selection repositions the view. Refresh with an unchanged choice can retain an earlier scroll value. Rebuilding the participant list can change a selection, so check an effective restriction at the moment of reading instead of assuming permanence.

For one identified case and a linked assignment notice, let c and e be the respective decoded flags. Let p be true if the effective participant restriction admits the case. Let r mean fewer than 100 later stored events in a strictly ordered store. Under Unread the case appears if p and c. The notice appears if r and e. Under All these tests reduce to p and r. Other kinds still count toward the window. Only system, background and assignment notices are separately projected there. The ordering is by recorded creation. A/cases/models 116–119 can give the case a later finish time for display. Assume distinct identifiers, valid comparable timestamps and actual retained records.

C/projector 65–109,113–139 explicitly supplies both flags, overriding the generic false default for a message in C/models 19–43. In Q/scenario_chat/widgets 129–131,283–313,417–470 the case bubble emits the source case ID. The notice bubble has a distinct display path. S/center_panel 35–38, S/main_window 61,128–141 and S/right_drawer 100–108 select details, local log and artifact filters and update the runtime projection. Q/panels/case_panel 83–120 looks up the linked records, including the full event count. These operations do not clear either flag. A drawer opening can have other persistence effects. An unchanged flag cannot distinguish a reader who looked from one who walked away.

In Q/scenario_chat/widgets 369–394,417–441,472–537 a filtered empty view gets a generic prompt. The count of new rows belongs to the view. A reset or scroll to the end can clear it even with every flag true. Updating one card in place need not count as a new row. The count and availability of the arrow depend on recent additions, distance and deferred callbacks. No particular animation completion is assumed.

## 3. More messages after inspecting the same case

Start with a known author, one finished single-step case, an active automatic assignment and four retained lifecycle events linked to that case. No later events, no participant restriction and ordinary successful saves. Count only records linked to that case. S/main_window 202–212 attaches the local assignment at case creation under the author and prior-assignment guard. A/assignments/models 36–64 and store 20–45 distinguish active and completed.

In Q/panels/assignments_panel 24–39,43–81, double-clicking a real active assignment emits assignment selection, then requests the linked case where possible. S/left_panel 56–57 and S/main_window 55–57,281–306 receive distinct events. The first handler creates a new assignment_notice with the active state and a fresh event ID. The second can select a case even if its card is currently filtered out. No second human or retry is needed. A missing case can leave the older selection. Completing an active assignment changes its status before a success notice. Check the original case separately.

| Local step completed | Linked stored events | Linked case cards under Unread | Linked notices under Unread |
| --- | ---: | ---: | ---: |
| Select the case card | 4 | 1 | 0 |
| Open its active assignment once | 5 | 1 | 1 |
| Open that active assignment again | 6 | 1 | 2 |
| Mark the active assignment complete | 7 | 1 | 3 |
| Restore the intact records and same filter | 7 | 1 | 3 |
| Add 100 strictly later unrelated events | 7 | 1 | 0 |

All records use default flags. The three notices carry different event IDs, even when two openings appear identical. They identify the author of the assignment in the data. A system presentation and absent author label can still yield a System caption. The notice lines alone cannot identify the human who opened an assignment, a unique assignment ID, an approver or any actual acknowledgment or reading. Event records include a case reference here, with no assignment ID supplied by this handler. Under A/scenarios/history_export 12–52 a caller allowing this case alone with limit one can get all seven linked events in this example. The returned fields include neither unread value. A different page or event mix changes coverage. See the 12-event counterexample in Desktop How 04/01 §7.

## 4. Reload and repairs to the apparent evidence

A/history/persistence 41–69,72–120,122–163 loads and saves lists separately. Missing, invalid and skipped data can remove a flag together with its record. R/bootstrap 85–91,132–143 loads, then reconciles selected cases. A valid surviving row uses bool on the decoded value with a true default only for absence. A Boolean false, null, zero, empty text, empty list and empty object all yield false. An absent key, true, one, the nonempty text false, a list containing false and an object with one zero field all yield true. These unusual inputs test conversion. They carry no recommendation for interchange or editing. After a successful save of those loaded records the field can become a Boolean in both lists. S/main_window 298–306,336–352 can save during a change or an idle close. Inspect an authorized prior copy to distinguish original forms. A partial replacement can preserve the new notice and lose the updated assignment.

Pair those twelve representations independently for an otherwise valid case and assignment notice. Cross with both outcomes of the participant restriction and 99 or 100 strictly later events. In 576 cases, 324 yield neither card nor notice, 108 only the case, 108 only the notice and 36 both under Unread. Under All each result occurs 144 times. This comparison checks the selection conditions by finite reasoning. The model excludes concurrent modification, ambiguous times, duplicate keys and widget timing.

## 5. Existing neighboring conclusions

For the proposed editorial move recheck the data sources rather than carrying a conclusion by address alone.

- S/main_window 75–93,242–256,276–279,308–313 with A/presence/service 22–38,48–69,82–86 and Q/panels/participants_panel 29–48. Initial identity, an author's count and local refresh can differ. The only invocation of register_case follows the finished signal. Restoring history by itself cannot repeat that count.
- A/events/models 80–113 and C/projector 45–70,113–139. Distinguish case author, default actor caption, placement, badge and loaded fallback. Compare a notice without an author, a present matching author and a different author. Mine and placement use different tests. S/main_window 167–189 and Q/scenario_coordinator 65–76 supply the local form path.
- A/background/models 10–47, registry 6–26 and store 8–72, Q/components/background_strip 27–36, Q/panels/background_panel 38–45 and S/main_window 54,62,258–274. The three switches start disabled. Enabling sets idle, emits a local informational notice and supplies no check time. The only mark_running call for the active surface addresses a different object. No scheduler follows this switch. The separate SDK inspection remains in Stratbox How 07/01.

Transfer the interaction under 15 and review under 18 and 19. Return actual platform entry, source observation, completion and entitlement to their existing owners. No conclusion on external event delivery, side effects outside these paths or behavior of another release. Reopen for changes to flags, creation, filters, times, persistence, widget signals, store identity, retained history or export fields.
