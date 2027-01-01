# Checking a seasonal adjustment in the current Python SDK

**A successful adjustment can return every value unchanged.** Check the submitted periods, the method and the evidence behind the returned flags before interpreting the result. If you already have an adjustment, start with section 4. Checking that object and requesting a fresh estimate are different actions.

This guide covers the standard Stratbox library `26.1229.1437` at revision `37f2f056`. It follows the Python definitions and the expectations of the supplied examples. It makes no claim that a numerical method is installed, that an estimate is statistically appropriate or that the caller may send data elsewhere. The examples describe separate decisions. Stop at the first unmet condition.

## Contents

1. Decide whether the source has already supplied the estimate.
2. Establish the series and the dates you meant to submit.
3. Inspect the provider and request one estimate.
4. Check an existing adjustment and its diagnostics.
5. Account for a table of results.
6. Find out what was actually retained.

## 1. Decide whether the source has already supplied the estimate

Check the loaded library with `stratbox.__file__` and `stratbox.__version__` after importing `stratbox`. If the import or catalogue is unexpected, [identify the active copy and action](../01-Discovery-and-preparation/01-Current-action-discovery.md) before relying on any result. Keep the original selection, its source and issue and any existing result together.

For a Bank of Russia statistics row from the relevant spreadsheet reader, inspect the row's `dimensions`. Check `source_series`, `source_sheet`, `source_hierarchy`, `measure_basis` and `seasonal_adjustment` together. This reader uses a sheet-name marker for seasonal treatment. For survey tables it takes the treatment from the matched table role instead. A role ending in `.sa` designates `adjusted`. The survey qualification check can report `cbr.survey.adjustment_conflict` if the dimension disagrees with that role.

If that is the published series you wanted, verify the role and issue against the source and use the reported row as such. You need no local fit for that choice. Stop on a conflict. An unmatched role, an absent marker or an identical amount alone cannot establish what the publisher did. Check other readers on their own terms. Preserve any separate local estimate under its own method and input.

## 2. Establish the series and the dates you meant to submit

Begin with an authorised `SourceDataset` named `data` and an open `StrategyBox` client named `box`. If you already have an eligible `TimeSeries`, go straight to the date checks below. If you are opening a client, read the provider precautions in section 3 first. A caller starting from `command.dataset.query` needs the appropriate reader, `reference` and `query`. On success take its `observations` output and check the returned population. No query is needed for an existing dataset.

The following preparation assumes an illustrative field `metric` with value `credit`. Substitute your actual selection. A preparation call submits work. Run it only for an intended, permitted selection.

```python
prepared = box.invoke(
    "command.timeseries.prepare",
    inputs={"observations": data},
    parameters={"selection": {"metric": "credit"}},
)
if prepared.outcome != "succeeded":
    raise RuntimeError(prepared.diagnostics)
series = prepared.output("series")
selection_assessment = prepared.output("assessment")
```

Preparation matches all selected fields by equality and requires exactly one combination of grouping values. The default combination includes metric, subject namespace and subject, unit, scale, perimeter, measure kind, frequency, period kind, basis, value basis, dimensions, legal kind, currency, portfolio, activity, bank, sex and age. Period is separate. If the selection is empty or two currencies remain, look for `timeseries.unique_grain_required`. Inspect the actual rows and coordinates. Narrow the selection only when the narrower meaning is intended.

Rows are sorted by the **text** of the period. If the resulting tuple equals the original rows, the original dataset is used. Even a change of order can take the selection through history projection. In that branch the selection assessment becomes partial, recorded observations of coverage are cleared and native material is dropped from the selected dataset. Projection can fail. Keep the unaltered source and check `series.coordinates`, `series.lineage`, `series.source_uses` and the selection assessment before continuing.

### Check the date grid separately

Compare `series.periods` and `series.values` position by position with an independently known schedule and source. For January through June a five-value sequence can be missing June or have lost March. A start date and a count cannot tell you which. Check the first and last close, the meaning of each label, order, duplicate economic dates and gaps. Directly supplied series can have distinct labels in the wrong order. The same March represented as a month label and a closing date can also evade a check on literal uniqueness.

The constructor checks equal lengths and distinct labels. The separate [period conversion](01-Current-quarterly-workflows.md) has calendar checks. The adjustment operation does not call that conversion. A missing row is different from a row with a missing value.

