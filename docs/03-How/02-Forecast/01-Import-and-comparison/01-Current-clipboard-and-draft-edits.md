# Current clipboard and draft edits in the Forecast SDK

**Keep the workspace and document with the preview.** A proposal to replace 110 with 115 can replace 180 with 115 if a caller applies the same patch to another compatible draft at the same version. The version check can pass in both places. The first change adds 5. The second subtracts 65.

This guide covers direct use of `stratbox.sdk.forecasting.ForecastWorkspace` with its local SQLite store in Stratbox `26.1229.1437`, revision `eb397d1b`. It describes the expected behavior of the public calls on intact local drafts. The example uses text with tabs, not a workbook import. A saved local edit does not establish a shared review decision.

## Contents

1. Recover the exact draft before preparing a change.
2. Check where the headings and numbers will land.
3. Read the preview, including unchanged and rejected fields.
4. Distinguish application from a later reading.
5. Predict the next undo before asking for it.

## 1. Which draft am I editing?

Use the original authorized workspace. Check the actual store before constructing a workspace from a path. A new path can create a directory and an empty database. A document ID has meaning inside its store. Two stores can both contain document A at draft 1.

Suppose `ws` is the existing workspace. Document `A` uses the lending preset for 2027–2029 with a `base` scenario, no historical selection and an entered corporate balance of 110 for 2028 at draft 1. Check the selected draft before sending any change.

```python
from stratbox.sdk.forecasting import CellKey, parse_period

document_id = "A"
key = CellKey("corporate", "base", parse_period("2028"))
before = ws.load(document_id)
print(before.id, before.title, before.version)
print(before.entered.get(key), before.note, before.rules.version)
```

Check the indicator, scenario, year, unit, earlier entry and any assumptions that matter to your decision. In this preset the balance is in RUB. An absent entry can have a calculated value. Inspect `ws.evaluate(document_id).cells.get(key)` for the effective result, its origin and any alternate. Evaluation reads the document again. Compare its document version with the one you inspected if another writer may be active.

**Keep the store, ID, version, original text, chosen convention and the intended change together.** A cell key names an indicator, scenario and period. The patch carries an expected counter and proposed edits. It can also carry a note, rules and input errors. It has no field requiring the store, original document ID or the 110 you saw. Even a matching ID and counter in a copied store cannot establish that the draft is the one you reviewed.

## 2. Where will the values land?

The following example prepares a preview. The text contains a corner label, a year and one row. The call does not save the change.

```python
text = "Series\t2028\ncorporate\t115"
proposal = ws.preview_headings(
    document_id, text, scenario_id="base", locale="en-US"
)
print(proposal.patch.expected_version, proposal.applicable, proposal.skipped)
for change in proposal.changes:
    print(change.key, change.kind, change.before, change.after)
for item in (*proposal.errors, *proposal.findings):
    print(item.code, item.row, item.column, item.cell_key, item.blocking)
```

Under the stated assumptions expect one replacement on the base corporate balance in 2028, from 110 to 115, at expected version 1. There are no skipped fields. A draft missing its other required balances can still have this applicable preview.

### Headings or positions

- `preview_headings` reads tab-separated text. The first field of the first row is a corner. The later fields select periods. The first field of each data row selects an indicator. The scenario comes from the call. A column for 2028 followed by 2027 addresses those years in that order.
- Use an exact indicator ID or a unique title. A matching ID takes precedence. Titles ignore case. A row using `corporate` and another using `Corporate lending` resolve to the same indicator in this preset and conflict. An ambiguous title can also produce `forecast.heading_duplicate`.
- Use a year, quarter or month such as `2028`, `2028-Q1` or `2028-03`. Quarter letters ignore case. Thus `2028-q1` and `2028-Q1` conflict, even if a data field is empty. The indicator must allow the period. If facts are present, an entry for a period ending on or before their cutoff is protected.
- `ws.preview_rectangle(document_id, "115", scenario_id="base", indicators=("corporate",), periods=(parse_period("2028"),), locale="en-US")` instead uses the supplied destinations. Supplying the headed block instead of the single value would exceed this rectangle.

### Number conventions

Choose the convention from the source. A valid number can be a thousand times the intended amount.

| Text | Under `ru-RU` | Under `en-US` |
| --- | --- | --- |
| `1,234` | 1.234 | 1234 |
| `1 234,50` | 1234.50 | Invalid |
| `1,234.50` | Invalid | 1234.50 |
| `7,5%` | 0.075 on a ratio row | Invalid |
| `7.5%` | Invalid | 0.075 on a ratio row |

The comma-decimal convention also accepts nonbreaking and narrow nonbreaking spaces as grouping separators. Grouped digits after the first group must occur in threes. Both conventions accept a typographic minus. Exponential notation is outside this text format. A percent suffix divides by 100. The paste accepts it only on a row with unit `1`. A syntactically valid percentage on the corporate balance row gives `forecast.unit_mismatch`.

