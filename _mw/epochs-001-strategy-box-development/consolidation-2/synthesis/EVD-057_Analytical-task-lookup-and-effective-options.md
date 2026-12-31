# From analytical discovery to a managed plan

Work 06 under DEC-197 and ENDO-088 for Stratbox Current How 01/02. Can a reader identify an analytical entry and the meaning of its options without submitting a job? Use the ordinary library and a valid open local session with the standard products. Keep the Desktop combination in EVD-056 separate. Exclude custom catalogues, actual availability, validation of publication bytes and execution. This is a static study. No test, package, client, external provider or sample ran.

## 1. Which names and fields exist?

Compare 8dd5bc5f7c5713098bc08dd3e28b17742758e59e with 7a065028bd720cf19e3ee12c3a75c02f9d2b2550. The 46 Python objects below match in full at both cuts. The package declaration differs. In pyproject.toml the earlier blob 9bb8a1f3560c24b83c8ebf8b0c8405d128496a12 has a lower setuptools floor and lacks two later licence fields in 8c318a78248235351f2bde120c8159f65d6c91c4. The optional dependency groups agree. Use the earlier revision for all instructions. Under src/stratbox, __init__.py 4 gives 26.1229.1437. Let A mean sdk/analytical, S mean sdk/space.

- sdk/client.py 517–523,572–602 selects action definitions and limits kind. A/machine.py 16–32 declares a separate presentation contract. Neither sdk/__init__.py nor A/__init__.py re-exports this function. The direct module route is used in repository tests/integration/space/test_transition_readers.py 15,134–149 and test_regional_decisions.py 14,19–25. The latter checks all period profiles. This is enough for versioned module inspection. There is no inference of long-term import stability. EVD-056 §§2–3 binds the distinct consumer at V and its earlier core.
- A/catalog.py 11–56,73–177,180–324 gives the declaration, scopes, tuple conversion, two projections and forced fields. Count Parameter occurrences inside each task before managed_only. For ordinary managed entries subtract staged and forced names and add managed_only. For regional use the special projection. This yields 96 and 89 task-field positions. Repeated names count per task. The two sets of thirteen for escrow are different.

| Task | Top | Managed | Omitted from top when building the managed field list | Additional rule |
| --- | --- | --- | --- | --- |
| cbr_originals | 4 | 4 | Keep all | No further additions |
| frank_rg | 12 | 11 | input_dir | No further additions |
| dbf_csv | 22 | 20 | originals_dir, index | No further additions |
| banking_forms | 15 | 12 | originals_dir, index, zip_output | Force zip_output false |
| industry_apk | 16 | 13 | zip_output, original_inputs, source_inputs | Force zip_output false |
| escrow_history | 13 | 13 | output_format, original_inputs, source_inputs | Add three storage and input options |
| kep2 | 8 | 7 | source | No further additions |
| regional_mart | 6 | 9 | Replace pilot list with nine period options | Explicit pilot is separate |

- Installation groups, offline projection, module names and selected managed reader requirements answer different questions. In A/catalog.py 90–144 the last adds packaging and skips the legacy Excel group for history. For forms the DBF group can disappear there. The offline projection alone does not choose all options for a particular request. A successful descriptor call cannot test installed versions or guarantee an execution.
- A/workspace.py 125–159,163–181,192–220,224–265 tests the broad mode and task, snapshots options and calls the selected function via A/catalog.py 327–328. The managed substitution at 195–196 is conditional. A run can already have a durable starting record and output directory before a keyword error or cancellation. See A/execution/run_state.py and context.py 28–48 for persistence and the capture distinction. A/results.py and A/execution/obligations.py 105–141 keep execution, coverage and product observations separate. A failed trial is a poor substitute for a local inspection.

## 2. What preparation fixes

S/__init__.py and sdk/__init__.py expose DataSpace. S/session.py 193–254,258–293,319–330,437–441 constructs and checks sessions. Even opening an existing space can install route metadata. Ordinary preparation only needs an already opened session. Hosted revalidation and shared intake are outside that example.

S/api.py 21–23,117–192 dispatches by task, refuses address keys by presence, validates against the session and normalizes before freezing. Compare S/planning/goals.py 16–29,323–327 and S/planning/requirements.py with A/catalog.py 331–420. An ordinary analytical task here has no separate goal list. Its digest covers the task and logical arguments via sdk/_requests.py 17–44. S/contracts.py 13–23 holds the separate binding, catalogue and placement identities. A new generation changes the binding even on the same root. Passing extra arguments alongside a plan to a consumer of _plan fails. A new plan may still have the same digest.

