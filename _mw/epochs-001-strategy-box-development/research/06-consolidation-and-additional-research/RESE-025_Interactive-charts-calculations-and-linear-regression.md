# Interactive charts, calculations and linear regression in Strategy Box

**RESE-025 · 31 December 2026 · Economic series, one-off analysis, ordinary least squares, conditional forecasts and portable chart data**

**Recommendation for review.** Start with the highlighted series. Offer **Chart**, **Change** and **Regression** in one place. Show the answer in the same window and let the analyst copy it and leave. Preserve the economic selection across actions. Keep a separate, temporary result for each question. A standard chart request should work directly on a series or on an answer already in memory. A future AppRay adapter and a small independent renderer can use the same values and labels. Keep the rendering toolkit optional. The first statistical method is linear least squares with a constant, with a separate forecast check on demand.

**Why this matters.** A second factor raised estimation R² from 0.9545 to 0.9773 while increasing the two-month mean absolute error from 3.50 to 4.50 million. Without July the default change command gave **+6 million** for August relative to June. The analyst needs to see which dates support a number before interpreting it as forecast quality or monthly growth. This study separates observations of the software, controlled calculations and proposed behavior. It makes no product decision and reports no human usability trial.

## Contents

1. **The analyst's first minute** follows a single selection through three window states.
2. **The EViews comparison** identifies the few decisions worth keeping visible.
3. **The working software** locates reusable behavior and the obstacles to a temporary answer.
4. **Dates, units and availability** determine the sample before any equation is estimated.
5. **The two-month check** separates fit, conditional prediction and observed error.
6. **Numerical and statistical limits** show when a persuasive result deserves less confidence.
7. **A market example** tests calendar alignment with a scatter plot of returns.
8. **One way to invoke an action** connects Python, the application and one added calculation.
9. **A small chart contract** separates economic meaning from drawing and interaction.
10. **Copy, close and repeat** covers the clipboard, notebooks, late answers and cost.
11. **Reproduction and decisions** gives an executable check, unresolved tests and design implications.
12. **External evidence** identifies the specific claims supported by each source.

## 1. The analyst's first minute

### 1.1 One table, one command, one useful answer

An economist opens a monthly table, selects **New lending** and chooses **Chart**. The line appears. At August the readout says **27 million CU**. **Copy image** finishes the task. This path needs no project, report template, saved indicator, formula, database creation, output folder or model name. CU denotes a fictional currency unit.

The owner's priorities are immediate inspection, elementary calculations, a short route to R², readable predicted values and portable drawing. The proposed defaults below follow those priorities. Common working patterns inform the design. A figure often travels without the surrounding application. A monthly rate and an annual rate can share a unit while answering different questions. A factor can be useful on one period and unstable on another. Keep the comparison, adjustment basis and estimation dates attached to what leaves the screen. All examples below are invented.

### 1.2 Three sketches of the same window

**A · Chart** — Region A · all borrowers · monthly · January–August 2026 · reported values

| Area | What appears |
| --- | --- |
| Selection | **Y New lending** · X Activity · Z Survey balance · Add series |
| Upper panel | **New lending, million CU** · line · Jan 13, Feb 13, Mar 15, Apr 19, May 21, Jun 21, Jul 23, Aug 27 |
| Aligned panels | **Activity, index points** · 1 through 8. **Survey balance, units** · 1, −1, 0, 0, 0, 0, −1, 1 |
| Pointer at August | Y **27** · X **8** · Z **1** · reported · Show source |
| Actions | Chart · Change · Regression · Reset view · Copy image · Copy data |

With Y alone there is one panel. Add X and Z in place. Aligned panels avoid an arbitrary conversion between money and points. A keyboard cursor and the table must reveal the same values as the pointer.

**B · Change** — New lending · previous calendar month · unadjusted

| Month | Jan | Feb | Mar | Apr | May | Jun | Jul | **Aug** |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Y, million CU | 13 | 13 | 15 | 19 | 21 | 21 | 23 | **27** |
| Difference, million CU | — | 0 | 2 | 4 | 2 | 0 | 2 | **+4** |
| Growth, % | — | 0 | 15.38 | 26.67 | 10.53 | 0 | 9.52 | **+17.39** |

> **August +17.39%** · 27 against 23 in July · 7 of 8 changes available
>
> **Chart of growth** · bars from zero · peak in April · February and June marked at zero · January lacks a December base
>
> Original Y · Amount / Percent · Copy number · Copy image · Copy data

The chart plots the unrounded growth series. January has a date and a reason. Removing July makes two additional changes unavailable, July itself and August. A missing mark is selectable through its date. **Original Y** restores the amount for the next action. An analyst who selects the growth result as Y instead sees “Growth in new lending, %” throughout the regression.

**C · Regression** — New lending **in levels**, million CU · X Activity + Z Survey balance · constant included

> **Estimation R² 0.9773** · January–August · 8 of 8 months · **Ŷ = 10 + 2X + Z**
>
> **Check** · September–October · 2 of 2 outcomes · MAE **4.50 million CU**, up **1.00** versus X alone
>
> Actual ● solid · Fitted □ dashed through August · **End of estimation** · Scenario ◆ dotted from September

| Variant | Fit R², Jan–Aug | Sep | Oct | MAE, million CU | RMSE, million CU |
| --- | ---: | ---: | ---: | ---: | ---: |
| X | 0.9545 | 28 | 30 | 3.50 | 3.8079 |
| **X + Z** | **0.9773** | **29** | **31** | **4.50** | **4.7434** |
| August carried forward | — | 27 | 27 | 1.50 | 1.5811 |
| Actual | — | 26 | 25 | — | — |

> Values by month · Residuals · Edit factors · Check last periods · Copy summary

This is the state **after** outcomes arrive. Before then the scenario points are visible, the actual line ends in August and the check reads **Waiting for September and October actuals · 0 of 2**. Hide the loss columns until at least one match exists. With one match show its date and partial coverage. Two months cannot establish a lasting winner.

### 1.3 Which gestures change the answer?

| Code | Gesture | Work and consequence |
| --- | --- | --- |
| V1 | Hover, zoom, toggle a trace, reset the view | Redraw or inspect existing values. Keep the equation, sample, full table and coefficients. |
| V2 | Choose **Fit selected months** | Show the proposed dates first. Rebuild the eligible sample and replace equation, counts, fitted line, table and dependent predictions together. |
| V3 | Remove Z in **Edit factors** | Refit. If the dates change, offer the common-date comparison in section 4. Do not equate this with hiding Z. |
| V4 | Change a future X | Reuse the fit when the estimation inputs are identical. Replace affected predictions and invalidate dependent errors. |
| V5 | Reveal a control Y | Match outcomes to the frozen predictions. Update observed points and scores only. |
| V6 | Select another edition, basis, lag or transformation | Recheck affected inputs and calculations. Mark the prior result as belonging to its old question. |

## 2. What to borrow from EViews

### 2.1 Preserve the sequence of questions

The comparison uses the indexed official EViews Help sections E1–E4. Direct retrieval of the help site was intermittent. No EViews session was run. The independent arithmetic in this study tests the stated equations. It does not certify parity with any commercial installation.

| Code | Documented tool behavior | Decision in Strategy Box | Placement |
| --- | --- | --- | --- |
| E1 | Estimation can lose an observation after differencing. Actual, fitted and residual views follow estimation. | Did I fit the intended months? Which points missed badly? | Actual count and dates always visible. One click for lost dates and residuals. |
| E2 | Equation output distinguishes coefficients, fit, adjusted fit and coefficient tests. | Does an added factor change the fitted relation, and by how much in my units? | Equation and R² first. Coefficient units and adjusted R² in details. Treatment of inference in section 6. |
| E3 | Forecasting specifies a sample and needs future regressors. Dynamic and static treatment of a lagged target differ. | Which values did I have to supply? Can the second step be computed? | Only expand **Project forward** when asked. Show assumptions, horizon and missing cells. |
| E4 | A comparison sample relates predictions to outcomes. MAE and RMSE are two available losses. | Did this specification reduce errors against the same simple alternative? | Show matched cases and both losses beside fit when testing. Omit forecast combinations, percentage losses and automatic ranking. |

### 2.2 Fit now or reserve months first?

After choosing Y, X and a period, **Fit** gives the common “show me R²” answer with one decision. Requiring a holdout first adds a choice about horizon, consumes observations and can make a short regression impossible. On the ten-row example, fitting all ten also answers a different question from estimating through August. Always print the actual end date.

