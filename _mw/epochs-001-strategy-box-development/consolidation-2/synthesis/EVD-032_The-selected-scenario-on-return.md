# What the arrow can select below an empty list

Work 05 and 06 under DEC-117. Compare IN-0013 60–141,971–1002,1085–1109,1702–1749 and 1766–1777 with the current Desktop guide 04/01 §2 at d0de9741be2d85c0069022340398fcadb56082e2. An operator returning to a previous update wants to know which job a click would request, whether a choice can persist before submission and when the next case could exist.

Use Windows V 152986be30a2e0afdf4ad2732f2b3705bcb81e36, same src/stratbox_windows tree 61dd6881f43856ed5645aa0489ee505fa82afffc as W. A denotes application, Q presentation/qt_desktop. Inventory builders, calls and uses of the scenario registry and last_scenario_id in this package. Follow the controls back from submit as a second probe. Compare history at the two adjacent commits below. The foreground entry after successful application construction is the subject. Static code and historical differences establish possible behavior. No claim about the reason for removal, upgrade survival on disk, an altered installation, a user's actual selection, successful persistence or the duration of a visible state.

## 1. Which catalogue supplied the panel?

At 959e9c4ce1441124af5111c1e025041714e04d3b A/scenarios/registry.py 40–121 conditionally appended scenario.cbr.full_update. It referenced cbr_file_collector.collect then escrow.history.export with different options and a common destination parameter. The change to 502b2a94a4032ab96b8e9fcbe8a5ffd5486b6bfb removes this branch. Having both operation identifiers in V does not recover the earlier combination.

At V runtime/bootstrap.py 83–84 supplies the default A/operations/catalog/registry.py 53–99. The registry uses three analytical contracts and a diagnostic handler. The explicit diagnostics-only call at __main__.py 54 does not supply the window. All four entries are enabled by A/operations/catalog/models.py 16,50–54. A/scenarios/registry.py 7–42 wraps each in one atomic scenario with the common prefix scenario.atomic. and step.main. The ordering uses group rank, group text, order and title. Collection and escrow share the first group at 10 with orders 10 and 20, followed by regional books at group 20 and diagnostics at 90. A/scenarios/models.py 6,41–42,57–71 permits other kinds but supplies no entries of its own.

Q/shell/left_panel.py 34–53,59–70 and Q/shell/mode_rail.py 10–29,63–74 connect scenario_blocks to Q/panels/scenario_blocks_panel.py 29–42. Only composite entries yield rows. Compare the atomic filter at Q/panels/atomic_scenarios_panel.py 33–50. The four choices and the empty list can coexist. Adding cascades to a separate SDK inventory would leave that result unchanged unless the application projection also changed.

## 2. A remembered selection can change without execution

Read runtime/config.py 35–47,58–103. For valid configuration, take a truthy last_scenario_id, otherwise last_operation_id, otherwise the default collector. Prefix a name lacking scenario. with scenario.atomic. An old composite already begins with scenario. and passes this step unchanged. Malformed configuration can fail before selection. Form dictionaries have their own normalization.

Q/shell/main_window.py 18–30,50–59,95–125. Restore the left mode, then select the saved scenario if present, otherwise the first available. With scenario_blocks and the earlier composite, the next request can become **source collection** while the left list remains empty. A valid escrow choice would stay escrow in the same mode. The same collector selection can follow a missing preference or an explicit collector choice. A snapshot of the resulting configuration cannot distinguish all three histories.

Q/shell/right_drawer.py 110–112, Q/panels/parameters_panel.py 31–63,65–99 and runtime/user_preferences.py 32–37,39–74 use the selected scenario ID to load its form and save valid values. A setting saved only under the earlier composite does not become a collector setting on this route. The window saves the selected ID, even on fallback, via runtime/config.py 106–108. This write can precede a click. It is separate from application surface state, assignment and case history.

## 3. What can prove a submission?

Q/shell/main_window.py 128–148,167–200 reads the selected scenario separately from the visible case and left panel. Check the title and full parameters before acting. With no scenario, closure or a busy coordinator it can return before submission. A parameter exception can also return. The surface state can name the scenario before submission returns. Q/scenario_coordinator.py 57–76 assigns the case and emits creation before starting the worker. A/scenarios/runner.py 45–57,84–122,125–190 distinguishes a queued case with parameters, an early refusal, the analytical request and a submitted calculation. A/operations/execution/analytical.py 45–72 and the first catalogue distinguish cbr_originals from escrow_history.

For a new attempt compare the completion and idle signals in SYN-133 §4. Q/components/scenario_composer.py 104–133 keeps details available for a selected scenario during a busy display. When the window receives completion it can show an enabled arrow even though Q/scenario_coordinator.py 140–150 has yet to clear the thread. Check the busy refusal and prior case, without inferring a completed new submission or a safe repeat.

Route a correction to Desktop How 04/01 §2 under 15. Keep the existing paths through §§3–6 for case evidence, lost outcomes and artifact recovery. Reopen on different Windows composition, mode filters, selection, settings, busy semantics or execution handoff.
