# Editing and pasting tables

The analyst can see **where the values will go and what they will mean** before a bulk change. Matching the displayed total does not establish that the individual cells, period headings or units are right.

**Target definition PE-1.** Proposed Windows table editing for eligible drafts, including forecasts. The document owner decides whether a revision may be changed under [FC-04](../../02-Forecast/01-Documents-and-scenarios/01-Forecast-ownership-and-independent-use.md). A delivered statistical workbook does not become an editable source by opening it.

## Contents

1. Identify the source and destination.
2. Interpret the values.
3. Control the extent of the edit.
4. Compare the result and continue.

## 1. Source and destination

**PE-01 · Editing basis.** A user can tell which document, sheet or table, scenario and revision they are inspecting and whether they can edit it. Identify any local working copy. A protected total, historical observation or approved revision retains its restrictions when reached through a range selection.

**PE-02 · Mapping.** For a pasted or imported range make the proposed row, measure, period and unit correspondence inspectable. Distinguish a period heading from a value, a subtotal from an item and a hidden column from an absent one. If a column moves from June to July, preserving its screen address alone cannot preserve the edit.

## 2. What values will enter?

**PE-03 · Interpretation.** Show the source notation, applied interpretation, conversion and destination precision for material ambiguities and exceptions. Distinguish a decimal separator, a grouping mark, a sign, a percent, a percentage point and a scale in thousands or millions. Require a choice when plausible interpretations give materially different answers. Preserve the entered precision and make any rounding stage and tie rule inspectable before applying a lossy conversion.

An amount written as `0,438` billion with a decimal comma means 438 million. Reading the digits as 438 and neglecting the scale change also gives a displayed 438. Compare a second amount, `1,5` billion. The correct result is 1,500 million. Merely deleting the comma would give 15. The first apparent match cannot settle either choice.

**PE-04 · Special cells.** Distinguish preserving a cell, clearing it, entering zero, recording a missing observation and entering literal text. Identify formulas, derived cells and external references where they affect the edit. Pasting content cannot silently authorize a new calculation outside the document, a link to another source or disclosure to another party.

## 3. Extent of the change

**PE-05 · Conflicts.** Expose duplicates, conflicting targets, merged or protected areas, unmapped entries and any part outside the intended range. For a three-row by four-period paste with two protected targets and one other unresolved value, distinguish twelve proposed positions from the nine eligible ones. A whole-range action cannot report completion from those nine.

**PE-06 · Apply or decline.** Give the user a choice to revise the mapping, cancel, apply an admissible whole edit or expressly accept an allowed subset. Make clear what will be replaced, kept or skipped and whether reversal will be possible. After interruption, distinguish confirmed changes and unchanged cells from any unknown effects before offering another paste.

## 4. After the edit

**PE-07 · Review.** Show what changed against the selected prior revision. Include affected totals, precision loss, dependent cells awaiting calculation and unresolved exceptions. A user can return to an affected cell with its row and period meaning. Show whether undo remains available and which later edits it would affect.

**PE-08 · Document boundary.** Distinguish a local edit, a saved draft, a new submitted revision, a decision on it and a released copy. When a table shows 115 in a draft and 110 in the selected submission, identify which value an export would carry. A reviewer can keep the earlier submission selected without adopting the local correction.