For a historical check, allow **Reserve last 2 months** before fitting or through **Check last periods** afterward. The latter must start a fresh training run if the first fit saw those months. Reserve calendar slots before dropping incomplete observations. With September missing, October alone cannot silently pull August into a two-month test. For a live August estimate, **Project forward 2 months** uses that frozen fit directly. Never present a check requested after repeated tuning on the same months as untouched validation.

Default to fit first. Change this recommendation if observed analysts regularly mistake a full-history estimate for a historical prediction even with its dates displayed. A small comparison of the two flows should measure correct sample choice, time to the first correct R² and identification of unseen outcomes. Click counts here describe the design.

## 3. What works today and what interrupts the session

### 3.1 Evidence boundary

The tested Stratbox revision was `baa24c1c20b15e7c6990bfcee7adaa073d28c488`. All 2,036 package files matched the repository blobs. Windows observations use `152986be30a2e0afdf4ad2732f2b3705bcb81e36`. Selected Windows form and execution modules ran against that core on Linux. An AppRay value check used the presentation types at `dc88d3419b6d1113f814579510326737d0af2aa6`. The inspection date was 30–31 December 2026. Runtime tests used temporary local roots.

| Code | Existing route | Observed result and implication |
| --- | --- | --- |
| C1 | `StrategyBox.invoke` with `command.calculate.change` | On Y without July the default last difference was 6. Passing `mode` and `calendar_lag_months` together as public parameters raised `parameter.unknown`. The handler settings and public parameter list differ. |
| C2 | `core.commands.calculations` and `shared.data.datasets.calculations` | With explicit one-month settings the handler returned +4 and +17.391304…% on complete inputs. On a gap the batch raised `calculation.selected_period_missing`. Give the common method a per-date outcome so one missing base leaves other results usable. |
| C3 | `timeseries_prepare` and `TimeSeries` | Preparation sorts the selected grain and carries coordinates, lineage, source uses and assessment. The series constructor checks equal lengths and unique period labels. It does not establish a complete calendar or an availability history. |
| C4 | `PeriodConversion` and `convert_series` | Closed monthly labels worked. Passing the prepared series of monthly start/end tuples to quarterly sum raised `timeseries.invalid_periods`. Validate full intervals and adapt labels once. Keep their original boundaries as evidence. |
| C5 | `Universe.slice` and `iter_slice` | The default projection is contributions. A page may end with a cursor. A complete statistical series requires the intended projection, compatible scope and enough pages to cover all required dates. |
| C6 | Windows `analytical_request` and `LocalExecutionClient` | A regional form produced an offline `analytical_task` with empty output scope. Preflight required a results directory. This is sensible for delivery and adds an avoidable step to inspecting a line. |
| C7 | Windows `ActionRequest` of kind `action` | A local change passed preflight and finished successfully. The projected `ExecutionView` had no artifacts and no dataset field. It carries progress, outcome, diagnostics and coverage. The generic completion path closes the raw result. Capture the typed answer while it is available. |

For C2 and the following arithmetic probes the command adapters were called directly with settings and an empty parameter mapping. For the absolute C2 control a reversed but complete history and an explicit calendar lag gave +4. The synthetic rows supplied measure, subject, perimeter, unit, scale, period, frequency, status and value. Some assessments remained unknown or partial. These are arithmetic probes, not qualification of a real economic series.

| Method | Input and observed output | Reuse boundary |
| --- | --- | --- |
| `calculate_change` | Reversed months still gave +4. Duplicating the history raised `calculation.duplicate_period`. A July zero gave +27 in amount and an undefined percentage with `prior_zero`. | Bind previous calendar month explicitly. Give the analyst a reason for each gap. |
| `calculate_index` | Index 103 with a base of 100 gave 3. | This subtracts the stated base. Rebasing a history for display requires a different calculation. |
| `calculate_flow` | January and February cumulative flows 10 and 25 gave 10 and 15. | Check reset, continuity, comparable prefixes and coverage before reusing a difference. |
| `calculate_ratio` | Explicit part and total roles, multiplier 100, inputs (12, 0) and (40, 0) gave (30%, undefined). Series preparation preserved the null. | Require compatible roles, units and a meaningful denominator. |
| `calculate_formula` | A declared subtraction of two same-unit amounts 40 and 12 gave 28. | Reuse bounded arithmetic for approved expressions. The generic handler rejects a native statistical table. A free equation editor adds no value here. |

**Repeat C1 and C2.** Build a `SourceDataset` with one row per available month in section 5. Use `metric="Y"`, `measure_kind="flow"`, `frequency="monthly"`, `period_kind="interval"`, the month’s ISO start and end as its period pair, `unit="million"`, scale 1, common subject A and perimeter all. Supply reported decimal amounts. Omit July entirely. Invoke `command.calculate.change` with the dataset as `observations`. Inspect the last row's comparison period. Repeat the direct handler call with settings `{"mode":"percent","calendar_lag_months":1}` and then restore July. This distinguishes the user's question, the exposed parameters and the capability of the lower-level mechanism.

The current catalog has commands for calculations, time series and product views. A prepared product view describes a data product. None of the eight managed analytical tasks examined supplied this interactive regression path. The current result types support derived rows, series, assessments and conversion details. A numeric cell can be projected from those results. A regression with separate fit, projection and score support, and a chart ready for different renderers, need explicit contracts.

### 3.2 A query can double the sample

Using an empty temporary `SpaceStore`, publish two eight-row records tables. Give both the dates January through August 2026 at month end, values equal to Y and distinct source targets. Map the same region and one stock measure in counts to one common entity and measure. This storage control uses the numbers as counts solely to test agreement. Integrate both and query the pinned result with page size three.

| Probe | Expected distinction | Observed |
| --- | --- | --- |
| U1 | Source contributions versus facts | 16 contributions, 8 accepted facts. Fact pages contained 3, 3 and 2 rows. |
| U2 | Replace the second August 27 by 28 and integrate again | 7 accepted facts and 1 conflict. The inclusive facts projection returned **9 rows**, including both conflicting candidates. |
| U3 | Repeat with `conflicts="reject"` | Both projections raised `universe.slice_conflict`. |

A table row count can overstate even a facts sample. Bind the snapshot and query, read the whole required selection, inspect conflict and coverage states, then produce at most one eligible value per economic key. If a reader can fetch only a preview, label it and withhold a claim about the full sample. A prepared records table or Python series can enter directly when it establishes the same required meaning. No database write follows from selecting it.

## 4. A chart and a regression need different dates from the same selection

### 4.1 Keep the calendar and record the reason for each omission

**S1 · Identify each series.** Start from an open indicator, selected rows, a pinned Universe query, prepared records plus their table description, or explicit Python values. Resolve quantity, population, territory, perimeter, definition, currency, price and adjustment basis, unit, scale, frequency, period kind and vintage. Bind Y deliberately. Suggest the focused row as Y, with a visible way to swap it. An input column's position cannot define its role. Carry constants at selection level. A compact input table needs no new technical columns on every row.

**S2 · Choose a relationship.** Resolve one supported value per series and period under the selected revision policy. A verified superseding release replaces an older occurrence only for questions that permit it. An unresolved duplicate stops that binding. Preserve missing, suppressed, inapplicable and numerical zero as distinct states. A national activity index can explain a regional amount when explicitly paired as a national factor. It cannot silently acquire the regional label. Validate each operand against its role, including any permitted cross-scope comparison.

**S3 · Work backward from the question.** A growth rate for August needs July. A one-month lag of that rate for August needs June and July. A training period beginning in August can read earlier operands without counting them as August outcomes. Convert and transform each series against its own calendar before intersecting the resulting dates. Deleting a month in Z before computing a change in Y can incorrectly destroy a valid Y comparison.

**S4 · Preserve one date grid with separate eligibility marks.** Draw each line on the requested calendar with its own gaps. Estimate on rows complete for exactly the selected terms. For prediction require the right factors and a valid fit. For a score require a matching outcome too. A missing control Y is irrelevant to producing its conditional prediction. A predicted Y is never a substitute for a withheld actual. Attach the role, period and reason to each exclusion. Count each excluded month once even if two roles are missing.

| Test | What a shortcut does | Result to require |
| --- | --- | --- |
| S5 | Pair rows by position | Fifty independent row shuffles of the three inputs with seed 25 recovered (10, 2, 1) by date. Reversing the X and Z columns returned (10, 1, 2) in the new order. Bind coefficients by role. |
| S6 | Remove July and shift a row | August against June gives +6 or +28.57%. For a monthly change show “July amount missing”. January, July and August lack changes. Five remain. |
| S7 | Fill July with zero | A *reported* zero gives −100% in July, +27 million in August and undefined August growth. Substituting it for an absent amount invents both a contraction and a recovery. |
| S8 | Add Z available only from March | “6 of 8 months used · Jan, Feb lack Z.” Full X fit 0.954545. On March–August X gives 0.925714 and X + Z gives 0.950000. |
| S9 | Resolve equal keys by input order | The local join refused a duplicate. Compare revisions first. If two admissible values still disagree, ask for a source choice or supply an explicit exclusion. |

