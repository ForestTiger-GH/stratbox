# Which SORS scenarios support this amount?

**A result marked `OPTIMAL` can still contain an unresolved amount.** For a regional credit balance, match the requested mappings to the scenarios actually considered. Check the two ends of the interval before quoting the value.

This current guide covers the conditional `cbr.sors.crosswalk` calculation and workbook views in Stratbox `26.1229.1437` at revision `9340d34e`. It assumes permission to inspect the existing result. The examples below use invented balances in millions of rubles. For a reference to one of the six saved tables, start with [the SORS records guide](02-Current-SORS-records.md). Those tables alone cannot reproduce a conditional calculation.

## Contents

1. Locate the original figures and supporting views.
2. Recover the alternatives that were requested.
3. Distinguish feasibility from completion of the bounds.
4. Check which scenario supplies each end.
5. Decide what can be quoted.

## 1. Find the evidence for one balance

Preserve the workbook, result reference and request together. Read the as-of date, region code, two-digit OKVED2 class and metric. Keep the date fixed when joining rows. Class `05` is a code. Preserve its leading zero. A balance is a stock on that date.

| Question | Where to look in a conditional workbook |
| --- | --- |
| Which result did I receive? | `Audit` gives the strict model, conditional run, mapping identity and status. `Parameters` describes the strict calculation. |
| Which row reached the reader? | Look in `Regional_OKVED2` and any continuations such as `Regional_OKVED2_02`. Compare `Restored_Facts` and `Crosswalk_Facts` to distinguish earlier restorations from new conditional facts. |
| Which scenarios supplied the limits? | `include_crosswalk_bounds` adds `Crosswalk_Bounds` and `Crosswalk_Scenarios`. The latter carries the separate rows. |
| Which transfers were allowed? | `include_crosswalk_mapping` adds `Crosswalk_Edges` and `Crosswalk_Relations`. |
| Was a particular minimum or maximum solved? | `include_solver_runs` adds `SolverRuns`. Check the direction, result and attempt for this scenario and target. |

The first two groups are requested by default. The other three are optional. A missing sheet can reflect the export selection. The regional and fact views select columns. Even all five groups can leave the original settings and diagnostics incomplete.

If retained, use the native result's `strict_result`, `crosswalk_config`, `diagnostics_grid` and `audit_grid`. Compare the strict model, mapping and `crosswalk_run_id` before using its other grids. The conditional identifier depends on the strict model and settings. Two attempts can share it. Keep the original execution reference and times.

## 2. Recover the requested scenarios

Read `scenario_ids` and `scenario_policy` from the configuration. Check `configured_scenarios` and `feasible_scenarios` in the diagnostics. In a combined bound, `scenario_ids` names the contributing cases. These lists can differ.

