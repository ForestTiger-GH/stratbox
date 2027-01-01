# Redrawing a view during an edit

An analyst types `10,5` for October X while looking at the August fit. The display changes before confirmation. **The analyst must be able to recover the exact pending entry and decide what it means in the intended scenario.**

**Target definition TK-1.** Proposed continuity of an edit through redraw, language change, replacement or loss of a presenter. This covers the application while it holds the draft. Recovery after abrupt loss depends on the actual custody offered.

## Contents

1. Which value is provisional?
2. Can the entry move with the view?
3. What if graphics disappear?
4. How is control returned to the user?

## 1. Which value is provisional?

**TK-01 · Context.** Distinguish entered text, interpreted candidate, last accepted assumption and value used for the displayed prediction. Identify scenario, date, measure, unit, notation, applicable precision and editing basis. An incomplete sign or decimal separator must remain distinguishable from an empty field or zero.

**TK-02 · Timing.** A redraw for August can finish after the October edit began. Keep the newer text, selection, editing position and any unresolved warning available. Displaying an earlier accepted value must not commit, erase or appear to validate the newer text. A request to use it requires a [separate decision](09-Chart-gestures-and-calculation-requests.md).

## 2. Can the entry move with the view?

**TK-03 · Compatible change.** A change of size or drawing method can keep the draft when the same target, interpretation, revision basis, rights and ability to continue editing survive. Preserve the literal `10,5` even if an equivalent confirmed number would be printed as 10.50. Formatting can discard evidence about an unfinished entry.

**TK-04 · Renewed review.** A new scenario using X, a relabelled factor with different units or a changed decimal convention can invalidate the transfer. Identify the old reading, proposed destination and uncertainty. Require a renewed choice before applying an affected value. Preserve a safe way to return, correct or discard within current rights.

## 3. What if graphics disappear?

**TK-05 · Alternative.** A table can retain the August observations and their roles while the graphical view is unavailable. Establish whether it can also receive the exact October edit. When it cannot, offer authorised draft recovery or a decision on loss before a deliberate replacement. A table-only offer cannot promise an image action.

**TK-06 · Coordinated reading.** On replacement ensure visible labels, accessible names, spoken values, tooltips, focus and active commands refer to the current content. Withhold an affected command while the associations disagree. Invalidate an old point's explanation even when the new point occupies the same place. Apply [KB-02 through KB-04](07-Keyboard-access-and-visual-feedback.md).

## 4. How is control returned to the user?

**TK-07 · Failure.** If the proposed view fails, identify any remaining usable view, the held entry and the operations still available. Keep a refused image copy distinct from a request to create a file. A fallback requiring additional disclosure needs a new, informed choice under [XP-02](../03-Result-and-draft-visibility/12-Export-print-and-handover.md).

**TK-08 · Departure.** Distinguish continuing, explicitly discarding, retaining where offered and losing a volatile edit. On return distinguish recovered text from a committed change and from a calculation already accepted elsewhere. Apply [DW-05](../01-Local-and-connected-workspaces/01-Windows-work-and-client-exit.md) to exit and [PE-03 and PE-08](04-Editing-and-pasting-tables.md) if the proposal reaches a forecast document.