S8 reverses the casual reading. Comparing 0.950000 to 0.954545 suggests a deterioration. On identical months adding Z raises R² by 0.024286. Show the prior model on its original dates and **Compare on 6 common months**. Re-estimate both on those months. Do the same for control coverage, with a separate common set of forecast cases. If samples differ by target definition, transformation or information boundary, common dates alone cannot repair the comparison.

### 4.2 Frequency conversion must answer an economic question

For monthly flows 12, 15, 18, month-end balances 20, 21, 23 and a native Q1 index of 116, first say “Monthly and quarterly inputs. Compare by quarter?” On confirmation use the sum **45**, the March close **23** and the native index **116** for the quarter. These support one aligned row, far too few for the proposed regression. With February flow missing the sum was unavailable. Summing a stock and expanding a quarterly stock into monthly closes both failed in the local conversion checks. The index is already quarterly. Copying it three times would fabricate monthly observations and possibly advance the publication date.

The choices above are narrow. A cumulative flow needs an applicable reset and prefix check. A quarterly share usually needs the ratio of compatible totals. A rate observed at a point can differ from a period average. Keep native dates and required source periods even after harmonisation. The proposed quarter workflow in the maintained documentation supplies a useful model for an immutable, qualified one-off answer. Its assumptions about cumulative flows cannot be applied to every series.

### 4.3 As of what date?

Carry the economic interval, release or known-at time, selected revision and evidence of availability separately. Name the information set — public by the cutoff, available to the analyst, or supplied as a scenario. For a replay check *every* dependency, including Y used in training, X, lag inputs, seasonal factors, scaling parameters estimated from data and any source corrections. Fit preprocessing on the training information only. Display the outcome edition used for scoring separately.

In a local control an August value first published in September at 27 and corrected in October to 28 resolved to **unavailable, 27, 28** at the three successive month ends. With that publication history the August-origin example below could not have used the eighth Y. Move the origin or refit on the eligible data and explain the missing August. In another control, subtracting the full-sample mean from August changed the resulting number from 8 to 6.7 as September and October arrived. This is a look-ahead demonstration, not a seasonal adjustment algorithm. A revised seasonal series faces the same information question. Use an archived estimate or an origin-specific recomputation. With only today's data label the run **Retrospective check on current history**.

## 5. A better fit and a worse two-month check

### 5.1 Freeze the August experiment

Y is a monthly flow in million CU. X is an activity index measured in points, Z a survey balance in units. Assume all eight training triples were available on 31 August 2026. The analyst supplied September and October X and Z then. Reveal the last two Y only after producing the predictions.

| Month | Actual Y | X | Z | Fitted X | Residual X | Fitted X + Z | Residual X + Z |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Jan | 13 | 1 | 1 | 12 | 1 | 13 | 0 |
| Feb | 13 | 2 | −1 | 14 | −1 | 13 | 0 |
| Mar | 15 | 3 | 0 | 16 | −1 | 16 | −1 |
| Apr | 19 | 4 | 0 | 18 | 1 | 18 | 1 |
| May | 21 | 5 | 0 | 20 | 1 | 20 | 1 |
| Jun | 21 | 6 | 0 | 22 | −1 | 22 | −1 |
| Jul | 23 | 7 | −1 | 24 | −1 | 23 | 0 |
| Aug | 27 | 8 | 1 | 26 | 1 | 27 | 0 |
| Sep | 26 after reveal | 9 | 1 | — | — | — | — |
| Oct | 25 after reveal | 10 | 1 | — | — | — | — |

The mean training amount is 19. The centered sum of squares is 176. With an intercept, R² = 1 − SSE / 176. The X equation is **10 + 2X**, SSE 8 and R² **21/22**. The second is **10 + 2X + Z**, SSE 4 and R² **43/44**. Both sums of residuals are zero. The short independent check uses centered X and Z. Their inner product is zero. Their squared lengths are 42 and 4 and their inner products with centered Y are 84 and 4. The slopes follow by division. The intercept is 19 − 2 × 4.5 = 10.

In the second fit the X slope is **2 million CU per index point** at fixed Z, the Z slope **1 million CU per survey unit** at fixed X. The intercept is in million CU and refers to both factors being zero, outside the observed X range. A conditional slope cannot identify a causal effect. Even the September X of 9 exceeds the estimation range 1–8. Mark extrapolation on both forecasts.

### 5.2 Keep forecast errors out of the residual column

For a fixed origin take error as **actual minus prediction**. Compute MAE as the mean absolute error and RMSE as the square root of the mean squared error over the same matched cases. Keep full precision until presentation. The simple baseline is the last Y known at the origin for *both* months. Updating it with September's actual before October would give the baseline a later information set.

| Case | Prediction · Sep, Oct | Signed error · Sep, Oct | MAE | RMSE |
| --- | --- | --- | ---: | ---: |
| X | 28, 30 | −2, −5 | 3.50 | √14.5 = 3.807887 |
| X + Z | 29, 31 | −3, −6 | 4.50 | √22.5 = 4.743416 |
| Last known Y | 27, 27 | −1, −2 | 1.50 | √2.5 = 1.581139 |

Everything after the method name is in million CU. R² describes the estimation sample. MAE gives the typical absolute miss in the target unit, RMSE gives more weight to larger misses. The baseline has the smallest observed errors here. Avoid a winner badge. A zero actual makes an ordinary percentage error undefined and a tiny actual can dominate its average. Neither MAPE nor a fit-based forecast rating earns a place in this view.

If only September has an outcome, the two-factor check reads **1 of 2 · September · error −3 · MAE 3 · RMSE 3**. If only one model predicts October, separate that coverage difference from the matched comparison. Align target, issue rule, origin, horizon, assumptions, outturn vintage, loss and weights too. With no common case, give coverage alone. If a rounded outcome is the only evidence, label the score against the published amount. Avoid a claim about an unobserved exact ranking.

### 5.3 Paste, revise or leave a factor blank

Offer a small grid with the required columns and two future rows. An Excel-style text block can arrive out of order. Here the spaces between fields are tabs.

```text
Period	Z	X
2026-10	1,0	10,0
2026-09	1,0	9,0
```

Match by period and factor ID after resolving headers. Preview the date convention, decimal separator, factor units, affected cells and timing. Require a clear choice when a token could represent different scales. Reject formulas, repeated periods, unknown headers and non-finite numbers. A blank is missing. Do not silently carry the preceding assumption forward. Validate again if the selection changed during paste.

| Code | Local test | What to show |
| --- | --- | --- |
| P1 | Blank October X | September 29. “Enter X for October.” Fit still available. No October score. |
| P2 | Supply the block at origin | September 29 and October 31. Forecasts conditional on the supplied path, pending actuals. |
| P3 | Same values observed only in November | Same arithmetic, **conditional replay with later factors**. These values cannot establish August foresight. |
| P4 | Later October X = 11 | A second calculation gives October 33, MAE 5.50 and RMSE 6.0415 against the two revealed outcomes. Keep the original scenario intact. |
| P5 | Duplicate September or replace 10,0 with a formula | Reject the block before changing the active assumptions. |

An August scenario supplied in advance can be scored against eventual observations. If the scenario failed to occur, the miss reflects both the assumption path and the equation. For these numbers replacing October X = 10 by 11 increases the calculation by 2. That difference is a sensitivity under fixed coefficients.

### 5.4 Where a two-step forecast stops

Regressing Y on its previous month's Y using February–August leaves seven pairs. The local fit gives **0.611111 + 1.077778 × previous Y**. August 27 supports September **29.711111**. October requires September Y. Using its later actual creates a new one-step prediction. Substituting 29.711111 creates a recursive forecast with propagated uncertainty. The minimum should stop the August run at September and say why. For a one-period lag of X, a supplied September X can legitimately support October under a labeled assumption. Neither case warrants automatic extrapolation.

## 6. When to trust a calculation and when to stop

### 6.1 One solver and independent checks