## 3. Why is the preview different from the source?

Read the keys and before and after values even when the change count looks right. With two year headings and one valid changed amount in the first year, the following endings differ. The examples show the value fields after the indicator label. Each `\t` denotes one tab.

| Value fields | Effect on the preview |
| --- | --- |
| `115` | The absent second field contributes neither a change nor a skip. |
| `115\t` | The explicit empty second field is skipped. |
| `115\t0` | Zero is a supplied amount subject to the ordinary checks. |
| `115\t\t` | The third field exceeds the two headings. The row is rejected before its blanks are counted. |

A pasted blank leaves an earlier entry in place. To propose its removal explicitly, use a `CellEdit(key, None)` inside a `ForecastPatch` with the inspected expected version and check it with `ws.preview_patch(document_id, patch)`. Both types are available from the module imported above. A calculated result may remain visible after removal.

An unchanged decimal entry also counts as skipped. The comparison uses the decimal sign, digits and exponent. Replacing entered `115` with `115.0` can count as a replacement even though the amounts compare equal. A fresh preview of the extracted patch alone cannot reconstruct skipped clipboard blanks that never became edits.

| What you see | Next decision |
| --- | --- |
| An error beside several plausible changes | Withhold the whole patch. Correct the source or selection and preview again. |
| `forecast.heading_unknown` or `forecast.heading_duplicate` | Inspect the supplied labels and their resolved IDs or periods. |
| `forecast.clipboard_bounds` | Count actual fields, including trailing tabs, and check the destination size. |
| `applicable` true with blocking findings | The draft change can be applied. Inspect the resulting calculation before expecting to seal. |
| A different scenario, counter, before amount or document | Stop and obtain a fresh preview for the intended basis. |
| No changed cell | Check skips and any separate note or rule change before claiming nothing would change. |

For a valid candidate inspect `proposal.evaluation.document`, its entered values and `proposal.evaluation.cells`. The latter describe the effective calculation. A missing evaluation is insufficient for this check.

If one cell has several findings, [inspect every rule for that coordinate](../02-Calculation-and-revision/02-Current-forecast-rule-checks.md#2-what-did-the-calculation-use) on the candidate before applying the patch.

## 4. What was saved?

The write call is `ws.apply_patch(document_id, proposal.patch)`. Use it only after confirming the intended change against the same workspace and document. It reassesses the supplied patch against the named draft. The local store checks that document's counter on a changing save and records the new draft and its history together. A compatible change to another draft with the same counter can pass its own checks. The store cannot tell that you reviewed a different draft.

In the example, a successful replacement returns draft 2 with 115. A second changing proposal made against draft 1 is stale. An identical entry proposed afresh at draft 2, with no other changes, can leave the counter at 2. A note-only change can advance it. The draft's ability to seal is a separate check on the evaluated result.

On `forecast.version_conflict`, load the intended document again and compare the current entry, note and calculation with the proposed change. Obtain a fresh preview. Simply changing the expected counter discards the comparison you needed.

If the return is lost, inspect `ws.load(document_id)` at the original store. Compare the saved entry, note, rules and counter with both the prior draft and the intended result. With the local repository and authorized access, `ws.repository.load_version(document_id, 2)` inspects the specific historical draft in this example. A later reading may already show a different writer's update. Matching content alone cannot identify who wrote it. Avoid a blind repeat or undo while the subject is uncertain.

## 5. What will a second undo do?

A local undo reads the preceding draft and applies an inverse change at the **current** counter. A changed result receives the next counter. The next undo then looks back one position from there.

Consider a separate version of the example in which the change to 115 also adds a paragraph N in the same patch.

| Action | Draft version | Entered 2028 balance | Note |
| --- | ---: | ---: | --- |
| Create | 0 | absent | empty |
| Enter the original amount | 1 | 110 | empty |
| Replace the amount and add N | 2 | 115 | N |
| Undo against version 2 | 3 | 110 | empty |
| Undo against version 3 | 4 | 115 | N |

Before calling `ws.undo(document_id, expected_version=2)` in that situation, inspect the current draft and the immediately preceding one. Calling again with 2 after success conflicts. Calling against 3 can bring back the 115 and the paragraph. To recover a much earlier entry, inspect the intended historical version and review a new change against the actual present draft. Repeated undo is unsuitable for walking that history. A direct undo at zero gives a version conflict.

For an existing seal or a received workbook use [the local revision guide](../02-Calculation-and-revision/01-Current-local-forecast-revisions.md). For a panel instead of direct calls use [the Windows editor guide](../../04-Desktop/03-Editing-and-inspection/01-Current-forecast-editor.md), which has its own version and control choices.