| Observation | Check before trying again |
| --- | --- |
| `timeseries.invalid_periods` | Compare label count, value count and repeated labels. Recover original associations before any sorting or repair. |
| `timeseries.semantics_required` | Check unit, frequency and measure kind. Their presence alone cannot establish economic comparability. |
| `timeseries.insufficient_history` | Check the effective minimum against supplied positions. The local fallback is one. |
| `timeseries.missing_values` | Look for `None` with the default rejection of missing values. Inspect the expected grid for absent rows separately. |

For a count check on its own, `command.timeseries.validate` takes `series` and admits a positive integer `minimum_periods` in its parameters. Its successful handler returns a fresh `assessment` with default status `unknown`. Keep that apart from `selection_assessment`. A six-position minimum will miss a substitution of July for June. Resolve dates and economic basis before estimating.

## 3. Inspect the provider and request one estimate

Check the [provider discovery choices](../../06-Plugins/01-Discovery-and-activation/01-Current-provider-discovery.md) before opening a fresh client. A caller with an authorised, compatible implementation named `estimator` can supply it in `StrategyBox(providers={"seasonal_adjustment": estimator})` from `stratbox.sdk`, keeping the client open for the work. The standard local factory examined here does not provide this role. A declaration in the catalogue cannot supply it. If the method or its terms are unknown, stop before submitting the series. Existing material can still be inspected.

For one identified series, prepare the operation on the open client. This snippet stops at inspection.

```python
plan = box.prepare("operation.timeseries.adjust", inputs={"series": series})
report = box.preflight(plan)
print(report.status, report.truncated, report.required_providers)
for check in report.checks:
    print(check.phase, check.code, check.status, check.conditional)
```

On a preparation exception, check the selected action, inputs, client and catalogue first. Inspect `report.diagnostics` on a blocked or incomplete assessment. Do not proceed on a truncated report or with a blocking check on the intended path. Inspect conditional checks even when the report is admissible. A deferred provider resolution leaves actual availability open. See [provider operation checks](../../06-Plugins/01-Discovery-and-activation/02-Current-provider-operation-checks.md) for what the report can establish. Output acceptance normally remains deferred until execution.

The operation declares no caller parameters of its own. The separate validation and adjustment commands admit `minimum_periods`. Setting it on an earlier validation does not change this plan. Recheck the intended input, actual provider, data access, costs and permission to proceed. When the held plan is the one you intend to run on this client, the following is the submission step.

```python
result = box.run(plan)
if result.outcome != "succeeded":
    raise RuntimeError(result.diagnostics)
adjustment = result.output("adjustment")
diagnostics = result.output("diagnostics")
```

The operation requests validation, estimation and diagnosis. Estimation validates again, then asks the `seasonal_adjustment` provider for `adjust(series, settings=..., checkpoint=...)`. The callback allows cooperative checks. It gives no guaranteed stop time. A new `box.invoke` of the action prepares and submits another request. Use it as an alternative to the held-plan route, never as an inquiry into that run.

## 4. Check an existing adjustment and its diagnostics

If you have the result from section 3, examine `adjustment.original`, `adjustment.adjusted`, `adjustment.method`, `adjustment.input_identity`, `diagnostics.checks`, `diagnostics.findings` and both assessments. Preserve the request and compare the original series to what you intended. The adjusted amounts are in `adjustment.adjusted.values`. Check their periods before comparing the numbers.

If you instead receive a previously produced `TimeSeriesAdjustment`, the distinct command `command.timeseries.diagnose` takes `inputs={"adjustment": adjustment}`. Use its `diagnostics` output only after checking the command outcome. This command declares the provider as optional. Its handler validates the supplied object and returns the contained diagnostics. It neither requests another fit nor recomputes seasonal statistics. This path has no independent submitted series to compare against.