Use an intercept and one or more explicitly selected numeric factors. Preserve original units and exact input numbers up to the numerical boundary. Reject invalid conversions and inspect variation lost to floating-point rounding. Center Y, center and scale each nonconstant X by its training population standard deviation, add ones and solve by rank-revealing least squares. The experiment used NumPy `lstsq` with a relative singular-value cutoff of `max(n,p) * eps` in binary64, where p includes the intercept. Compute the residual vector explicitly. Evaluate predictions in centered coordinates. Convert slopes and intercept back for display. Replaying a rounded printed equation can give a different answer.

A fraction-based elimination of the tiny integer cross-products supplied a separate exact oracle. It agreed on coefficients, fitted values, both forecast vectors and sums of squares in section 5. The floating-point SSEs were 8.000000000000007 and 4.000000000000007. Exact small examples suit elimination. Forming and inverting floating-point normal equations would amplify conditioning problems. Avoid a second production solver.

| Code | Perturbation to section 5 | Observed | Recommended response |
| --- | --- | --- | --- |
| N1 | Use X twice, or supply a constant factor | Deficient rank, or zero scale | “Remove the duplicate or constant factor.” No arbitrary allocation of its coefficient. |
| N2 | Second column X + 10⁻¹⁰ Z | Formally full rank, scaled condition number about 6.48 × 10¹⁰, opposing slopes near ±10¹⁰, R² still 0.9773 | “Factors almost coincide. Keep one or check their definitions.” Hold unstable coefficients and projections out of routine copying. |
| N3 | Replace Y by 12 everywhere | Constant 12 fitted, total variation zero | R² and adjusted R² unavailable. Show a flat series and suggest another period. |
| N4 | Two rows with X and Z | n = 2, p = 3 | No unique fit. Extend the period or remove a factor. |
| N5 | First three rows with X and Z | Full rank, coefficients 11, 4/3, 2/3 and R² = 1, residual degrees of freedom 0 | Interpolation only. Withhold adjusted R², uncertainty and routine forecasting. |
| N6 | Y = 10 + 2X on eight rows | Exact fit, SSE 0 and R² = 1 | Inspect a possible identity or shared source. No meaningful residual-based test of significance here. |
| N7 | Replace columns by 10¹² X and 10⁻⁹ Z | Raw numerical rank 2. Scaled fit restored rank 3, slopes 2 × 10⁻¹² and 10⁹ and R² 0.977273. | Keep source scales, back-transform and check predictions. Report a loss of precision if variation is already gone. |

N2 is a useful release test. At X = 9 and second input 9.000001 the unstable fit returned about **10,028**. Good in-sample fit survived a gross loss of predictive stability. Use a condition warning, for example above the inverse square root of machine precision on the standardized design, as a conservative prototype trigger. Perturb inputs by their actual reporting precision where known. A universal economic threshold has yet to be established. Even a well-conditioned design can extrapolate badly.

### 6.2 Decide what each statistic is for

| Field | Decision it can inform | First presentation and limits |
| --- | --- | --- |
| R², n, period | Is the intended sample fitted closely relative to its mean? | First view. For nested ordinary least squares fits on identical observations the larger model can always set the new slope to zero. R² cannot fall in exact arithmetic. |
| Equation and units | How large is a fitted change holding the other terms fixed? | First view, wrapping to a coefficient table for many terms. Predictions use full internal precision. |
| Adjusted R² | Did training fit improve after a degrees-of-freedom penalty? | Details, when defined. Use 1 − (1 − R²)(n − 1)/(n − p). Here **0.946970** and **0.968182** also favor X + Z. Neither measures future accuracy. |
| Residuals | Which periods deserve investigation? | Dated table or a separate zero-centered panel. Keep residuals and future errors distinct. |
| Coefficient standard error | How precise is the estimated slope under an explicit sampling model? | Defer until a defensible covariance specification is available. The classical formula assumes an appropriate error and design structure. |
| t-statistic | How far is a coefficient from a specified null relative to that standard error? | Defer with the standard error. The ratio alone supplies no valid time-series reference distribution. |
| p-value | Is a pre-specified test surprising under the null and maintained assumptions? | Defer. It gives neither the probability of causation nor the probability of a useful forecast. Repeated factor search also changes interpretation. |

### 6.3 Three reproducible reasons to omit significance stars

**T1 · Trends.** With `default_rng(25)` and t = 0,…,119 generate X = t + N(0, 3²) and then Y = 2t + N(0, 4²), using independent innovations. The levels gave R² **0.988660**. First differences gave **0.000156**. Both paths have deterministic time trends. Their shocks were generated independently. Offer “Compare changes” with explicit units. Differencing is a new economic question and does not guarantee a valid specification.

**T2 · Serial dependence and changing spread.** Hold x equally spaced from −1 to 1 over 80 dates. The true slope is zero. Draw one 4,000 × 80 standard-normal array U with NumPy `default_rng(2501)`. For each row estimate an intercept and slope. Use the conventional slope standard error √[(SSE/78)/Σx²] and count absolute t above the 97.5th percentile of Student t with 78 degrees of freedom.

| Synthetic errors in each row | Rejections at nominal 5% | SD of fitted slopes | Mean classical SE |
| --- | ---: | ---: | ---: |
| U | 211/4,000 = 5.275% | 0.193 | 0.190 |
| Start at U₀, then 0.8 times prior error + 0.6 Uₜ | 2,075/4,000 = 51.875% | 0.530 | 0.171 |
| Uₜ × (0.2 + 3xₜ²) | 705/4,000 = 17.625% | 0.420 | 0.288 |

**T3 · Interpretation.** These are frequencies for these designs and this seed. They demonstrate that a test can look precise while its assumed dispersion is wrong. They establish no correction that works for every series. A dated residual plot helps spot persistence, fans and breaks. A visible warning about trends and dependent errors plus a common-period check is more useful here than automatic significance, stationarity or causality verdicts.

## 7. A scatter plot can pair the wrong trading intervals

### 7.1 Build the observations before joining them

Use synthetic April 2024 closes in a common currency and time zone with the same closing time. The calendar here is invented. C means closed, M an expected price missing. Both markets close on the 3rd. The security closes on the 5th and the index on the 16th. Weekends have no sessions. From the 15th a two-for-one split halves the security quotation per share. Multiply its later quotes by two to express the history on the initial basis. Assume no distributions.

| Series / day | 1 | 2 | 3 | 4 | 5 | 8 | 9 | 10 | 11 | 12 | 15 | 16 | 17 | 18 | 19 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Index | 100 | 102 | C | 101 | 103 | 105 | 104 | 107 | 106 | 108 | 109 | C | 110 | 109 | 112 |
| Security | 50 | 51.5 | C | 51 | C | 52 | 51.5 | M | 53 | 54 | 27.5 | 28 | 28.5 | 28 | 29 |

Compute each market's consecutive-session returns first. A closure permits the prior session as the start. A missing scheduled close invalidates both incident intervals. Then match **both endpoints** using actual timestamps and consistent adjustment conventions. In real data, check currency conversions, distributions, changes of contract and the closing information available at each endpoint.

Matching end dates alone produced nine pairs. April 8 combined 5–8 with 4–8. April 17 combined 15–17 with 16–17. The missing April 10 price rules out both 9–10 and 10–11 for the security. Joining levels first and then differencing would silently create 9–11. A deliberate common-close strategy can ask for longer intervals, with its own horizon label.

### 7.2 Seven points and the fitted line

The table gives the actual scatter coordinates in percent, rounded for reading. Regenerate points from the prices before fitting. The horizontal axis is the index and the vertical axis the security. Dates identify the points.

| Interval | Index x | Security y |
| --- | ---: | ---: |
| 1–2 | 2.0000 | 3.0000 |
| 2–4 | −0.9804 | −0.9709 |
| 8–9 | −0.9524 | −0.9615 |
| 11–12 | 1.8868 | 1.8868 |
| 12–15 | 0.9259 | 1.8519 |
| 17–18 | −0.9091 | −1.7544 |
| 18–19 | 2.7523 | 3.5714 |

This self-contained plot recreates the simple-return example in a notebook. Two almost coincident observations on the lower left need separate accessible selections.

```python
import numpy as np
import matplotlib.pyplot as plt

dates = ["1–2", "2–4", "8–9", "11–12", "12–15", "17–18", "18–19"]
start = np.array([[100,50], [102,51.5], [105,52], [106,53],
                  [108,54], [110,57], [109,56]], float)
end = np.array([[102,51.5], [101,51], [104,51.5], [108,54],
                [109,55], [109,56], [112,58]], float)
x, y = (100 * (end / start - 1)).T
a, b = np.linalg.lstsq(np.c_[np.ones(len(x)), x], y, rcond=None)[0]
r2 = 1 - np.sum((y - a - b*x)**2) / np.sum((y - y.mean())**2)
fig, ax = plt.subplots(figsize=(7, 4))
ax.scatter(x, y)
ax.axline((0, a), slope=b)
for label, u, v in zip(dates, x, y):
    offset = (8, -12) if label == "2–4" else (5, 6)
    ax.annotate(label, (u, v), xytext=offset, textcoords="offset points")
ax.set(xlim=(-1.5, 3.3), ylim=(-2.3, 4.2), xlabel="Index return (%)",
       ylabel="Security return (%)", title=f"April 2024 · synthetic · R² {r2:.4f}")
fig.tight_layout()
plt.show()
```

