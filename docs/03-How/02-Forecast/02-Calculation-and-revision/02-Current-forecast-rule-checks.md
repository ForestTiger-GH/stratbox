# Why a forecast cell still has an error

**Check every rule for the same indicator, scenario and period.** Choosing a calculated annual balance can explain a disagreement with a manual entry while leaving a separate error against the December close. The next calculation may already show a number.

This guide covers local evaluations and ordinary XLSX exports in Stratbox `26.1229.1437` at `9340d34e`. Start with a received workbook or an authorized Python workspace. The examples distinguish what the current evaluator returns, whether the workspace would allow a local seal and what a saved copy proves.

## Contents

1. Locate the checks behind a displayed amount.
2. Recover the entry, calculation and other rules.
3. Explain two different discrepancies on one balance.
4. Trace a value past a missing input.
5. Check the arithmetic and the tolerance.
6. Decide whether the result can be used.

## 1. Which checks belong to this amount?

On `Basis`, take the document ID, draft counter and full revision ID from B3, B5 and B6. For a draft, B6 is empty. Follow the [revision lookup](01-Current-local-forecast-revisions.md#1-which-revision-did-i-receive) if the edition is in doubt. Keep the original file.

On `Forecast`, match scenario, indicator, unit and period. The first two columns use titles. On `Calculation trace`, look for the technical coordinate, such as `corporate / base / 2027`. Check the origin, rule, inputs and alternate. A retained entry can have no calculation attached. A missing trace row can reflect export filters. If two titles or printed labels could identify the same cell, recover the actual keys before attributing the result.

On `Checks`, keep **all** the matching rows. Column A is the coordinate, B the severity, C the code and D the rule ID. E through G give the difference, tolerance and precision when supplied. H and I list required and present inputs. Two discrepancies on this coordinate can have different rules and consequences. A required cell can also have an error with no rule ID.

Inspect the remaining rows before judging the document. These checks cover the full evaluation even if only one scenario appears on the first sheet. The [Windows editor](../../04-Desktop/03-Editing-and-inspection/01-Current-forecast-editor.md#3-what-would-the-edit-change) omits informational findings from the main pane and leaves out the rule ID there. An empty pane cannot establish full input coverage.

## 2. What did the calculation use?

With permission to inspect the original store, use an existing `ForecastWorkspace` named `ws` and the complete `revision_id`. The current public entry is `stratbox.sdk.forecasting` inside the library. These calls read the saved revision and calculate from its stored content. They do not update a draft.

```python
from stratbox.sdk.forecasting import CellKey, parse_period

result = ws.evaluate_revision(revision_id)
doc = result.document
key = CellKey("corporate", "base", parse_period("2027"))
print(doc.id, doc.version, result.revision_id, result.can_seal)
print(doc.entered.get(key), result.cells.get(key))
for rule in doc.rules.rules:
    if rule.output == key:
        print(rule.id, rule.purpose, rule.authority, rule.method)
        for operand in rule.inputs:
            print(operand, result.cells.get(operand))
for item in result.findings:
    if item.cell_key == key or item.blocking:
        print(item)
```

For a live draft start with `result = ws.evaluate(document_id)` instead. Check the returned document and counter. A later draft may already contain changes. For an unapplied [preview](../01-Import-and-comparison/01-Current-clipboard-and-draft-edits.md#3-why-is-the-preview-different-from-the-source), inspect its evaluation separately.

The entry belongs to the document. The cell in the evaluation supplies the value available to later rules. A successful calculation can leave both an effective value and an alternate. A rule whose purpose is `validate` compares the available value with another calculation and leaves the value in place. Its result need not appear on the cell itself. Inspect the rule list even when the findings are empty.

## 3. Why are there two differences?

Consider a one-year lending forecast for 2027 with `entered_growth` including `corporate`. In the base scenario the saved corporate balance for 2026 is 100 RUB. The author enters 0.10 growth, an annual balance of 108 RUB and a December balance of 111 RUB. Assume the required retail balance is present and all other mandatory checks succeed.

The level calculation gives 100 × (1 + 0.10) = 110. December supplies 111 to the fourth quarter. A second rule checks the annual result against that quarter. Both comparisons here have zero tolerance.

| Authority on the level calculation | Effective annual balance | Level difference in RUB | Closing difference in RUB |
| --- | ---: | --- | --- |
| `compare` | 108 | 108 − 110 = −2, error | 108 − 111 = −3, error |
| `entered` | 108 | 108 − 110 = −2, warning | 108 − 111 = −3, error |
| `derived` | 110 | 108 − 110 = −2, warning | 110 − 111 = −1, error |

Find `base.corporate.2027.level` and `base.corporate.2027.close` on the same key. The authority control selects the calculation only. In every row the closing error prevents a workspace seal. A second use of the same control cannot waive the check.

Confirm what each figure was intended to represent. If the correct December balance is independently established as 110 and the level calculation governs, a fresh evaluation can clear the closing discrepancy while retaining the −2 warning. Preserve the earlier version and the basis for any edit. With the ordinary preset where corporate growth is calculated from levels, the closing rule itself can supply the annual level. Check the rule purposes before using this example.

## 4. How can a value survive a missing input?

In a different draft, remove the growth entry and leave the manual 108. The level calculation requires its inputs. With `derived` selected it reports `forecast.missing_base` as an error. The initial entry can remain in the evaluated cells. A separate closing check can still compare 108 with 111. Neither that subtraction nor a visible 108 proves that the growth calculation succeeded.

| Finding | What to inspect next |
| --- | --- |
| `forecast.primary_missing` | Check whether entered authority requires an entry, a validation lacks a value to check or the document requires the output itself. |
| `forecast.missing_base` | Compare the input lists. Derived authority needs the inputs. A required rule also needs them unless an existing entry explicitly governs. Other missing comparisons can be informational. |
| `forecast.rule_period_invalid` or `forecast.unit_mismatch` | Check the declared periods, scenario and units before replacing any amount. A missing month in the rule differs from an absent value for a correctly declared month. |
| `forecast.cycle` | Follow the calculation inputs upstream. A dependent waiting on a cycle can receive the same code. Independent cells can still calculate. |
| `forecast.weight_invalid`, `forecast.zero_denominator` or `forecast.arithmetic_failed` | Inspect the operands and the rule's blocking setting. A warning can coexist with an unavailable calculated alternative. |

For a disputed downstream value, repeat the inspection on each input key until you reach the entries and historical values that supplied it. Record the first unsupported step. Keep any result relying on that step out of a claim that the calculation succeeded.

## 5. Did the amounts agree?

For a discrepancy, subtract the rule result from the value being compared. Take the larger of the absolute allowance and the relative allowance times the magnitude of the rule result. A difference of zero produces no discrepancy. A nonzero difference exactly on the limit is informational. Beyond the limit, an unresolved blocking comparison gives an error. A chosen authority or a nonblocking comparison gives a warning.

For example, with 105 against 100 and a relative allowance of 0.05, the allowed difference is 5 if the absolute allowance is zero. At 105.001 the difference exceeds it. Both entries can display as 105.00. Recover the evaluated numbers before checking the boundary.

Read `doc.rules.precision` or B9 on `Basis`. Calculation uses 16 to 1,024 significant digits, normally 50, rounding ties to even. For a flow sum, inspect the **declared input order**. With 16 digits, adding 10,000,000,000,000,000 then 1 then −10,000,000,000,000,000 yields zero. Cancel the large terms first and the answer is one. Both orders can cover the same three months. Compounded growth instead follows calendar order. Workbook decimal places control separate display rounding, with halves rounded away from zero.

## 6. What does a seal establish?

The ordinary workspace seal checks the current draft counter and blocks on any error in the evaluation. An informational finding or warning alone permits that step. A stored revision identifies authored content. The local storage check compares the draft and version. The workbook writer evaluates again and labels the subject as a draft or revision. **The word `sealed` on a workbook does not certify the outcome of an earlier evaluation.**

If a sealed copy shows an error, keep the copy and [verify its receipt](01-Current-local-forecast-revisions.md#5-did-the-export-finish). Compare the full revision, original evaluation evidence if available, software version, rule set and present findings. Ask which route produced the revision. An unresolved conflict leaves the earlier eligibility unconfirmed. A clean recalculation today establishes only the present result on those saved inputs. Approval and delivery each require separate evidence.