| Probe on the ordinary escrow_history route | Prepared or refused | Discriminator after preparation |
| --- | --- | --- |
| Omit the format, choose zip or choose xlsx with no other options | The three plans each carry only output_format set to xlsx | Equal digest inputs. The original preference cannot be reconstructed. |
| Select csv | Invalid output_format. | Validation precedes the forced substitution. |
| Supply original_inputs even as None | Address refusal | Omission differs from a placeholder. |
| Include include_originals_in_zip set to true | An extra Boolean survives, changing the digest input | A/history/escrow.py 82–118 requires an archive as well to include originals. |
| Ask for custom regions without names | Choice passes the initial field checks | At 87–91 the adapter rejects the combination if reached. |
| Set records_only to true and both save flags to true | All three switches survive | At 101–106 a managed records-only workbook turns both writes off. With no requested publications the early exit at 204–207 precedes the storage detail at 208–211. |

The nonregional normalizer builds its candidate names from both parameter lists, including forced fields. It separately rejects staged names, checks typed fields and choices and then overwrites forced values. A truthy accepted_issues conflicts with records_only and even None fails the special Boolean checks on those three switches. Several other options skip the general checks on None. No universal conversion from a visible default to an accepted explicit argument follows.

S/api.py 204–236 and S/planning/review.py 507–510,559–574 separate review, possible index discovery, reuse and execution. S/execution/dispatch.py and analytical.py 27–47,118–154 can take a reuse path via S/results/reuse.py, stage sources or hand off to another calculation. A/history/managed.py 6–14 and escrow_records.py 55–108 select record heads directly for records_only. Metadata eligibility still leaves body checks. These statements describe alternatives conditional on reaching the respective branch. A refusal at preparation has no new receipt to recover. For an actual invocation, preserve previous evidence before considering a retry.

## 3. Other entrances that can mislead

| Evidence under A | Consequence for the caller |
| --- | --- |
| originals.py 283–351 | Both paths validate the ZIP filename. A managed collection can return metrics after a report without creating the standalone ZIP. |
| frank_directory.py 276–292, frank_inputs.py 83–104 | Managed intake supplies the delivery directory and only permits archive_only. Keep the independent directory guide for a user's own files. |
| forms/exports.py 457–486, banking.py 447–479, selection.py 9–17, staging.py 8–58 | Both declarations include saving options that can require a managed capture. Converting members and calculating forms have different limits and scopes. Reject 134 in the latter. The six codes split across bank and group namespaces. |
| history/naming.py 8–11, industry.py 26–47 | Issue keys follow the chosen families. The industry request is a map. An escrow issue list is insufficient. |
| kep2.py 251–278 and formats.py 4–10 | Standalone requires XLSX and an issue or a suitable stem. Managed staging resolves the source and issue. Repeating csv fails the output selector. |

## 4. A name with two regional calculations

Under actions/products/regional_mart see contracts.py 3–27, pilot/profile.py 22–28 and periods/catalog.py 18–19,30–74. A/machine.py overrides only the outer modes. The pilot has three input series and reaches scenario.regional_mart.pilot at A/regional/pilot.py 22–40. The nested descriptor advertises four modes and three period profiles with source unions. The period default includes industry. Both it and ru-core-escrow add project finance to the core selection.

An explicit regional-mart-pilot-1 is absent from the managed list of period profiles. It nevertheless selects a different set of managed parameter definitions at A/catalog.py 146–155,344–354. Both dates are mandatory. The route strips profile before the workspace adapter and can stage an isolated pilot view via A/regional/pilot_inputs.py 57–90. That is a separate calculation even if all three deliveries share names with the period books.

S/execution/analytical.py 118–125 normally dispatches regional work to A/regional/run.py 24–45,150–201. Compare A/regional/requirements.py 85–123 and actions/scenarios/regional_mart/recipe.py 57–111. Calendar and profile resolution precede actual period selection. A blank managed request gives empty arguments. Without a pin, advancing the UTC+03 calendar from 30 June to 1 July 2026 changes the last closed month from May to June despite an unchanged logical request. An explicit January 2026 start passes date parsing but fails the period rule. A pin supplies missing calendar and profile values and prevents changing them. Its registry must still agree. An explicit archive folder can be normalized for a new selection, yet cannot accompany a pinned replay. The actual dependency set filters the union by active periods.

## 5. Return

Work 15 can proceed on this versioned inspection route. Keep machine projection, admissible request, persisted intent when recorded, resolved calculation and confirmed product as different evidence. Do not equate the eight task descriptors with an exhaustive list of managed requests. The Windows operation names, selection of three forms and earlier core must remain separately attributed. Built distributions, installation state, undocumented intentions behind the differences, live request results and cross-version operation remain unknown. Reopen for changes to imports, declarations, mode handling, form generation, validation order, selection, reuse, time basis, execution or output policy.