| Treatment | n | Intercept | Slope | R² |
| --- | ---: | ---: | ---: | ---: |
| Simple returns, 100 × (end/start − 1) | 7 | 0.071310 | 1.296615 | 0.950278 |
| Log returns, 100 × ln(end/start) | 7 | 0.066154 | 1.294436 | 0.950024 |
| Simple returns ignoring the split | 7 | −6.646973 | 0.471329 | 0.001596 |
| Aligned adjusted price levels | 11 | −15.082751 | 0.647436 | 0.931134 |

The simple-return slope is the fitted change in security return in percentage points per one percentage point of index return. Its intercept is in percentage points per observed interval. Log returns require positive endpoints and measure a different change. The levels equation relates price units to index points and uses different observations. The line describes only the displayed sample. The initial local plot placed two date labels on top of each other. Offsetting one and enlarging the margins made both readable. Keep date inspection and a data table available even with labels turned off.

## 8. One action menu, distinct answers

### 8.1 Compare the implementation choices

| Code | Option | First use and manual work | Economic consistency, repeatability and change cost |
| --- | --- | --- | --- |
| A | Implement calculations inside each screen | Fast first demonstration. Notebook users must reproduce rules. | A row shift and a calendar lag already disagree in section 4. Every fix must reach the screen, export and notebook. |
| B | Treat every picture as a managed calculation and file | Consistent invocation, but a directory, rendering dependency or run record may be needed just to look. | A legend toggle acquires an unnecessary execution lifecycle. A picture alone loses full observations. Useful for intentional publication. |
| **C** | **Common selection and invocation, typed results, independent presentation** | One menu and no destination for ordinary use. A second chart can use the current answer. | One eligibility rule serves a number, table and chart. Additional work is a small result contract, renderer conformance and explicit invalidation. |

Choose C. Reconsider B for a named, repeatable release whose exact layout and distribution are themselves the requested product. Reconsider any new type in C if an existing result carries all required evidence and can already cross the relevant boundary.

### 8.2 A single reuse path

1. **Resolve** selected series to immutable values, dates, units, evidence and allowed uses. Expand prehistory. Freeze the effective inputs before work starts.
2. **Invoke** a registered method by its named roles and validated settings. Reuse shared period and arithmetic mechanisms. Keep optional numerical libraries outside mandatory startup. Report a missing solver only on the regression action.
3. **Return** a scalar projection, series, table or fit. A fit carries the selected terms and units, training dates and exclusions, coefficient vector, fitted values, residuals, fit statistics and numerical status. Projections reference their parent fit, horizon and assumptions. Scores reference predictions and the selected outturns. These can be immutable records in one response.
4. **Present** an existing result as a table or prepare its bounded chart data. The same action dispatcher can offer **Chart** for a raw series. No mathematical operation needs to load a GUI to satisfy that request.
5. **Replace only the affected answer.** Reuse depends on resolved observations and revisions, transformation and method settings, sample roles, scope and permission. View state such as color and zoom stays outside the statistical calculation. A simple window can hold the current and previous specification without a general cache service.

The application's execution layer owns cancellation, request identity and temporary lifetime. Stratbox owns selection rules, dates, arithmetic, semantic units and result meaning. An application presenter binds readable captions, formatter and available actions. A visual adapter owns layout, input mechanics and native copy. The same division works with a direct call in the current process.

### 8.3 How Python and the application would call it

This **proposed** syntax follows the callable methods studied in RESE-022. Treat it as interface pseudocode. The analyst has selected Y, X and Z through August. September and October assumptions are separate. `calc` represents a facade over the existing action catalog.

```python
s = calc.select(rows, series=["Y", "X", "Z"], period=("2026-01", "2026-08"))
raw = calc.run("chart", s)
delta = calc.run("change.mom_abs", s["Y"])
growth = calc.run("change.mom_pct", s["Y"])
august = growth.at("2026-08")
bars = calc.run("chart", growth, kind="bar")
one = calc.run("regression.linear", y=s["Y"], x=[s["X"]])
two = calc.run("regression.linear", y=s["Y"], x=[s["X"], s["Z"]])
future = calc.run("predict", two, factors=scenario, origin="2026-08-31")
check = calc.run("score", future, actual=outturns, baseline="last_at_origin")
lines = calc.run("chart", check)
share = calc.run("share.pct", part=part, whole=total)
```

| Call | Equivalent action | Result used next |
| --- | --- | --- |
| `select`, `chart` | Highlight rows and choose Chart | Aligned panels or common-scale lines |
| `change.mom_abs`, `change.mom_pct`, `at` | Change → Previous month → Amount or Percent → August | Number and original period pair, still attached to the full series |
| `chart(growth)` | Chart from the result | Bars or a line with the same missing-base reasons |
| `regression.linear` | Original Y → Regression → X → Fit, then add Z | Two fit answers. Show common-date comparison if needed. |
| `predict`, `score`, `chart(check)` | Project forward → Paste → Check actuals → Chart | Scenario, matched losses and layered series. Supply both predictions to compare variants. |
| `share.pct` | Share of total → Choose denominator | A standard percent series with a denominator reference |

**Concrete extension trial.** Add a discoverable share descriptor with part and whole roles, admissible population relationship, compatible units, period aggregation order, positive total, percentage output, diagnostic reasons and a methodology binding. Bind that profile to `calculate_ratio` through its declared role signature and multiplier 100. Expose the profile in the action manifest and parameter contracts where needed. The Python entry is another `run` method key. The only new screen choice is the denominator and its scope. Section 3's 12/40 and 0/0 test used the actual handler and series preparation. It did not register a new action. Require proof the part belongs to the total. The ratio alone cannot prove containment. Reuse the same table, copy, chart and explanation route.

### 8.4 Where an explanation belongs

Use one resolved statement reference for a rule and its actual application. The selected method provides stable semantic fields, including measure, transformation, base, unit, adjustment, series role and warning status. An approved language resource supplies reusable names and phrases. An application or notebook formatter assembles the title and legend from those fields. A renderer may wrap them or change placement. A bare column alias cannot override a quantity or turn a scenario into an observation.

| Target | Reusable meaning, expressed here as an example | Runtime evidence |
| --- | --- | --- |
| Growth mark | Relative change uses the preceding calendar month. | August, 27 and 23, +17.39%, or July missing |
| R² cell | Share of centered variation accounted for on the estimation sample with a constant. | 0.9773, January–August, 8 amounts, SSE 4 and total 176 |
| Scenario layer | Future values depend on supplied factors. | August origin, September X = 9 and Z = 1, Y estimate 29 |
| Error cell | Mean absolute difference on matched predictions and actuals. | September–October, 2 of 2, 4.50 million CU |

This assumes a common explanation resolver as explored in RESE-024. Attach the statement to the chosen branch or value, including a refusal or a missing date. The result supplies the numbers once. No reason to show an ID to the analyst, maintain parallel help in every renderer or settle file placement in this study. Without a resolver the actual period, unit, state and basis must still be readable.

## 9. A portable chart contract for two delivery environments

### 9.1 The target boundary with AppRay

**Design against the intended AppRay responsibilities.** Strategy Box defines the economic question and the allowed actions. In an AppDock delivery the host may delegate presentation through a future AppRay adapter. AppRay can reconcile an immutable view with a local host, select an eligible rendering backend, present accessible controls and return attributed user intent. It need never infer a calendar, perform regression or decide that an outcome belongs to a scenario. The following contract is a proposal on the Strategy Box side. It assumes no particular widget, toolkit or existing native chart API.

Keep two small interfaces. **Prepare** produces data that make sense without graphics. **Present** accepts that description plus view state, the host's permitted outputs and the current opening. It reports what it can display or copy and emits bounded intents. An in-process caller can use ordinary immutable values. Serialization is required only when crossing a boundary.