The mapping fingerprint covers the manifest, parts, heading memberships and allowed pairs together. Both alternatives use the same files. Check the [classifier evidence](02-Current-SORS-records.md#classifier-evidence-in-a-saved-table) separately. For the 88 classes in this edition, compare the actual `mapping_edges_grid` to the [two reference maps](../../../02-What/01-Stratbox/01-Statistical-objects/10-Industry-correspondence-for-regional-credit.md#1-allowed-destinations).

| Scenario | Economic pairs | Technical pairs | Who can contribute to class 05? |
| --- | ---: | ---: | --- |
| `core` | 89 | 88 | Fuel mining and completion of settlements |
| `broad` | 117 | 88 | Both of those and other mining |

Check the pairs as well as the counts. A permitted transfer can carry zero. The same money can appear under a narrow heading and its parent. Count it once. These scenarios express assumptions about correspondence between classifications.

The direct input stage requires an optimal strict result with its source bundle intact. With a fresh strict input and no configuration supplied, the stage selects `feasibility` with `core`. An earlier model carries its settings forward unless overridden. Explicitly passing a newly constructed default configuration selects `disabled` and fails at this stage. Check for a nonempty selection of distinct known names. Policy `single` requires exactly one. Even `feasible_envelope` can mean one.

## 3. What did OPTIMAL establish?

Read the status for every requested scenario. Check the overall status against that list.

| Evidence | Overall status | Consequence |
| --- | --- | --- |
| Every case feasible | `OPTIMAL` | Inspect the actual bounds for this balance. |
| At least one feasible, every other case proved impossible | `OPTIMAL_WITH_REJECTED_SCENARIOS` when there is a rejection | Keep the rejection evidence with the feasible results. |
| At least one feasible, another unresolved | `PARTIAL` | The resolved cases alone cannot qualify the request. |
| None feasible | `INFEASIBLE` if all excluded, otherwise `SOLVER_UNAVAILABLE` when present or `INCOMPLETE` | Preserve the distinction between an exclusion and a missing answer. |

The last two rows describe stopped comparisons. The normal stages require successful feasibility on the current basis to proceed. A proved rejection can come from propagating the constraints before a solver call. Exhausting a limit or losing the solver leaves a different question open.

For each scenario read `targets_selected`, `targets_attempted`, `targets_completed` and `target_time_limit_reached`. In `feasibility` mode earlier constraints can already force one printed number. Modes `targets` and `all` can also attempt minima and maxima. A completed target requires both solves to succeed. One success can still tighten its side. A failed side can retain a valid earlier outer bound. Even a dataset assessed as complete can have cells without accepted values.

## 4. Which scenario supplied each end?

Find the balance in `scenario_bounds_grid` or `Crosswalk_Scenarios`. Require a matching row for every feasible scenario and account for every exclusion. For each row keep the lower and upper bounds, their attainment, certification and supporting relations. Compare with `crosswalk_bounds_grid` or `Crosswalk_Bounds`.

Take the smallest lower and largest upper. For either end the calculation accepts attainment by any contributing case within the point tolerance of that extreme. The default tolerance is 0.000001. Check `scenario_coverage_complete` and `bounds_certified`. If a row is missing, recover it before relying on the combination.

| Illustrative case | Lower | Upper | Both limits solved by linear programming? |
| --- | ---: | ---: | --- |
| First feasible case | 5.8 included | 6.2 included | Yes |
| Second feasible case | 5.5 included | 6.5 excluded | No, earlier certified bounds retained |
| Combined | 5.5 included | 6.5 excluded | No |

**Both individual solve flags can be true in the combined row here.** The calculation takes `lp_lower_certified` and `lp_upper_certified` from the first feasible row. The second row supplies both extremes. Reversing the inputs can change those flags while leaving the interval intact. The overall `is_lp_certified` requires certified bounds and the corresponding flag across all contributors.

For a claim about a solve, inspect each supplying row and `solver_runs_grid` or `SolverRuns`. Match the scenario, target, `MIN` or `MAX` and attempt within the same execution. Short lower and upper solve labels alone can match different scenarios. Check the solved limit against the retained bound. A successful solve may leave an earlier bound unchanged.

## 5. What can I quote?

At a publication step of one, every amount from 5.5 inclusive to 6.5 exclusive rounds to 6. With certified coverage this supports a conditional print of 6. Include the upper endpoint and 7 becomes possible under the interval rule. The print is then unresolved. An outer interval alone cannot prove that every interior amount is attainable.

For two attained ends within point tolerance the calculation takes their midpoint as a numerical point. Keep `exact_value`, `published_value` and `value_precision` distinct. For instance, a point at 5.8 and its whole-million print of 6 answer different questions. A printed zero can likewise conceal a positive balance.

Check `value_identified` and `is_final_accepted` on the combined bound. An existing primary fact can give `already_primary_fact=True` there. An identified answer then adds no new accepted fact. Keep the primary value once. For a new conditional fact match the accepted row in `crosswalk_facts_grid` or `Crosswalk_Facts` and retain the evidence layer, scenarios, date, unit and precision.

If the proof stops at an interval, report its supported limits and qualifications. If the scenario list or basis is missing, keep the visible figure labelled as received and withhold the stronger claim. Recover the original evidence before comparing a later calculation. For a claim spanning smaller portfolios, [check joint support](../../../02-What/01-Stratbox/01-Statistical-objects/10-Industry-correspondence-for-regional-credit.md#4-can-the-proposed-table-contain-the-sme-portfolio). A collection of individually feasible cells can fail that test.
