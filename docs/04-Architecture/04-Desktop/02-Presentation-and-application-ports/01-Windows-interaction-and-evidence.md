# Which Windows operation received this answer?

**The Windows interface binds a deliberate action to a specific view, request and workspace. Inspection, editing and submitting work have different consequences even if they start at the same cell.**

Proposed architecture for Desktop. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Confine live control updates and focus to the interface thread. Resolve slow operations outside it and return attributed responses. Reject late results for another context. Preserve drafts independently of redraw and distinguish a chart selection from an instruction to fit again. A global latest-response slot could display an earlier person's answer.

**FIXED.** [Windows interaction controller](#arc-sbx-a01-000450) · [Windows evidence view](#arc-sbx-a01-000460) · [Windows document editor](#arc-sbx-a01-000470). The [direct bindings](02-Windows-interaction-and-evidence-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000450

**Windows interaction controller.** The interaction controller keeps the active Windows question, user selection and confirmation visible. User actions are associated with the current view and application context. Background work can report progress to that view without obtaining authority to mutate it.

[Direct dependencies of windows interaction controller](02-Windows-interaction-and-evidence-dependencies.md#arc-sbx-a01-000450)

#### ARC-SBX-A01-000450#P01

[Physical assignment ARC-SBX-A01-000450#M01](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000450m01)

**Prepare.** Resolve keyboard and accessible commands, permitted searches, ranked ambiguities, chosen series and effective form inputs. Show the consequence and changed terms. Bind confirmation to that intent. Focus alone cannot submit it.

Read [KB-01](../../../02-What/04-Desktop/02-Interactive-operations/07-Keyboard-access-and-visual-feedback.md#1-complete-a-task-by-keyboard) with [Controlling a task from the keyboard](../../../03-How/04-Desktop/02-Selection-and-dispatch/02-Controlling-a-task-from-the-keyboard.md) · [Finding a measure and an eligible action](../../../03-How/04-Desktop/02-Selection-and-dispatch/03-Finding-a-measure-and-an-eligible-action.md) · [Checking the scope of a command](../../../03-How/04-Desktop/02-Selection-and-dispatch/04-Checking-the-scope-of-a-command.md) · [Resolving ambiguity in a ranked answer](../../../03-How/04-Desktop/02-Selection-and-dispatch/05-Resolving-ambiguity-in-a-ranked-answer.md) · [Choosing Universe series for a conversation](../../../03-How/04-Desktop/02-Selection-and-dispatch/06-Choosing-Universe-series-for-a-conversation.md) · [Inspecting effective form inputs](../../../03-How/04-Desktop/02-Selection-and-dispatch/07-Inspecting-effective-form-inputs.md) · [Deciding what to authorise](../../../03-How/04-Desktop/02-Selection-and-dispatch/08-Deciding-what-to-authorise.md).

#### ARC-SBX-A01-000450#P02

[Physical assignment ARC-SBX-A01-000450#M02](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000450m02)

**Dispatch.** Send a confirmed command once through the active application. Scope assistant suggestions separately from authorized operations. Match the response with the user, workspace, case, input and view before applying it on the interface thread.

Read [LR-01](../../../02-What/04-Desktop/02-Interactive-operations/08-Submission-and-late-replies.md#1-identify-the-request) with [Following a submission and late replies](../../../03-How/04-Desktop/02-Selection-and-dispatch/09-Following-a-submission-and-late-replies.md) · [Working with and without assistance](../../../03-How/04-Desktop/02-Selection-and-dispatch/10-Working-with-and-without-assistance.md) · [Reviewing a proposed investigation](../../../03-How/04-Desktop/02-Selection-and-dispatch/11-Reviewing-a-proposed-investigation.md).

#### ARC-SBX-A01-000450#P03

[Physical assignment ARC-SBX-A01-000450#M03](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000450m03)

**Observe or act.** Show attributable progress, remaining uncertainty, active watches, support evidence or a review notice. Resolve the effective request before asking to cancel, answering or sharing a diagnostic. Hide details beyond current rights.

Read [PG-01](../../../02-What/04-Desktop/03-Result-and-draft-visibility/04-Work-in-progress-and-remaining-time.md#1-what-is-happening) with [Checking progress and remaining time](../../../03-How/04-Desktop/02-Selection-and-dispatch/13-Checking-progress-and-remaining-time.md) · [Finding active work across conversations](../../../03-How/04-Desktop/02-Selection-and-dispatch/14-Finding-active-work-across-conversations.md) · [Resolving a failure and requesting support](../../../03-How/04-Desktop/04-Local-history-and-restart/05-Resolving-a-failure-and-requesting-support.md) · [Responding to a review notice](../../../03-How/04-Desktop/02-Selection-and-dispatch/15-Responding-to-a-review-notice.md).

### ARC-SBX-A01-000460

**Windows evidence view.** The Windows evidence view preserves the correspondence between a displayed answer, the material that supported it and the exact inquiry that a reader may continue. A view can be incomplete while the underlying calculation is intact.

[Direct dependencies of windows evidence view](02-Windows-interaction-and-evidence-dependencies.md#arc-sbx-a01-000460)

#### ARC-SBX-A01-000460#P01

[Physical assignment ARC-SBX-A01-000460#M01](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000460m01)

**Inspect.** Locate the basis of a result, version, comparison population and limits of an independent check. When continuing from another device, require a common selection and compatible evidence. Preserve any decisive omission.

Read [HN-01](../../../02-What/04-Desktop/03-Result-and-draft-visibility/16-Opening-an-unfinished-review.md#1-locate-the-outstanding-point) with [Opening the referenced evidence](../../../03-How/04-Desktop/05-Host-attachment/02-Opening-the-referenced-evidence.md) · [Reviewing a repeat on Windows](../../../03-How/04-Desktop/02-Selection-and-dispatch/01-Reviewing-a-repeat-on-Windows.md) · [Following an answer in a conversation](../../../03-How/04-Desktop/03-Editing-and-inspection/08-Following-an-answer-in-a-conversation.md) · [Checking the basis of a displayed number](../../../03-How/04-Desktop/03-Editing-and-inspection/09-Checking-the-basis-of-a-displayed-number.md) · [Comparing populations and revisions](../../../03-How/04-Desktop/03-Editing-and-inspection/10-Comparing-populations-and-revisions.md).

#### ARC-SBX-A01-000460#P02

[Physical assignment ARC-SBX-A01-000460#M02](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000460m02)

**Explore.** Map chart marks and reduced segments back to actual observations, fits and missing intervals. Changing the display does not recalculate a relationship. A request to refit creates a new analytical question for confirmation.

Read [CG-01](../../../02-What/04-Desktop/03-Result-and-draft-visibility/03-Charts-and-underlying-tables.md#1-read-the-series) with [Reading a chart against its table](../../../03-How/04-Desktop/03-Editing-and-inspection/11-Reading-a-chart-against-its-table.md) · [Requesting a new fit from a chart](../../../03-How/04-Desktop/02-Selection-and-dispatch/12-Requesting-a-new-fit-from-a-chart.md) · [Looking through a reduced line](../../../03-How/04-Desktop/03-Editing-and-inspection/13-Looking-through-a-reduced-line.md).

#### ARC-SBX-A01-000460#P03

[Physical assignment ARC-SBX-A01-000460#M03](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000460m03)

**Preserve accessibility.** Keep the selected row, focus, active warning, next action and unit distinguishable under changes of size, contrast, motion and input method. A change of appearance leaves the analytical selection unchanged.

Read [SG-01](../../../02-What/04-Desktop/01-Local-and-connected-workspaces/07-Reading-after-an-appearance-change.md#1-what-does-an-appearance-choice-govern) with [Keeping a reading after the appearance changes](../../../03-How/04-Desktop/03-Editing-and-inspection/03-Keeping-a-reading-after-the-appearance-changes.md).

### ARC-SBX-A01-000470

**Windows document editor.** The editor owns the local draft, input selection and rendering context. Document and issue decisions belong to their respective authorities. A file in the user's possession can remain a historical copy even if it occupies the usual output path.

[Direct dependencies of windows document editor](02-Windows-interaction-and-evidence-dependencies.md#arc-sbx-a01-000470)

#### ARC-SBX-A01-000470#P01

[Physical assignment ARC-SBX-A01-000470#M01](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000470m01)

**Edit.** Resolve the active document, scenario, coordinates, units, locale and draft version before proposing a paste. Preserve an unfinished edit during redraw. Check actual changed positions on return, including a failed reload after a successful save.

Read [PE-01](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#1-source-and-destination) with [Pasting a range into a draft](../../../03-How/04-Desktop/03-Editing-and-inspection/04-Pasting-a-range-into-a-draft.md) · [Preserving an edit during redraw](../../../03-How/04-Desktop/03-Editing-and-inspection/12-Preserving-an-edit-during-redraw.md).

#### ARC-SBX-A01-000470#P02

[Physical assignment ARC-SBX-A01-000470#M02](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000470m02)

**Qualify a file.** Identify the permitted use, source workbook, required retained features and selected edition. Distinguish current destination contents from the copy attributed to a previous delivery. Preserve the original when a proposed edit loses required features.

Read [AZ-01](../../../02-What/04-Desktop/02-Interactive-operations/12-Opening-and-saving-an-unfamiliar-file.md#1-what-does-open-promise) with [Opening and returning an unfamiliar workbook](../../../03-How/04-Desktop/03-Editing-and-inspection/05-Opening-and-returning-an-unfamiliar-workbook.md) · [Finding the delivered copy](../../../03-How/04-Desktop/03-Editing-and-inspection/06-Finding-the-delivered-copy.md).

#### ARC-SBX-A01-000470#P03

[Physical assignment ARC-SBX-A01-000470#M03](../04-Client-layout/01-Windows-activation-and-local-state.md#arc-sbx-a01-000470m03)

**Render or export.** Apply the chosen style to the exact approved reading. Check preview, delivered file and print scope separately. Inspect clipping, precision and missing qualifications. A shorter copy may require another approval.

Read [SF-01](../../../02-What/04-Desktop/01-Local-and-connected-workspaces/06-Choosing-and-restoring-a-report-style.md#1-what-did-i-select) with [Choosing a report style for one use](../../../03-How/04-Desktop/01-Application-activation/02-Choosing-a-report-style-for-one-use.md) · [Exporting and printing a comparison](../../../03-How/04-Desktop/03-Editing-and-inspection/07-Exporting-and-printing-a-comparison.md).

## 3. Failure and recovery test

Change a workspace while a preview is pending. Return an identical value under the old identity. Withhold it from the new view. Narrow the window with a negative answer selected and focus on its explanation. Preserve the sign, selection, warning and next keyboard action together.

## 4. Permitted variation

**BOUNDED_OPEN.** The client owner may change widgets, layout and presentation resources. Check the same effective task, input, visible qualification, keyboard operation and safe response handling across supported sizes, language and accessibility settings.