| Part | Smallest useful content | Example or constraint |
| --- | --- | --- |
| Subject | Result identity, revision and references to its economic scope | An X + Z fit through August with a particular scenario. A later score uses a new result revision. |
| Axes | Ordered periods or matched interval keys, coordinate types, frequency, units and scale policy | Monthly, million CU. A bar axis includes zero. A scatter point names its start and end. |
| Series | Stable key, readable label, panel, role, ordered numeric values or explicit null states, original row references | Actual, fitted and conditional are distinct. A missing point breaks its own series. |
| Meaning | Title components, transformation and comparison base, estimation boundary, origin, status, explanation references | “New lending · Jan–Oct 2026 · monthly” with “Fit through Aug” and “Conditional on supplied X and Z”. |
| View | Visible range and layers, focused observation, selected presentation type | A local view change leaves the parent result untouched. |
| Output | Needed visible and accessible information, supported operations and omissions | Screen, in-cell display, image or table. A successful screen display proves nothing about copying. |
| Intent | Opening, displayed revision, target series or interval, gesture and its argument | “Fit Mar–Aug” differs from “show Mar–Aug”. Reject obsolete or duplicate activation. |

An illustrative slice of the chart data for the last three months follows. Monetary values are exact decimal strings in the portable example. Null slots with no applicable role differ from missing observations. In-process data can retain typed numbers and references to the original rows.

```json
{
  "result": "two-factor-check",
  "periods": ["2026-08", "2026-09", "2026-10"],
  "unit": "million CU",
  "fitThrough": "2026-08",
  "origin": "2026-08-31",
  "series": [
    {"key": "y", "role": "actual", "values": ["27", "26", "25"]},
    {"key": "f", "role": "fitted", "values": ["27", null, null]},
    {"key": "p", "role": "scenario", "values": [null, "29", "31"]}
  ]
}
```

A full description adds the state of each null, approved labels and source row keys. Share ordered dates rather than duplicating metadata in every point. Validate lengths, unique keys, legal role transitions, numeric finiteness, ordering and referenced units. The renderer receives only the data the caller can show. It has no live database connection or implicit permission to retrieve more.

### 9.2 Replacing the presenter without changing the question

| Stage | AppDock delivery using the target AppRay model | Direct Python or a host without AppRay |
| --- | --- | --- |
| Bind | The application reserves the current opening and exact result revision. Supply approved text, target associations, allowed actions and output constraints. | A local caller holds the immutable answer and requests a representation. The same selection can end as a table. |
| Prepare | Ask what the actual host can present at this language, scale and input mode. Check labels, distinguishable traces, keyboard access, readable values and copy capability together. | A small optional adapter uses an available plotting library for static lines, bars and points. It can return an in-memory image and a labeled table. |
| Present | Reconcile visible and accessible content on the owning loop. Enable actions only when their labels, targets and data agree. Recheck permission at the actual output, including clipboard release. | Show inline when supported. With no graphical dependency return the same chart data and a table. Disable unavailable image actions with a short reason. |
| Interact | One gesture yields one intent. The application checks opening, subject, revision and active edits before acting. Refit goes back through the same calculation route. | Changing a notebook parameter makes an explicit new call. A static figure has no promise of hover, live zoom or native clipboard integration. |
| Replace or close | Retire old callbacks. Preserve an unconfirmed scenario edit only under a compatible field and interpretation. A new presenter must accept that exact edit or the application must offer recovery before replacement. | Drop local references when finished. A cell output or an image already copied can outlive the session. |

A test for this boundary is a partially typed October X of `10,5`. Redrawing the August view must preserve the newer edit. A locale change, different scenario or a new interpretation of the factor requires a fresh confirmation. If the host loses its graphics capability, keep the same authorized table and mark the image action unavailable. Never apply the draft to a different factor or silently convert a refused copy into an export. An old tooltip, keyboard target or spoken value belongs to the retired view just as an old pixel does.

**Minimum in Stratbox.** Own the typed description, canonical data, role and caption semantics, checks and headless return. A thin optional notebook convenience can call one local adapter. Keep AppRay imports, host negotiation, concrete drawing, focus ownership, native clipboard access and toolkit events outside the economic modules. A deployment without AppRay should need only the independent adapter for charts. Provide a standard table even when it is absent. A scene graph, a style language, a server and multiple built-in graphics engines would all increase the maintenance burden without helping this example.

**A repeatable target-model test.** A separate Python simulation used immutable opening, revision, scenario and locale values. The test defined three possible presenters. These are capabilities to check locally, independent of the delivery name.

| Probe | Required capability or event | Observed in the simulation |
| --- | --- | --- |
| H1 | Select a drawing with readable values from static and table-only alternatives | Static selected. With hover additionally required, neither qualified. The caller could offer a simpler task explicitly. |
| H2 | Request PNG from a table-only host | Image request unavailable. Data request still accepted. |
| H3 | Submit the same Fit gesture twice | Accepted once. A new gesture is required for a repeat. |
| H4 | Display a new revision with the previous accessible revision, incomplete labels or undecodable bytes | The mock withheld activation in each case. With matching revisions and valid output the current Copy succeeded. |
| H5 | Refresh the same draft, change its locale, then try another scenario | Compatible refresh retained `10,5`. Both incompatible replacements requested review. |
| H6 | Deliver an old Copy after refresh or a hover from a prior opening with the same revision number | Both refused. The revision alone was insufficient. |

The simulation compares supplied state. It cannot establish that real text fits, assistive output reached its recipient or a host can stop a queued clipboard release. Those checks belong at the actual presentation boundary.

### 9.3 Which graphics earn a place?

| Code | Question | First choice and limits |
| --- | --- | --- |
| G1 | “When did it turn?” | A time line with selectable dates and units. Break at missing periods. Preserve true zeros and singleton points. |
| G2 | “Which series grew faster?” | Common scale for comparable series, otherwise aligned small panels. Offer an explicit base-100 comparison for meaningful positive levels. Avoid automatic dual axes. |
| G3 | “Which month added or lost the most?” | Bars anchored at zero for flows and changes. The test sequence 0, 4, −3, 0, −1, 2, −2, 1 needs a visible negative side. Mark true zero separately from missing. |
| G4 | “How do X and Y move together?” | Paired scatter, interval lookup and an optional fitted line for one X on the actual estimation sample. For several X show fitted versus actual over time. A pairwise line would describe a different model. |
| G5 | “Where did prediction begin?” | Reuse the line chart. Encode actual, fitted and conditional with labels, strokes and distinct markers. Keep the cutoff visible or state it in text when outside the crop. Use a separate residual strip if requested. |

For a base of 100 choose one explicit common eligible period and compute 100 × value / base. January to August gives Y **207.69** and X **800**. The different starting magnitudes matter. Keep access to raw 27 and 8. The local control rejected a zero and an absent base. Offer a common valid date for confirmation or retain panels. A signed survey balance does not automatically qualify just because its January value is positive. Rebasing changes the displayed numbers. It uses a declared transformation and never silently changes Y in an equation.

### 9.4 What was actually exercised

Two temporary renderers consumed the same ordered roles, points, labels and boundary. One produced SVG with separate polylines for contiguous runs, the other a Matplotlib PNG with line breaks at nulls. The complete fixture had three runs and 20 markers across the three layers. Masking July on the actual layer alone produced four runs and 19 markers, with a ten-row supporting table. This is a rendering fault injection on a frozen fit. Deleting a training input would instead require a new fit. A separate zero control kept the following point at zero. An overlay can still obscure the gap when the fit continues. Give the absent actual its own reason at the date and preserve that qualification in an image meant to explain the gap.

A separate **draft-code probe** constructed an AppRay view with an image preview, alternative text and a keyed table. The structural check accepted the view. With encoded bytes and no raw dimensions it also accepted a deliberately invalid image that a decoder rejected. Therefore test the actual image, labels and data correspondence before declaring a rendering successful. This is neither a constraint on future AppRay design nor evidence of working native charts. The maintained Desktop guidance also flags a managed startup mismatch at the examined revisions. The package schema requires a policy field outside the reader's accepted set. That is a launch issue independent of the chart contract. No managed launch was attempted.

## 10. Copy, close and repeat without acquiring a collection of models

### 10.1 What a colleague receives

