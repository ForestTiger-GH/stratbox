# Pasting a range into a draft

**A matching total can conceal two wrong cells.** Reconstruct the correspondence and conversion before applying the range. Check the actual changed positions afterwards.

**Target Desktop procedure.** For authorised imports and edits of working tables in Windows, including personal forecast drafts.

## Contents

1. Locate the editable positions.
2. Resolve precision and units.
3. Reconcile exceptional cells.
4. Choose the permitted edit.
5. Review and recover the result.

## 1. Where will the values go?

**A1 · Identify the editing basis.** Under [PE-01](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#1-source-and-destination) locate the document, working copy, scenario, revision and sheet or table. Check eligibility at each position. Historical observations, protected totals and approved figures retain their restrictions inside a range.

For [PE-02](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#1-source-and-destination) preview the mapping by row meaning, measure, period and unit. Separate headings from observations, items from subtotals and hidden columns from absent periods. If June moves one column to the right, follow [the intended position](../../02-Forecast/01-Import-and-comparison/07-Following-a-position-through-table-changes.md). If correspondence is ambiguous, leave the affected mapping open.

## 2. Why do the first amounts agree?

**A2 · Test the interpretation with a second value.** Under [PE-03](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#2-what-values-will-enter) preserve the entered notation, signs, separators and precision. Compare two decimal-comma figures in billions with the target in millions.

| Source | Interpret then multiply by 1,000 | Delete the comma and keep the digits |
| --- | ---: | ---: |
| 0,438 | 438 | 438 |
| 1,5 | 1,500 | 15 |

Resolve ambiguous grouping explicitly. Check whether 5% describes a rate or a change, and whether a rise from 5% to 6% is wanted as one percentage point or 20% relative growth. Show the destination precision, stage and tie rule. At one decimal place, rounding exact 1.25 to nearest with ties to even gives 1.2. Ties away from zero gives 1.3. Require a decision before a material loss.

## 3. What does a blank mean?

**A3 · Assign an action per target.** For [PE-04](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#2-what-values-will-enter) distinguish keeping the value, clearing it, entering zero, recording a missing observation and writing literal text. Flag formulas, derived values and external references. A paste supplies no authority for external refresh, computation or disclosure.

Under [PE-05](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#3-extent-of-the-change) check duplicates, colliding targets, merged areas, unmapped entries and range overflow. In a three-by-four rectangle set aside two protected cells and one different ambiguous figure. Nine eligible cells remain.

## 4. Which positions will actually change?

**A4 · Decide before applying.** For [PE-06](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#3-extent-of-the-change) show replacements, omissions and reversal limits. Revise the mapping, cancel, apply an admissible whole edit or explicitly choose a permitted subset. In the example the whole edit remains blocked. After interruption establish which target writes succeeded, failed without change or remain unknown before another attempt.

## 5. What can I submit or undo?

**A5 · Compare against the selected prior revision.** Under [PE-07](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#4-after-the-edit) visit changed cells with their period and row, inspect rounding, totals, outstanding recalculation and exceptions. Raising 40 to 43 and lowering 60 to 57 preserves 100. Verify both edits. Identify later work that undo would affect.

For [PE-08](../../../02-What/04-Desktop/02-Interactive-operations/04-Editing-and-pasting-tables.md#4-after-the-edit) distinguish editor, saved draft, submitted revision, decision and released copy. A reviewer can [export the selected submission](07-Exporting-and-printing-a-comparison.md) at 110 while a local draft shows 115.

**FIXED.** The expected mapping, eligible positions, actual writes and subsequent document decisions remain independently inspectable.

**BOUNDED_OPEN.** Offer whole edits or expressly authorised subsets. Move June, hide July and interrupt before the last eligible position.