| Check or finding | What it establishes here | What to investigate |
| --- | --- | --- |
| `timeseries.typed_adjustment_required` | Expected a typed adjustment and `AdjustmentDiagnostics`. | A raw array or a dictionary with values alone is insufficient. Verify the provider return type. |
| `timeseries.adjustment_input_mismatch` | Check the method name, the original series identity and the identity on the diagnostics. Estimation additionally compares with the submitted series. | A self-consistent estimate for a different request can survive the standalone internal check. Recover the actual submission. |
| `timeseries.adjustment_semantic_mismatch` | The returned series must agree on periods, frequency, coordinates, unit and measure kind. | Both can share a wrong calendar. Repeat the independent date check. |
| `timeseries.adjustment_invalid_values` | The adjusted values must match the original length and be present and finite. | Investigate missing or invalid values and any earlier failure to interpret their type. Keep the failed attempt separate. |
| `timeseries.diagnostic_checks_required` or `timeseries.diagnostics_not_admitted` | The diagnostic object needs a nonempty mapping of Boolean checks. The configured required set must be nonempty and all its entries present and true. | The defaults are `residual_seasonality` and `outlier_policy`. Inspect additional false checks even if they fall outside that set. |
| `timeseries.adjustment_not_admitted` | The adjustment and diagnostic assessments must both be complete. | Check status, expected members against observed members and any coverage status. Empty expected and observed lists can satisfy the subset test. |

Treat these as causes to investigate, since preparation or a higher-level check may report a different failure first. Completeness here is tested on the two enclosing assessments. It does not by itself establish complete evidence for each underlying series.

A useful check on interpretation comes from the supplied synthetic example. Its provider returns the original six values as the adjusted values and supplies the two true flags. Its assertions expect success. That example exercises the return contract. It cannot establish the use of X-11, SEATS, a particular calendar or even the existence of measurable seasonality. If you cannot establish what was estimated and why the findings support this use, keep the object for inspection and withhold the statistical claim.

## 5. Account for a table of results

For a dataset containing many series the action name is `operation.calculation.apply_table`. In this version it partitions the table and applies **seasonal adjustment** per series. It is not a general choice of arbitrary formula. Confirm the full scope and provider before entrusting the table.

1. Establish the groups due from the input. If authorised to inspect the partition separately, use `command.timeseries.partition` with input `dataset` and inspect `items` after success. The grouping precedes preparation inside each group. A selection that eliminates all rows in a group can fail the one-group requirement. An empty grouping at the function level yields no items. Neither case establishes a successful full-table result.
2. For the actual table operation use input `table`. Its declared parameters are `window`, `max_items` and `completion`. Check the chosen limits and whether completion calls for `all_selected` or `eligible_subset`. Inspect the prepared request as in section 3 before authorising execution. The separate partition command's `selection` is not a parameter on this operation.
3. Inspect the overall outcome and execution diagnostics first. For available outputs inspect `outcomes` for member ordinals and statuses and `results` for adjustments. Match each adjustment's original coordinates, identity and dates with the intended series. Each carries its own diagnostics. There is no separate top-level `diagnostics` output port on this table operation. Do not equate array length or the next visible position with the requested group.
4. In the synthetic example with credit and deposits, the single request uses credit. The table request covers both groups and expects successful ordinals 0 and 1. Together the assertions expect three estimates, two for credit and one for deposits. A successful single result cannot certify the deposits group. If an outcome or its association is missing, withhold the corresponding claim and any dependent total.

## 6. Find out what was actually retained

For `scenario.analysis.prepare`, inspect `calculation` and `formation` together before expecting a product.

| Selection | Consequence at recipe selection |
| --- | --- |
| Analysis with `operation.timeseries.adjust` | Supply `series`. The two declared outputs are `adjustment` and `diagnostics`. Supplying only `dataset` does not prepare a series. |
| Analysis with `operation.calculation.apply_table` | Supply `table`. The recipe can use `dataset` for that input when `table` is absent. The outputs are `results` and `outcomes`. |
| `formation="retain"` with either calculation | Neither calculation exposes an output named `dataset`. The recipe requires it and raises `analysis.product_requires_dataset_result` if reached. A destination cannot create that output. |
| `formation="managed"` with a calculation selected | This choice is rejected with `product.requirements_invalid`. It cannot turn the adjustment into a managed product. |

Without a calculation the ordinary analysis branch validates a dataset. Removing the calculation to obtain a retainable dataset changes the requested work. It cannot prove the adjustment was saved.

After an interruption keep the original inputs, plan identity, method, diagnostics, available outputs and any actual record of effects together within your permissions. Check the original client or provider's available evidence before authorising more work. A lost reply leaves completion open. A reported failure can follow a provider call. If no independent evidence remains, say which estimate, effect or saved copy is unknown. A fresh estimate can use different inputs or settings and incur new costs. For material already saved through a supported route, use the [checks for an existing result](../07-Monitoring-and-recovery/02-Current-retained-result-checks.md) only within that route's scope.