| Output | Example content | Check |
| --- | --- | --- |
| Number | `4` for the August difference. For growth in a sheet expecting percent units, `17,3913043478261`. | Numeric payload without a unit suffix. For a percent-formatted cell offer the fraction `0,173913043478261` explicitly. Never scale twice. |
| Formatted label | “New lending rose 17.39% in August 2026 from July, up 4 million CU.” | Copy as text, separately from the cell value. |
| Image | “New lending · Jan–Oct 2026 · monthly · million CU” with solid actuals, dashed fit through August, dotted September–October scenario and a labeled dividing line. | The picture remains readable at note width without hover. Preserve the visible range and roles. Include the fit dates even with a cropped axis. |
| Summary | “New lending, million CU. Jan–Aug 2026, 8/8 months. Fit R² 0.9773. Ŷ = 10 + 2X + Z. X in index points, Z in survey units. August scenario for Sep–Oct, 29 and 31. Two actuals, 26 and 25. MAE 4.50, RMSE 4.7434 million CU. X alone MAE 3.50. Last actual MAE 1.50. Two cases only.” | Preserve the target transformation, assumptions and score coverage. For an unscored result end with “Actuals pending”. |

**Table** — a tab-separated example for the selected control rows. Keep dates as unambiguous period keys and numeric cells free of footnotes. Offer **Copy all data** by default and **Copy selected rows** explicitly. A missing value leaves the corresponding numeric field empty. Its state remains in a separate field or associated explanation.

```text
Period	Actual (million CU)	Scenario (million CU)	Error (million CU)	State
2026-09	26	29	-3	scored
2026-10	25	31	-6	scored
```

A second transfer control used a decimal comma, tab separators and the period column as text. Parsing with pandas `read_csv(sep="\t", decimal=",", dtype={"Period": str})`, writing XLSX and reopening with openpyxl preserved numerical 0, −2.5, 27.25, −3 and 17.3913043478261, plus genuinely empty cells. The control rows above also reopened with the expected signs and dates. A direct headless Calc conversion exited with 137 and yielded no spreadsheet. This proves a programmatic transfer route only. Native clipboard paste, Excel's locale inference, date recognition and destination cell formats still require a real desktop.

For the figure, an in-memory PNG embedded at 6.3 inches in a DOCX matched the embedded bytes exactly. Rendering the document to PDF and inspecting the page retained the labels, three trace styles and boundary. The SVG control also rendered independently. A real copy test must additionally paste into the target editor, resize, print or export and verify clipped labels, contrast and whether all essential information survived. A picture alone cannot reproduce a fit.

### 10.2 What survives an interaction?

**L1 · Window.** Hold the accepted selection, a bounded number of answers, display data and pending edits in memory. Give each new calculation a request identity. Before presenting a reply compare the current window opening, requested subject, input revision and request. Publish all matching fields together. On cancellation revoke acceptance immediately, signal the worker and drain or release resources separately. On error show the specific obstacle and next action. “October X missing” can preserve the August fit. “Duplicate October inputs” should never show the previous projection under those new inputs.

**L2 · Repeat and close.** A repeat under unchanged inputs can use a verified equivalent result or recompute. A repeat on updated data starts a separate answer. Closing detaches callbacks, releases owned resources and discards session results. This does not recall a copied image, clear an external clipboard, erase notebook output or cancel a separately accepted publication. Explicit saving of a reusable definition and explicit handoff to Forecast are different decisions.

**L3 · Optional handoff.** Only **Send to forecast draft** should offer to transfer selected target values, units, periods, scenario, origin, source and assumption evidence, equation, coverage and limitations. Preview the intended draft and any replacements. The receiving system validates them and may decline. A successful fit by itself creates no Forecast document, approval, message, named Universe series or wiki product. A saved chart for a report is a deliberate release with its own destination.

**L4 · Notebook.** Use the same answer directly. An optional display adapter can return an inline object without writing a file. Here `local_svg` means a small independent renderer supplied by the caller.

```python
from IPython.display import SVG, display
display(SVG(data=local_svg(lines)))
```

A local IPython cell executed the existing monthly-growth handler and the prototype two-factor fit, obtaining **17.391304347826086** and **0.9772727272727272**. The rich display formatter returned `image/svg+xml` for the line chart. The companion PNG probe returned `image/png`. There were no files in the clean working directory. The kernel package was unavailable, so no Jupyter server, notebook frontend or Colab session was tested. A notebook can retain previously displayed outputs or the old value of a variable after an exception. Mark the current attempt before invoking the next one.

### 10.3 Display state is cheaper than a new calculation

A Matplotlib Agg window mock received synthetic button events. **Zoom from March**, **Hide Z trace** and **Copy** left one fit, R² 0.977273 and eight training rows. The model still named Z. The image was cropped to the visible months and the full result copy contained ten rows. **Fit visible** triggered a second fit, R² 0.950000, six training rows and a subsequent eight-row copy including two predictions. Coefficients happened to stay at 10, 2 and 1. Comparing the equation alone would have missed the sample change. The earlier copy remained separate.

An event held a 6,000-row worker while a replacement 120-row request completed. After release the old reply failed the request check. The same check refused a cancelled ticket and a reply after close. These controls demonstrate rejection of stale results in a single-window prototype. They do not prove immediate worker termination or race-free native presentation.

In an empty working directory the plain SDK call left zero files after closing. The mock also left zero there. A separate local Windows execution client left **23 technical files** under its managed profile after one successful action and close, including state and timing information. The count is environment-specific. The result view delivered no artifact. Neither an empty output list nor a directory count establishes absence of technical writes elsewhere. Keep normal execution records distinct from temporary working data and deliberately saved answers.

### 10.4 What to optimize before adding infrastructure

Linux, Python 3.12.16, NumPy 2.3.5, SciPy 1.17.0, Matplotlib 3.10.8, one numerical thread. The table shows milliseconds, median of 15 warm trials after one warm-up. It measures a local prototype without network access, database reads, GUI startup or a full managed run.

| Rows | Prepare and join | Estimate | Select display points | Render 600 × 240 PNG | Display / training / full copy |
| --- | ---: | ---: | ---: | ---: | --- |
| 120 monthly | 1.61 | 0.42 | 0.43 | 49.18 | 120 / 119 / 120 |
| 6,000 weekdays | 136.50 | 0.77 | 12.81 | 50.45 | 1,295 / 5,999 / 6,000 |

**Reproduction.** Use months January 2015–December 2024 or consecutive weekdays starting 3 January 2000, without holiday adjustments. For zero-based i and length n set x = cos(i/17) + i/n and y = 100 + 3x + sin(i/23). At offsets 3, 7 and 11 from the midpoint put 130, 82 and a gap in y. Construct date dictionaries in opposite orders, intersect and sort the keys, gather columns and test finiteness. Fit all valid rows. Split lines at gaps before assigning points to floor(600i/n). In each contiguous run retain first, last, minimum and maximum per bucket, deduplicate positions, restore order and retain gap positions. Render the reduced line on a full-size canvas with an axis label and title. Keep all original rows for exact lookup and transfer.

For 6,000 dates, taking every tenth value missed both extremes and the gap, giving roughly 96.43 to 106.69. The run-aware selection retained both extremes and both sides of the gap. It can still hide lesser movements and costs more around many gaps. Restrict it to line drawing. Rebuild the view from full values when zoomed. Do not use the approximation for fit, loss, lookup, copied tables or an unlabelled sample of a scatter plot.

**A result that changed the recommendation.** Preparing the long series was initially much slower than fitting it. A paired rerun changed only the key representation after fixing frequency. Native NumPy date keys took 137.62 ms. Converting to integer indices in the same time unit and joining took 2.59 ms. Arrays agreed including the gap. R² stayed 0.883797. The monthly pair took 1.59 and 0.052 ms with R² 0.219146. Keep the calendar and time unit with the keys. Month indices and day indices cannot be mixed. Improve local alignment before proposing remote execution.

A **separate** timing control used the existing change adapter on one stock series, monthly closes or weekdays as above, amounts 100 + i, and absolute differences between successive observations. With dataset creation outside the timer, one warm-up and three timed calls, all n − 1 differences were 1. The median was 92 ms for 120 and 5.44 s for 6,000. The result included derivation evidence with unknown assessment on the synthetic metadata. These timings include work absent from the numerical prototype. They cannot establish production response time or identify a single bottleneck. They do support reusing an existing result on a view change and profiling the full method before promising immediate recalculation.

## 11. Reproduction, scope and transfer to the target model

### 11.1 A small independent check of the main result

This code needs NumPy and the Python standard library. The second solution uses exact rational arithmetic on this full-rank fixture. It deliberately avoids calling the numerical solver twice. The short check assumes eligible data and full rank. Use section 6 for those cases.

```python
from fractions import Fraction as F
import numpy as np

y = [13, 13, 15, 19, 21, 21, 23, 27]
x = list(range(1, 9))
z = [1, -1, 0, 0, 0, 0, -1, 1]

def rational(columns, target):
    p = len(columns)
    g = [[F(sum(a*b for a, b in zip(u, v))) for v in columns + [target]]
         for u in columns]
    for j in range(p):
        g[j] = [v/g[j][j] for v in g[j]]
        for k in range(p):
            if k != j:
                g[k] = [a-g[k][j]*b for a, b in zip(g[k], g[j])]
    return [row[-1] for row in g]

def estimate(factors, future):
    m = np.array(factors, float).T
    mean, scale = m.mean(0), m.std(0)
    d = np.c_[np.ones(len(y)), (m-mean)/scale]
    limit = max(d.shape) * np.finfo(float).eps
    b, _, rank, _ = np.linalg.lstsq(d, y-np.mean(y), rcond=limit)
    assert rank == d.shape[1]
    slope = b[1:]/scale
    beta = np.r_[np.mean(y)+b[0]-mean@slope, slope]
    cols = [[1]*len(y)] + factors
    exact = rational(cols, y)
    np.testing.assert_allclose(beta, list(map(float, exact)), atol=1e-12)
    def dot(row):
        return sum(a*v for a, v in zip(exact, row))
    fitted = [dot(row) for row in zip(*cols)]
    np.testing.assert_allclose(np.mean(y)+d@b, list(map(float, fitted)))
    sse = sum((a-f)**2 for a, f in zip(y, fitted))
    prediction = [dot([1]+row) for row in future]
    trial = np.mean(y)+b[0]+((np.array(future)-mean)/scale)@b[1:]
    np.testing.assert_allclose(trial, list(map(float, prediction)))
    return 1-sse/176, prediction

runs = [estimate([x], [[9], [10]]), estimate([x,z], [[9,1], [10,1]]),
        (None, [y[-1], y[-1]])]
assert [r for r, _ in runs] == [F(21,22), F(43,44), None]
actual = [26,25]  # revealed only after both fitted paths are frozen
for r, pred in runs:
    e = np.array(actual) - np.array(pred, float)
    print(r, list(map(float, pred)), abs(e).mean(), np.sqrt((e**2).mean()))
```

### 11.2 What the seven checks establish

| Code | Evidence | Important boundary |
| --- | --- | --- |
| A1 | Scaled least squares, rational elimination and direct checks of the fitted rows, hidden outcomes and losses | Synthetic arithmetic, no claim of economic validity or execution in EViews |
| A2 | Handler and SDK probes, actual Universe integration, 50 input permutations, omitted dates, zero, conflict and shorter Z | The common eligibility grid and explanatory interface remain proposals |
| A3 | Tab-delimited scenario parser, one missing factor, later factor scenarios and a lagged target | No real-time vintage archive or live forecast round |
| A4 | Button callbacks, two line renderers, tabular round trip, image in a rendered document | No native Windows clipboard or full assistive technology trial |
| A5 | Independent shocks, changing dispersion, serial dependence and a plotted seven-interval security example | Constructed examples only. No out-of-sample market evidence |
| A6 | Plain calls, an IPython cell, temporary mock and Windows execution adapter, with directory checks | No installed-client session, managed launch, hosted notebook or human observation |
| A7 | Warm timings, missing-point and extrema controls, deliberately delayed completion | Single machine and a limited event model. No capacity guarantee |

**Deliberately deferred.** Arbitrary equation syntax, automatic factor selection, a model library, saved fitted models, EViews projects, recursive forecasts, automatic inference, automatic seasonal adjustment, forecast combinations, trading signals, report authoring and a general graphics language all add decisions beyond the immediate question. A standard calculation may still consume an already qualified adjustment. Require a concrete missed task before expanding the initial set.

**Open tests that could change the choice.** Give economists the same ten months and ask for August growth, fit through August, October's required inputs and the variant with smaller observed error. Repeat with July missing, Z starting in March and a rendered copy shown to a second reader. Record sample mistakes and misread scenarios as well as time. Prefer the reserve-first path if it materially reduces leakage without delaying routine fits. Reject an adapter that loses a gap, changes a unit, activates twice, or exposes an old selection after replacement. Test the final destination and actual accessible controls before claiming equivalence.

### 11.3 What should enter consolidation

The maintained scientific treatment already distinguishes series identity, missing calendar periods, observation vintages, changing seasonal endpoints, common movements, matched forecast cases, effective requests and delayed feedback. The quarterly target establishes a useful precedent for local calculations. The current Desktop recovery account covers managed tasks. The Desktop guidance on managed entry was checked through Stratbox revision `239e97b152e408b78035b6fece3fb83abda2af4a`. A temporary chart has a shorter lifetime. The following refinements preserve those distinctions. The three-action menu, precise solver policy and renderer arrangements remain research proposals.

| Level and status | Basis | Observable obligation | Mechanism and responsible component | Test that exposes a wrong design |
| --- | --- | --- | --- | --- |
| Science · refine | RESE-017 and 018, selection and cutoff evidence, U1–U3 | One economic observation per role and date, plus visible losses | Stratbox selects an edition, proves coordinates and checks occurrence status | Count 16 contributions or 9 inclusive rows as eight usable facts |
| Science · refine | RESE-022, S6–S9, T1–T3 | A gap keeps its date. Fit and prediction answer separate questions. | Stratbox expands dependencies, freezes the origin and uses separate masks | Return +6 as August monthly change or give a score before reveal |
| WHAT · propose | The short interaction and the common example | Chart, change or fit directly from a selection. Leave without saving. | Desktop and notebook expose compatible actions over the active question | Demand a project, output folder or methodology ID to see R² |
| HOW · propose | RESE-020, common sample and copy tests | Preserve original Y, dates, terms and reasons across drill-down and copy | Application coordinates current result and explicit comparison on common support | Removing two Z months makes a direct before/after comparison appear valid |
| Architecture · propose | RESE-022 and 024, two independent renderers and target AppRay responsibilities | Same economic labels and evidence with or without a graphical host | Stratbox prepares semantic data. Application binds explanations and delegates presentation. | Removing the graphics package prevents a table or changes a coefficient |
| Architecture · refine | Forecast evidence and the delayed-reply example | Analysts can stop after inspection. Transfer is deliberate. | Execution layer manages temporary work. Forecast admits only an explicit draft. | Closing the chart creates a saved model, or a late result replaces the current one |
| LLD · candidate | N1–N7, U3 and control outcomes | Defined rank, units, training sample, prediction support and explicit refusal | Numerical method checks scale and rank. Selection owner validates periods. Scoring joins frozen cases. | Return R² for constant Y, score later X as known, or use a reduced display series for fit |
| LLD · candidate | G1–G5, presentation replacement and clipboard probes | Copy what the analyst can identify. Keep full data independently available. | Presenter checks revision and output capability. Adapter separates contiguous runs and confirms the requested representation. | Toggle Z to refit, bridge July, accept undecodable output or apply a draft to a new scenario |

## 12. External evidence

| Code | Source | Specific claim supported |
| --- | --- | --- |
| E1 | [EViews Help, Estimating a Regression Model](https://help.eviews.com/content/demo-Estimating_a_Regression_Model.html) | The demonstration loses an initial observation after a transformation and offers a graph of actuals, fitted values and residuals. |
| E2 | [EViews Help, Equation Output](https://help.eviews.com/content/Regress1-Equation_Output.html) | Explains in-sample R², the adjusted measure, coefficient standard errors, test statistics and probabilities. |
| E3 | [EViews Help, Forecasting from Equations in EViews](https://help.eviews.com/content/Forecast-Forecasting_from_Equations_in_EViews.html) | Describes the forecast interval, future independent variables, the treatment of lagged outcomes and the need for observed target values for evaluation. |
| E4 | [EViews Help, Forecast Evaluation](https://help.eviews.com/content/series-Forecast_Evaluation.html) | Uses a comparison period with observed targets and lists MAE and RMSE among the forecast error measures. |
| E5 | [Hyndman and Athanasopoulos, Time series regression models](https://otexts.com/fpp3/regression.html) | Explains spurious regression, residual dependence and the distinction between forecasts using advance information and later observed predictors. |
| E6 | [Hyndman and Athanasopoulos, The forecaster’s toolbox](https://otexts.com/fpp3/toolbox.html) | The forecast accuracy discussion identifies instability of percentage errors around zero and the need for a meaningful zero. |
| E7 | [NumPy, linear least squares](https://numpy.org/doc/2.3/reference/generated/numpy.linalg.lstsq.html) | Defines the least-squares return values, numerical rank, singular values and relative cutoff. |
| E8 | [LAPACK Users’ Guide, Linear Least Squares Problems](https://netlib.org/lapack/lug/node27.html) | Distinguishes full-rank least squares from minimum-norm solutions for deficient designs and describes orthogonal and singular-value methods. |
