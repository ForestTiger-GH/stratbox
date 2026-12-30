# Standard calculations, seasonal adjustment and related series in Strategy Box

**RESE-022 · 30 December 2026 · Economic series, callable methods, X-13ARIMA-SEATS, analytical context and reproducible decisions**

**Recommendation for review.** Give every selected indicator a short list of calculations that make economic sense for it. Let the same selection and method work in a notebook, a workbook build and an application. Start with calendar comparisons, cumulative amounts, time aggregation, shares and rate changes. Give seasonal adjustment its own reviewable statistical profile. For a quick look, show the nearest useful definitions and components first. Add measured relationships only when the evidence survives checks for common trends, shared inputs, seasonal effects and selection among many candidates.

**Verified in this study.** The existing engine reproduced a quarterly flow and a closing balance, withheld the quarterly total when a summand was missing and exposed a mismatch between two representations of economic time. On 82 monthly lending observations, October growth of **+4.08%** in the raw ruble amounts became **−6.68%** with X-11 and **−3.18%** with SEATS inside X-13. Both runs raised calendar-related warnings. In 500 simulations with independent persistent series, 410 searches found an absolute correlation of at least 0.50. Only 12 retained that strength and direction on fresh observations. These are experimental results. The catalogue, statistical admission rules, client calls and interaction examples below are proposals. The experiments confer no official status on the estimates and introduce no product implementation.

## Contents

1. **One indicator, several economic questions.** Start with the answer an analyst should be able to inspect.
2. **What the engine already proves.** Trace calls through the current contracts and locate the gaps between them.
3. **A callable catalogue.** Separate a method, its economic application, a request and a retained answer.
4. **The calculation families.** Specify the arithmetic, domains of validity and reasons for declining a calculation.
5. **How periods compose.** Work through cumulative data, quarterly flows, balances, shares, corrections and rounding.
6. **Seasonal adjustment as a statistical decision.** Choose an estimand, a calendar, a decomposition and a review policy.
7. **What X-13 returned.** Compare engines, specifications, aggregation orders, endpoint revisions and failure cases.
8. **How to run X-13 through Strategy Box.** Bind the provider, verify its evidence and operate with limited capabilities.
9. **What a related indicator means.** Distinguish definitional context, economic hypotheses and measured co-movement.
10. **How to test a relationship.** Quantify trend, seasonality, persistence, search bias and stability out of sample.
11. **What the analyst sees.** Compare small previews, an inspector, notebook calls and prepared tables.
12. **Where calculations live.** Follow a result through records, Universe, products, updates and optional forecast work.
13. **How to test and introduce the design.** Define release criteria and decisions that require further evidence.
14. **Reproducible experiments.** Supply the fixed panel, controls, executable examples and replay instructions.
15. **External evidence.** Identify the specific statistical and methodological claims supported by each source.

## 1. One indicator, several economic questions

### 1.1 The first minute

Select **new lending to resident legal entities and individual entrepreneurs, country total, all currencies and precious metals, October 2026**. The amount is 7,975,516 million rubles in the fixed example. An analyst preparing a briefing may ask whether business expanded, whether the quarter was strong, what explains the movement, and whether households behaved similarly. Each question needs a different comparison.

| Code | Question | Answer on the fixed panel | What a reader must see |
|---|---|---|---|
| Q01 | How much was issued? | 7,975.516 billion rubles | One month's new lending, expressed in rubles. |
| Q02 | Was it more than in September? | +312.392 billion, or +4.08% | September was 7,663.124 billion. These are unadjusted amounts. See the currency comparison below. |
| Q03 | Was it more than a year ago? | −16.47% | October 2025 was 9,548.119 billion. |
| Q04 | How did the last complete quarter compare? | Q3 amounted to 22,986.113 billion, +8.19% quarter on quarter and −1.16% year on year. | July through September. October belongs to an incomplete Q4. |
| Q05 | How much of Q3 was ruble lending? | 93.344% | Sum ruble flows and total flows separately before division. |
| Q06 | What happened after allowing for the usual October pattern? | Two experimental adjusted changes are negative. A calendar warning remains open. | Preserve the raw answer, show the method and review status, keep both estimates out of the default headline. |
| Q07 | What else should I look at? | Currency components, related outstanding debt, then a comparison with household lending | State why each series is nearby. A component, a stock and a statistical peer play different roles. |

Here and below **business** is shorthand for that specified borrower perimeter. The source definitions distinguish amounts lent during a month, balances outstanding and overdue balances [E01]. Neither the business total nor a currency component is a measure of repayments. A change in the balance can include transactions, valuation effects and other changes [E02].

**One title can hide two legitimate growth rates.** The Bank of Russia's October 2026 lending release reports 7,976 billion rubles of new lending and a monthly increase of **4.4%**. The quantity agrees with F at its published rounding. The release explicitly excludes exchange-rate revaluation from the growth measures [E16]. Direct division of the two nominal ruble amounts gives **4.08%**. For the balance the contrast is **1.7%** in the release and **1.283%** from the two nominal balances. Neither pair is interchangeable. The X-13 experiments here use the raw ruble amounts. They do not reconstruct the publisher's valuation adjustment.

A useful application can answer Q01–Q05 without model estimation. Q06 can take place separately and be reviewed once for a selected use. Q07 can start with stable economic relationships even on the first day of a new series.

### 1.2 What should be universal

**1.2.1** Make the act of asking universal. An indicator selected in a workbook, a notebook column with declared meaning, a row from harmonised records and a query against a fixed Universe edition can all ask for `change.yoy_pct`. Return either a comparable answer or the exact fact needed to establish one. A table of 100 series can produce different reasons for the 100 members.

**1.2.2** Give each calculation a single economic definition across all clients. Examples include the meaning of “previous”, the treatment of an absent February, the identity of the denominator and the meaning of an annual rate. A button label, a spreadsheet formula and a database function are poor places to decide those questions independently.

**1.2.3** Distinguish four uses. An analyst can explore a provisional result, quote a reviewed result, reproduce a historical result, or request a new calculation using the latest eligible data. An old answer can remain reproducible while its headline has gone stale. A calculation can be valid for exploration while a publication check fails.

### 1.3 Where a standard method ends

The standard catalogue supplies reusable operations such as a quarterly sum or a share. A domain can state that the denominator for a particular arrears share includes the overdue amount. An analyst can combine approved operations into a personal indicator. A product can select the approved indicators to display. This division lets economic knowledge accumulate without making every local expression a system-wide standard.

Use the same distinction for contextual information. “Ruble loans are a component” is a relationship grounded in meaning. “These two series moved together” is a computation over a specific sample. “This series helps anticipate another” is a separate forecasting claim. Only the first two are needed for a useful initial product.

## 2. What the engine already proves

### 2.1 The usable starting point

The following results concern Strategy Box as examined on 30 December 2026. Paths in this section are implementation landmarks relative to the statistical package. They identify where to verify each claim.

| Code | Existing mechanism | Verified behaviour | Implication for the target design |
|---|---|---|---|
| I01 | `shared/data/datasets/calculations.py` and `actions/commands/calculate` | Changes, index transformations, cumulative flows, ratios and bounded formula arithmetic use observations, metadata and derivation evidence. Change supports absolute and percentage modes at the calculation layer. | Reuse qualified arithmetic. Expose economically named choices with explicit settings. |
| I02 | `shared/data/datasets/derivation.py` and `shared/data/qualifications` | The default grain carries metric, subject, unit, scale, perimeter, frequency, basis and several dimensions. Scientific applicability checks can require additional identities. | A match on the grouping key alone leaves the method, reference population and edition to be checked. |
| I03 | `shared/data/timeseries_operations.py` | Preparation selects one grain, orders rows by the string representation of their period and retains period objects. Partitioning separates multiple grains. | Verify actual economic ordering, boundaries and gaps after selection. |
| I04 | `shared/time/aggregation.py` and `shared/data/period_conversion.py` | A time conversion can select the closing value, sum required observations, take a native comparison, use a December cumulative value or difference cumulative endpoints. Missing dates are explicit. | Keep these rules and their input dates. Add a verified conversion between interval observations and regular sample labels. |
| I05 | `core/processing/adjustment.py` and `shared/data/timeseries.py` | The engine asks a `seasonal_adjustment` provider for a typed result, checks identity, dimensional consistency, finite output, mandatory checks and complete assessments. | The provider is a useful integration point. Statistical evidence still needs an owner and an independent acceptance rule. |
| I06 | `operation.calculation.apply_table` | This operation partitions a table and maps `operation.timeseries.adjust` over members with separate outcomes. | Its present behaviour is specific to adjustment. A general batch request must bind a method and its operand roles explicitly. |
| I07 | Domain declarations and `shared/data/indicator.py` | Reviewed domain calculations and workbook treatments already express economic choices, including the distinction between native and display scales. | Derive the user vocabulary from approved treatments and common operations. Keep display conversion at the edge. |

Loading four domain catalogues yielded 12 calculation declarations in the central bank domain, five for finance ministry data, three for tax statistics and one for official statistics. These 21 declarations include specialised models and crosswalks. Counting them does not tell a user how many generic operations apply to a chosen series. The useful question is which meaning, method and inputs travel together.

No built-in X-13 execution and interpretation path or general statistical neighbour service was identified in the inspected statistical package. Existing adjustment tests include synthetic providers. A successful synthetic test establishes the calling convention and acceptance behaviour.

### 2.2 Probes through the public invocation path

The first five rows below use `StrategyBox.invoke` with the actual operation or command. The sixth uses the lower-level function with explicit settings, a separate capability.

| Code | Probe | Observed outcome | Decision it motivates |
|---|---|---|---|
| V01 | Monthly business issuance, `operation.timeseries.aggregate` with `quarterly/sum` and an explicit end of December 2026 | Q3 was 22,986,113 million. Q4 had no value. The series assessment was partial. | Let a valid point remain available with its own coverage while disclosing the incomplete selection. |
| V02 | Corresponding debt, `quarterly/end` | Q3 closed at 91,110,656 million. Q4 had no closing observation. | Use the requested closing observation. |
| V03 | Sum a stock or select a flow as the closing stock | Both failed with `timeseries.semantics_required`. | Explain the alternative before submission. |
| V04 | Remove August from the Q3 flow by setting it to missing | Both Q3 and Q4 had no value in the bounded output. | Show the missing months. A user can ask explicitly for a partial interval. |
| V05 | Two monthly stock observations dated 1 January and 1 March, valued 100 and 120, sent to `command.calculate.change` and `operation.calculate.change` | Both default calls produced an absolute change of 20. | The default comparison uses adjacent supplied rows. Calling it “monthly change” would overstate what was checked. |
| V06 | Same data, `calculate_change` with `mode=percent` and `calendar_lag_months` | Lag 1 failed with `calculation.selected_period_missing`. Lag 2 produced 20%. | Bind a calendar distance explicitly. A typed public request should expose the economic choice without requiring internal settings. |

In a second percentage probe, 0 to 10 returned an undefined result with `prior_zero`, −10 to +5 returned `sign_change`, 100 to 0 returned −100%, and −10 to −5 returned −50% with `comparable`. The last result follows division by a negative base. In a deficit briefing the user will often mean that the deficit narrowed by five units. Require an explicit signed measure policy before publishing that percentage.

### 2.3 A real gap between otherwise useful calculations

The fiscal calculation accepts `flow` with a cumulative basis and produces `flow` with `period_flow` and an interval. A regular time-series conversion recognises a separate `flow_ytd` kind for endpoint differencing. Its period reader accepts aligned calendar labels and closing dates. A pair of interval boundaries is a different representation.

A controlled fixture used 83 consecutive monthly cumulative revenue observations. The fiscal profile produced all 83 interval flows. Preparing one typed series preserved pairs such as `(2026-11-01, 2026-11-30)`. Passing it directly to the quarterly sum raised `timeseries.invalid_periods`. A control mapping the known complete monthly intervals to their closing dates produced 27 quarters. All 27 matched direct differences of the corresponding cumulative endpoints. Omitting February 2020 from the fiscal input raised `calculation.ytd_period_gap`.

**Proposal.** Add a shared, checked step for projecting economic intervals onto a regular axis. Verify that every span is exactly one expected unit under its calendar, that the basis has been converted, and that coordinates and editions remain comparable. Keep the original bounds in the evidence. A row for January through August and a row for August alone can end on the same day. Dropping the start date before checking it can turn cumulative data into false turnover.

### 2.4 A second gap at the numerical boundary

A deliberately trivial local provider returned the input unchanged, correctly identified the original, set both assessments to complete and asserted the two required diagnostic flags. A two-point regular series succeeded. So did a two-point sequence ordered March then January. Setting the residual-seasonality flag to false caused both requests to fail with `timeseries.diagnostics_not_admitted` among the diagnostics. In the actual X-13 executable even 24 monthly observations failed for the specification in section 7.

These results describe different responsibilities. A generic contract can check a typed object and its declarations. Statistical admission must verify the calendar grid, the estimation procedure, the returned dates and the underlying evidence for those declarations. Unchanged values can be legitimate in particular cases. Comparing bytes with the input would be a poor substitute for those checks.

Thirty selected existing tests passed locally across six modules covering adjustment acceptance, time-series preparation and batching, period conversion, quantity outputs, scientific profiles and calculation guards. The probes above are additional targeted experiments. They do not establish end-to-end readiness of an application or every domain.

## 3. A callable catalogue

### 3.1 Four alternatives

| Code | Design | Advantage | Cost or failure mode | Recommended use |
|---|---|---|---|---|
| A01 | A collection of small Python functions accepting arrays | Fast experimentation, simple mathematics | Each caller has to reconstruct the calendar, scale, admissibility and lineage. | Internal numerical kernels and explicitly exploratory inputs. |
| A02 | A separate action for every combination of domain, indicator, method and surface | Strong names and tight domain control | The same month comparison proliferates. Applications drift apart as rules change. | Specialised economic methods with a genuinely different definition. |
| A03 | A formula editor as the main entry point | Flexible combinations, good for advanced users | A user must remember the exact recipe for common requests. Difficult to govern a model fit or a search over thousands of candidates. | Composition of reviewed operations and named personal definitions. |
| A04 | A catalogue of typed methods, approved applications and executable bindings | One economic request across sources, reusable tests, discoverable limitations | Requires explicit metadata, compatibility tests and someone to settle conflicting defaults. | Primary user-facing model, reusing existing commands and providers. |

**3.1.1** Choose A04. Generate convenience functions and menus from the same descriptions. Use A01 inside approved bindings, A02 where domain knowledge changes the arithmetic, and A03 when a user wants to save a composition. The catalogue should be a view of declared capabilities. Avoid another handwritten list of implementations beside the action catalogue.

### 3.2 Objects and their separate jobs

| Code | Object | Minimum information | Example |
|---|---|---|---|
| C01 | Selection | Source and fixed edition or local snapshot, series coordinates, measure and scope, coverage, period axis, value states | Country business lending F, RUB millions, monthly period flows, January 2020 through October 2026 |
| C02 | Method | Stable public name, meaning, operand roles and cardinality, parameter types, applicability predicate, output kind, diagnostics, test cases | `change.yoy_pct` requires a target and the same period one year earlier. |
| C03 | Economic profile | Allowed calendars, input bases and transformations, role relationships, comparison exceptions, rounding and review rules | A published sector definition supplies a valid total for a share. |
| C04 | Binding | Existing action or provider, input and output ports, supported capabilities, numerical policy, equivalence and failure checks | `operation.timeseries.aggregate` with `PeriodConversion("quarterly", "sum")` |
| C05 | Plan | Resolved selections and editions, parameters including defaults, ordered dependencies, extra history, expected evidence and write permissions | Read an earlier quarter to support the requested change. Return only the visible range. |
| C06 | Run | Resolved plan, actual implementation and environment, status by member, values, evidence, timings and failures | A monthly adjustment with an actual horizon longer than requested |
| C07 | Result use | Intended audience and purpose, retained reference, warnings, approval if required, validity and refresh conditions | One figure in a note, pinned to its denominator and calculation |

A personal definition can refer to C02 and C03. It should survive the loss of a particular display title. A provider can implement several C04 bindings. Its availability should never determine the economic meaning of a method selected yesterday.

### 3.3 A narrow user contract

The following Python-shaped calls specify a **proposed** interface. The live invocation in section 14 uses the existing API. The caller can start with one line even though the engine resolves a complete plan.

```python
calc.methods(series=loans, purpose="explore")
calc.describe("change.yoy_pct")
annual = calc.run("change.yoy_pct", loans)
monthly = calc.run("flow.from_ytd", receipts, calendar="calendar_year")
quarter = calc.run("period.sum", monthly, to="quarter")
mix = calc.run("share.pct", part=ruble_loans, whole=loans, to="quarter")
plan = calc.plan("seasonal.x13", loans, profile="monthly_flow_review")
adjusted = calc.run(plan)
calc.explain(quarter, at="2026-Q3")
calc.related(loans, at="2026-10", types=["definition", "association"], limit=3)
```

**3.3.1 Discovery.** Each suggestion carries a readable name, the expected answer and unit, the operand roles, a status and a reason. The useful statuses are ready, needs a choice, missing evidence, unsupported for this measure, provider unavailable and review required. An inapplicable result can still teach the user that a balance has a valid closing value.

**3.3.2 Binding.** Select the approved profile for this measure, geography, frequency, adjustment state and purpose. Show a short choice when two profiles answer different questions. Pin resolved defaults in the plan. A fuzzy search result becomes a verified selection before arithmetic. A name match never supplies the denominator.

**3.3.3 Planning.** Expand dependencies before restricting the display range. A request for quarterly year-on-year flows for 2026 Q3 needs six specific months across two quarters. A rolling chart may need the intervening observations too. An X-13 request has an estimation span independent of the visible window. The user can see what additional data the plan requires.

**3.3.4 Execution.** Bind named roles to inputs, validate the economic grain, evaluate each node once, and retain statuses per point and per member. Separate the primary series from intermediate components, supporting calendars, evidence and diagnostics. Bulk calls return every requested member, including refusals. Preserve input order and stable identities across parallel workers. Cancellation yields a visible incomplete run and leaves the previous published product intact.

**3.3.5 Explanation.** An answer should be readable without the software. For example, “Q3 issuance equals July 8,139,930 plus August 7,183,059 plus September 7,663,124, all in millions of rubles. Three of three months are present. The displayed value is 22,986.113 billion.” A second level gives the exact operands, source uses, edition, parameters, transformations and checks.

### 3.4 Minimal descriptor and output states

One descriptor should be sufficiently precise to compile into a menu choice, a notebook function and an acceptance test. This is an illustrative schema for a strict ordinary growth profile.

```json
{
  "method": "change.yoy_pct",
  "roles": {"series": "one ordered economic series"},
  "comparison": {"relation": "same_period_previous_year", "calendar": "from_series"},
  "required_equal": ["definition", "population", "unit_basis", "coverage", "adjustment"],
  "base": "strictly_positive",
  "current": "nonnegative",
  "missing": "emit_reason_per_point",
  "output": {"kind": "relative_change", "unit": "percent", "scale": 1},
  "evidence": ["current", "baseline", "period_map", "comparability", "precision"]
}
```

The machine representation must use declared types and enumerations for these fields. Free text here explains the intention. A parameter such as `to="quarter"` on a share expands into two compatible aggregations and a division. If the roles need different time treatments, the profile must resolve them first.

| Code | Distinction the response must preserve | Example |
|---|---|---|
| S01 | Numeric value, including reported or derived zero | A genuine zero current flow implies −100% against a positive base. |
| S02 | No eligible observation | August has not been published, was withheld, was absent from the selection or was rejected. Keep the specific reason where permitted. |
| S03 | Undefined mathematical expression | A zero denominator precludes a percent. The absolute change may remain available. |
| S04 | Incomparable economic meaning | The population or basis changed. An approved bridge could produce a separately labelled series. |
| S05 | Incomplete requested coverage | One month of Q4 is known. Offer October or an explicitly partial interval. |
| S06 | Execution unavailable or failed | Missing executable, timeout, malformed output or an unavailable source. Preserve the actual cause. |
| S07 | Numeric estimate awaiting review | A decomposition succeeded with residual calendar concerns. An analyst can inspect it under the applicable policy. |
| S08 | Withdrawn, superseded or stale use | A new source correction changed a cited point. Retain the earlier evidence and mark its use. |

Keep value origin, calculation status, coverage and permission to publish as separate fields. A numeric zero, a null value and a withheld cell must remain distinguishable through Python, tables, database adapters, exports and charts. Map these distinctions into the existing assessment and qualification model. The codes above are research labels.

## 4. The calculation families

### 4.1 The initial common vocabulary

Let `x[t]` be an observation on an economic axis, `p(t)` its calendar predecessor, `y(t)` its comparable year-earlier period and `b` an eligible baseline. Formulas use native precision. Labels are proposed public method names. Each can have more than one approved binding.

| Code | Method and question | Calculation and result | Essential checks |
|---|---|---|---|
| M01 | `change.absolute` — how much changed? | `x[t] − b` in source units. A stock gives a net change over an interval. | Name the two endpoints. A change in a flow compares two intervals. |
| M02 | `change.previous_pct` — how fast versus last period? | `100 × (x[t] / x[p(t)] − 1)` | Monthly means previous calendar month, quarterly means previous quarter. Keep the axis and valuation basis explicit. |
| M03 | `change.yoy_pct` — versus a year ago? | `100 × (x[t] / x[y(t)] − 1)` | Same calendar position, accumulation window, adjustment state, scope and definition. |
| M04 | `change.since_start` — since the beginning of the year? | For a closing stock, compare with the last eligible close before the year. For a flow, build the cumulative interval. | Label the baseline, reset rule and use of absolute or relative change. A YTD flow is a different quantity from growth in a stock. |
| M05 | `change.points` and `change.basis_points` — how much did the rate move? | Subtract two percent values for percentage points. Multiply that difference by 100 for basis points. | Convert fractional rates to percent first. Identify a genuine rate or share. |
| M06 | `index.to_growth` — what growth is already encoded? | Subtract 100 from a percent index based on 100, or subtract 1 and multiply by 100 for a factor. | Native base and comparator must be established. An index of 105 can already mean +5% year on year. |
| M07 | `flow.from_ytd` — what occurred in the period? | First period equals cumulative amount. Otherwise subtract the cumulative value immediately before the interval. | Additive measure, same reset cycle, perimeter, valuation and coherent revisions. |
| M08 | `flow.to_ytd` — how much since reset? | Sum the non-overlapping flows from the start of the fiscal cycle through the target. | Require all intervals or a verified cumulative anchor plus the complete remainder. |
| M09 | `period.sum` — what was the turnover? | Sum complete non-overlapping flows in the target window. | Verify additivity along **time**. Monthly unique customer counts generally overlap. |
| M10 | `period.close` — what was outstanding? | Select the observation at the required closing instant. | A mapped reporting date must be justified. Earlier observations require a distinct as-of policy. |
| M11 | `period.mean_weighted` — what was the average rate? | `sum(w × x) / sum(w)` with documented weights. | Match the weight to the economic exposure. Verify the total and unit. |
| M12 | `share.pct` — what fraction belongs to a part? | `100 × part / whole` | Verify inclusion and an eligible positive whole at the same grain. Check bounds with the applicable source precision. |
| M13 | `ratio.per_unit` — how much per unit? | `k × numerator / denominator` in a derived unit | Resolve the reference population, scaling factor and time convention. The result can exceed 100. |
| M14 | `spread.points` — how far apart are two rates? | Left rate minus right rate on a common scale | Preserve direction, horizon, instrument and observation basis. |
| M15 | `period.same_window_yoy` — how does the year so far compare? | Compare current cumulative value with the same span a year ago. | Keep elapsed bounds visible. An annual total and an eleven-month total are incompatible. |
| M16 | `reconcile.components` — does the total agree? | Report `total − sum(parts)`, coverage and tolerance | Require a declared partition. Distinguish missing components, overlaps and rounding. |

**4.1.1** Prefer a short everyday list. For a monthly flow display previous month, year earlier, quarter, cumulative amount, composition and seasonal adjustment if eligible. For an outstanding balance begin with net change, percent change, closing balance and composition. For an interest rate begin with point changes, spreads and an appropriate period average. Show the rest on demand.

**4.1.2** A published zero base, negative base, sign transition and very small positive base deserve separate reasons. For ordinary growth require a positive base and a nonnegative current amount. A signed series can expose absolute movement, a clearly defined change in magnitude or a domain-approved comparison. An amount going from −10 to −5 improves by 5 and its absolute magnitude falls by 50%. Neither label should be inferred solely from its sign. A small eligible denominator can produce a mathematically correct but unstable percent. Flag it against the precision or materiality defined for the measure.

**4.1.3** Resolve three independent questions for a growth rate. Which two periods are compared? Which valuation convention is used? Which calendar and seasonal effects have been removed? Let a reader choose direct arithmetic on reported amounts, a publisher-supplied rate or an independently reconstructed comparable-basis measure. Record whether each result is observed as published or locally calculated. An exact constant-exchange-rate calculation can require instrument or currency detail, exchange rates, flow timing, exclusions and the publisher's convention. A combined foreign-currency and precious-metal amount cannot determine all those adjustments. Preserve the published figure when available. Otherwise decline an exact replication claim and offer the ordinary nominal calculation with its own label.

### 4.2 Additional methods worth standardising

| Code | Method family | Definition or example | Admission boundary |
|---|---|---|---|
| N01 | Rolling totals and moving averages | Trailing 3, 4 or 12 complete periods. A trailing twelve-month flow is the sum of twelve monthly amounts. | Require a declared minimum coverage and anchoring rule. A centred smoother consumes future observations and requires a retrospective label. |
| N02 | Annualised momentum | `100 × ((x[t] / x[t−h])^(m/h) − 1)` where `m` is periods per year. For flow momentum compare like windows. | Use positive levels, a suitable series and a declared adjustment basis. A +2% quarter implies +8.2432% annualised [E03]. |
| N03 | Compound growth over several years | `100 × ((end / start)^(1 / years) − 1)` | Use elapsed years under a declared convention. Keep both endpoints and the horizon. |
| N04 | Rebase and chain | Fixed-base series `100 × x[t] / x[base]`. Multiply consecutive link factors to chain an index. | Each link must be a compatible sequential comparison. Overlapping YoY indices cannot be chained as monthly links. |
| N05 | Deflation and price-volume splits | Divide a nominal value by a compatible deflator expressed as a factor relative to the chosen price base. | Match coverage, reference prices and timing. Mark approximations such as a proxy basket. |
| N06 | Currency conversion and valuation effects | Apply an approved conversion or revaluation rule using dated exposures and rates. | A monthly turnover and a closing balance can require different exchange rates. A translation into one currency alone does not remove valuation effects. |
| N07 | Contributions to aggregate growth | For an exhaustive additive partition use `100 × (part[t] − part[b]) / whole[b]` in percentage points. | Contributions add to total growth subject to a disclosed residual. Weighted and chain-linked indices require their own attribution formula. |
| N08 | Changes in a share or weighted mean | Show numerator, denominator, within-group movements, composition effects and any remaining interaction. | Name the decomposition and the treatment of entrants, exits and missing groups. |
| N09 | Cross-sectional comparisons | Rank, percentile, difference from a peer median and range | Freeze the peer universe, reference date, direction, tie policy, exclusions and minimum cohort size. |
| N10 | Historical context | Distance from a trailing median, unusual change, streak length, range or historical percentile | Use an appropriate transformed series. A zero dispersion, structural break or short sample can make the score undefined. |
| N11 | Calendar-normalised intensity | Divide an eligible flow by observed active days or exposure hours. | Identify the applicable calendar and closures. This is a separate calculation from X-13 adjustment. |
| N12 | Real-time comparisons | Revision from an earlier release, surprise relative to a frozen expectation, forecast error | Bind both information sets and their availability. Use the same target definition and sign convention. |
| N13 | Seasonal decomposition and adjusted growth | Select a reviewed adjusted level, then compute a named change on that series. | Keep model diagnostics, component roles and revision history. Sections 6–8 specify the contract. |
| N14 | Co-movement and lag profiles | Pearson, rank correlation, stability by window and a declared lag convention | Return a relationship with its evidence and limitations. Sections 9–10 cover selection. |

**4.2.1** Distinguish a seasonally adjusted level, a flow expressed at an annual rate, an annualised percent change, growth over twelve months and growth of one calendar year against another. For example, a monthly flow of 100 expressed at an annual rate by a factor of 12 is 1,200 in annual-rate units. It provides no information about the actual sum of the next twelve months.

**4.2.2** Keep imputation, reconstruction, benchmarking, model estimation and causal analysis separately named. A missing published value can be replaced only in a new series whose estimate, rule, permitted use and uncertainty remain visible. A normal growth or aggregation function should never silently start such a procedure.

### 4.3 Named compositions with a single obvious call

| Code | Shortcut | Expansion | Invalid shortcut it prevents |
|---|---|---|---|
| K01 | Quarterly turnover growth | Convert cumulative data to eligible quarterly flows if needed, build the two complete quarters, then take their relative change. | Average three monthly growth rates. |
| K02 | Quarterly share | Aggregate compatible numerator and denominator separately, then divide. | Give a small month the same weight as a large month without saying so. |
| K03 | Adjusted month-on-month growth | Choose a reviewed adjusted level over its full history, select neighbouring months from the **same run**, then divide. | Mix last month's old adjusted value with this month's new estimate. |
| K04 | Rolling twelve-month growth | Sum two corresponding twelve-month flows and compare the totals. | Sum monthly percentages or compare two differently covered windows. |
| K05 | Annual growth of a cumulative series | Compare like year-end totals, or like elapsed windows for a current partial year. | Add monthly year-to-date observations. |
| K06 | Arrears share movement | Divide overdue balances by the corresponding total at each close and subtract shares in percentage points. | Divide changes in balances and label that ratio a change in share. |

A shortcut is a named recipe. Its explanation must reveal the expanded steps. Where an equivalent direct method exists, test the equivalence on eligible inputs before using it as an optimisation.

## 5. How periods compose

### 5.1 Know what the date represents

A date can describe the economic observation, the date printed on the return, the release time or the time when the local system obtained the data. A monthly balance reported on the first of the next month may represent the previous close. A provider can also publish genuine first-day observations. Map the former with an explicit domain rule and preserve both dates. Keep a true first-day stock on its own axis.

**5.1.1** Represent a point by its economic instant, a flow by its inclusive or half-open interval with a declared convention, a cumulative amount by both boundaries and the reset cycle, and an index by its target and reference windows. Use an internal canonical convention and translate at the boundary. All interval examples here use inclusive dates.

**5.1.2** Split matching into time and population. A period sum needs disjoint time coverage and the same measured population. A regional sum needs disjoint geographical members and matching time coverage. A national total appearing beside regions is a comparator, never an additional region. Counts of active borrowers and unique counterparties require a union or a separately reported total when memberships overlap.

**5.1.3** Resolve common calendars once. A monthly year-earlier comparison maps February to February even when month lengths differ. Daily 29 February, week 53, shifted working days, business closes and non-January fiscal starts need explicit maps or an unavailable comparison. The existing regular conversion covers calendar months, quarters and years. A future fiscal profile must be selected deliberately.

### 5.2 Two legitimate routes from cumulative amounts

Let `C(t)` be the amount since a verified reset. For a target interval from `a` to `b` within that cycle, its amount is `C(b) − C(a−1)`. At the reset boundary the previous cumulative amount in the **new** cycle is defined as zero. A missing first observation later in the year does not establish a zero.

| Code | Published cumulative revenue in billions of rubles | Effective period amount | Reason |
|---|---:|---:|---|
| Y01 | December 2025, 37,283.772 | Requires November to isolate December | The close is the annual cumulative amount. |
| Y02 | January 2026, 2,364.337 | 2,364.337 | The annual reset makes January self-contained. |
| Y03 | February 2026, 4,769.616 | 2,405.279 | February minus January |
| Y04 | March 2026, 8,314.983 | 3,545.367 | March minus February |
| Y05 | June 2026, 18,641.867 | Q2 equals 10,326.884 | June minus March |
| Y06 | September 2026, 29,665.290 | Q3 equals 11,023.423 | September minus June |

The displayed figures are rounded after calculation. The fixed workbook's 27 quarterly entries for this measure matched the quarter-ending **cumulative** values. Its September entry of 29,665.290 and a Q3 amount of 11,023.423 answer different questions. Frequency alone cannot identify the basis.

**5.2.1** There is an important asymmetry. Suppose June is 90, July 115, August missing and September 180. The quarter is 90 by compatible endpoints. July is 25. August and September cannot be separately inferred. A full route through three monthly flows fails while the direct quarterly calculation can succeed. Preserve the proof “two of two cumulative endpoints” alongside “monthly split unavailable”. Never fill the two months to make both routes executable.

**5.2.2** A negative difference of cumulative amounts can reflect a refund, cancellation, correction or methodology change. Allow a signed amount where the domain permits it. Otherwise retain the evidence for review. Avoid clipping to zero. A revised March may change both March and April flows while leaving the first half unchanged. Select a coherent edition before differencing and identify any mixed-vintage exception.

### 5.3 A complete quarter, an incomplete one and a stock

For the seven banking series in section 14 the experiment compared four monthly flows by summation and three balances by closing value against the corresponding workbook entries. All **189 quarterly comparisons** and **42 annual comparisons** agreed at integer million-ruble resolution. The periods were Q1 2020 through Q3 2026 and 2020 through 2025. These comparisons test consistency across products derived from related inputs. They provide no independent certification of the original reports.

| Code | Economic request | Eligible inputs | Result in millions of rubles |
|---|---|---|---:|
| T01 | Business issuance in Q3 | 8,139,930 + 7,183,059 + 7,663,124 | 22,986,113 |
| T02 | Business debt at Q3 close | September close alone | 91,110,656 |
| T03 | Business debt movement in October | 92,279,481 − 91,110,656 | 1,168,825 |
| T04 | Business issuance in October | The October flow alone | 7,975,516 |
| T05 | Q4 issuance through October | A requested one-month partial interval | 7,975,516 |
| T06 | Complete Q4 issuance | November and December absent from the sample | Unavailable |

A difference between T03 and T04 does not isolate repayments. A proper bridge must account for the opening balance, originations, repayments, transfers, write-offs, revaluations, reclassifications and other adjustments as defined for the data [E02]. Show “unexplained by available components” if the bridge is incomplete.

### 5.4 Shares, rates and contributions

**5.4.1** Ruble issuance in Q3 was 21,456,149 million. Dividing by 22,986,113 gives **93.34396%**. The arithmetic mean of the three monthly shares was **93.33955%**. The difference happens to be small here. With two months of 1/2 and 9/90, the mean is 30%, while the share of the combined amount is 10/92, or 10.87%. They represent an equally weighted typical month and the share of total turnover respectively.

**5.4.2** Overdue business debt as a share of all business debt moved from 3,318,779 / 91,110,656 to 3,333,905 / 92,279,481. The share fell from 3.64258% to 3.61283%, a movement of **−0.02975 percentage points**, about **−2.97 basis points** or **−0.817% relative**. The overdue balance itself rose. A good card can explain all three facts by showing both denominators.

**5.4.3** A policy rate of 10% for ten days and 13% for twenty days has a 30-day time-weighted average of 12% given complete daily applicability. A lending rate for new business is usually a separate weighted question involving eligible issuance volumes. Apply a domain rule for the relevant exposure. A closing rate, arithmetic mean of reported rates and time-weighted rate can all be valid named products.

**5.4.4** In October the change of 312,392 million in total issuance decomposed into +395,446 in ruble lending, −83,055 in other currencies and precious metals, and +1 in the residual. Using the September total gives +5.16038, −1.08383 and +0.000013 percentage points of total growth. This accounting statement explains how the numbers add up. It supplies no causal explanation.

Across the 82 months, total minus the two reported currency components was nonzero 17 times. The maximum absolute discrepancy was one million. Retain the published total, components and residual. If three independently rounded figures each have a half-unit bound, the arithmetic discrepancy can reach 1.5 units before rounding to the reporting grid. Use that bound only where the source precision and rounding convention justify it. Otherwise mark the discrepancy unresolved.

### 5.5 Computation order and precision

1. **Resolve the economic coordinates.** Normalise physical units and scales with reversible evidence, then identify the eligible period and population.
2. **Carry exact arithmetic as far as the inputs allow.** Use integer native units or explicit decimal precision for money, counts and ratios. Record the rounding mode and quantisation stage. Treat an exported workbook as a potentially rounded input.
3. **Convert at the statistical boundary.** A statistical engine can require floating point. Record scaling, precision, output dates and comparison tolerance. A model estimate with many decimals is still an estimate.
4. **Reconcile before display.** Compute residuals and enforce defined tolerances at calculation precision. Round for the consumer once. A warning about displayed totals can be useful when printed components differ.
5. **Keep the route visible.** Summation commutes with compatible additive partitions. Division, log transformation, model fitting, seasonal adjustment and population changes can break that equivalence.

## 6. Seasonal adjustment as a statistical decision

### 6.1 What exactly should be estimated?

Offer “Seasonally adjust” as an accessible operation. Resolve it to a reviewed profile with an explicit output. X-13ARIMA-SEATS supports regression with ARIMA errors, calendar and intervention treatment, X-11 filtering and SEATS model-based decomposition [E04–E06]. A profile must name which effects are to be removed and what remains in the output.

| Code | Product | Economic meaning | Appropriate use |
|---|---|---|---|
| J01 | Original observed series | Reported amount on its original basis | Audit, direct publication and comparison with published numbers |
| J02 | Calendar-adjusted series | Selected working-day, holiday and related effects removed according to the profile | Compare varying calendar exposure while retaining ordinary seasonal patterns. |
| J03 | Seasonally adjusted series | Seasonal component removed under a stated calendar policy | Assess short-term movement. Explicitly label whether calendar effects were removed too. |
| J04 | Trend-cycle estimate | Smoothed underlying movement estimated by a specified procedure | Explore broad direction, with endpoint revision warnings. |
| J05 | Irregular component, seasonal factors, regressors and intervention effects | Method-dependent explanatory components | Inspect model behaviour and reconstruction. |
| J06 | Model extension | Forecasts or backcasts used internally by the filter | Support estimation. Exclude from observed history and user forecast rounds. |
| J07 | Publisher-adjusted series | A distinct published measure with its own methodology and vintage | Use where available and applicable. Compare local estimates on aligned definitions. |

A default request for “adjusted growth” should first resolve J03 or J07, then run the ordinary calendar comparison on two values from that same result. Preserve the unadjusted comparison beside it. A seasonal factor, adjusted level and trend estimate require distinct labels.

### 6.2 Decide whether to attempt a fit

| Code | Check | Proposed default for the first supported profiles |
|---|---|---|
| G01 | Frequency and coverage | Regular monthly or quarterly observations, unique ascending dates and an explicit grid. Decline annual, irregular, daily and weekly inputs under these profiles. |
| G02 | Economic basis | Convert cumulative flows to valid period flows before fitting. Treat outstanding levels, rates, bounded shares and indices as distinct families. Decline an already adjusted series unless the request is a documented comparison. |
| G03 | Missing values | Default to reporting gaps. An explicitly modelled missing-value policy must preserve the missing mask and separate estimates. Never compress the dates. |
| G04 | Length | Under three full years, decline this route. From three to under seven years, use a short-history review path. Seven or more years allow ordinary review. The effective span after breaks also matters [E07]. |
| G05 | Seasonal evidence | Examine a seasonal plot, seasonal lags and spectra, moving seasonality and known mechanisms. Record an inconclusive or negligible pattern as a legitimate outcome. |
| G06 | Scale | Compare additive and multiplicative assumptions against the economic process and empirical variability. Log transformation requires strictly positive values. Keep a separately reviewed additive profile for valid signed data. |
| G07 | Discontinuities | Check definition changes, coverage changes, abrupt policy shifts, outliers, temporary changes and level shifts. A statistical intervention cannot establish economic continuity across different definitions. |
| G08 | Target use | Distinguish retrospective examination, concurrent monitoring, publication and historically available estimates. Identify which vintages and review evidence are required. |

The length bands implement a conservative product proposal informed by the ESS guidance [E07]. Individual specifications can still fail with longer histories. The 82-month example has fewer than seven years. The 27-quarter example does too.

### 6.3 Choose the calendar before explaining the movement

A loan origination flow can depend on the number and arrangement of days when lending is possible. A balance can depend on which day the reporting period closes. Month length, leap years, weekday composition, local holidays, transferred working weekends, extended closures and reporting conventions can all matter. The effect can differ by channel, geography and period. A generic trading-day regressor is a useful diagnostic comparison.

**6.3.1** Use a dated, attributable calendar capable of distinguishing an ordinary weekday, an exceptional closure, a transferred working day and an unknown day. Store the applicable geography, coverage, revision and historical availability. Produce explicit regressors at the measurement frequency. Cover the full estimation and extension spans, including required future values or documented scenarios. Count a holiday once.

**6.3.2** Choose regressors suited to flows or stocks. Candidate flow regressors include working-day exposure relative to the usual month and changes in weekday composition. Candidate stock regressors describe the reporting day, month end and settlement pattern. Test for linear dependence among weekday counts, length-of-month effects and holiday variables. Centre effects under a documented long-run convention so that seasonal means and calendar deviations remain interpretable.

**6.3.3** Compare a baseline, a generic calendar and a locally justified calendar using the same information set. Inspect coefficients, sign, stability, residual spectra, changes in the endpoint and out-of-sample behaviour. Establishing an economically meaningful calendar correction requires more than the disappearance of a peak. The synthetic control in section 7 isolates one such mechanism. No jurisdiction-specific production calendar was validated in that experiment.

### 6.4 Choose a decomposition and an aggregation order

| Code | Approach | Strength | Required challenge |
|---|---|---|---|
| J11 | X-11 within X-13 | Moving-average decomposition with accessible component tables and diagnostics | Sensitivity to endpoint extensions, extreme observations, filter selection and evolving seasonality |
| J12 | SEATS within X-13 | Signal extraction linked to the fitted ARIMA model | Model adequacy, admissible decomposition, actual model used, component stability and extension length |
| J13 | Direct adjustment of the total | Targets the headline itself | The total may diverge from separately adjusted components. |
| J14 | Indirect adjustment | Preserves a specified aggregation identity when the components and weights are coherent | Weak component fits can contaminate the total. Preserve any uncovered portion and changing weights. |
| J15 | Adjustment at monthly frequency followed by quarterly aggregation | Keeps a common monthly account for a quarterly product | The result may differ from a quarterly fit and should be identified separately. |
| J16 | Independent quarterly adjustment | Directly targets quarterly behaviour | Fewer observations and a separate adjustment history. |

Official statistical guidance treats the ordering of adjustment and aggregation as a methodological decision [E07, E08]. For a share, adjusting the numerator and denominator independently then dividing can differ from directly adjusting the share. For a monetary aggregate, adjusting each currency component may be unstable when one component changes sharply. Choose according to the intended identity, diagnostics and economic interpretation. Preserve the difference as evidence.

**6.4.1** Start by implementing comparable X-11 and SEATS research profiles. Use X-11 as a transparent initial reference for eligible monthly flows, then challenge it with SEATS and alternative calendar treatments. A reviewed domain profile chooses the publication route in advance. Switching method whenever the last number looks inconvenient destroys comparability.

## 7. What X-13 returned

### 7.1 Controlled lending experiment

The fixed country series F comprises 82 positive monthly amounts, January 2020 through October 2026, in millions of rubles. The starting specification uses logs, a fixed monthly airline model `(0 1 1)(0 1 1)`, re-estimated coefficients, a requested twelve-month extension and default treatment apart from the settings in section 14. The baseline contains no fitted trading-day regressors and no automatic intervention search. The X-11 path is multiplicative. The alternative uses SEATS. These deliberately simple controls have no approval for lending analysis.

| Code | Run | October adjusted or original level, million rubles | September to October | Interpretation |
|---|---|---:|---:|---|
| X01 | Original | 7,975,516 | +4.077% | Directly calculated from the two flows |
| X02 | X-11 baseline | 6,597,617 | −6.679% | Trading-day peak in model residuals |
| X03 | SEATS baseline | 6,888,318 | −3.176% | Trading-day peaks also flagged for the adjusted and irregular series |
| X04 | X-11 with automatic outlier search | 7,098,356 | −0.196% | Search identified a March 2022 level shift. Its economic interpretation needs review. |
| X05 | SEATS with automatic outlier search | 6,925,837 | −3.056% | Same request for intervention search, different decomposition |
| X06 | X-11 with generic trading days | 6,884,583 | −5.155% | Sensitivity to a generic weekday specification |
| X07 | SEATS with generic trading days | 7,073,544 | −2.874% | No local holiday or working-weekend calendar supplied |
| X08 | X-11 with both options | 6,962,465 | −4.007% | Trading-day flags remained in the adjusted and irregular series. |
| X09 | SEATS with both options | 7,046,191 | −2.971% | A further sensitivity case |

Across these eight adjusted examples the last growth estimate varied by roughly **6.48 percentage points**. Averaging the estimates would blur choices about calendar and shock treatment. Treat agreement about the sign as an observation about this set of runs. A near-zero result, local calendar uncertainty and a short history make a strong conclusion about magnitude premature.

### 7.2 Diagnostics and engine comparisons

The two baseline fits reported convergence. The X-11 run returned `f3.m07 = 0.371` and `f3.q = 0.60`. The adjusted-series QS statistic and reported probability were 0.04302 and 0.97872 under X-11, 0.16382 and 0.92136 under SEATS. The original-series values were 80.37663 and a probability printed as 0.00000. A high reported probability in a residual seasonal test does not rule out calendar effects. The separate spectral flags identified them. Store the reported precision and the test identity.

The engine extended the SEATS forecast horizon from the requested 12 to 36. Both baseline runs reported that the squared-residual autocorrelation function was unavailable with less than ten years of residuals. Record the actual horizon and unavailable checks. Do not equate an omitted diagnostic with a passed test. X-11 summary statistics and SEATS decomposition diagnostics require method-specific interpretation.

Build 62 with text reports and build 61 with HTML reports produced the same parsed 82 adjusted values for F for each of the two baseline specifications. The maximum absolute difference in each comparison was zero at the saved numerical precision. This is a narrow compatibility check. Changes documented for build 62 include specific corrections [E09]. Check the executable, output dialect, diagnostics and the applicable cases before claiming equivalence in another environment.

### 7.3 Two forms of non-additivity

| Code | Comparison | Direct result | Alternative result | What changes |
|---|---|---:|---:|---|
| X10 | October X-11 total versus adjusted currency components summed | 6,597,617 | 6,607,046 | Direct growth was −6.679%, component-based growth −7.227%. |
| X11 | October SEATS total versus adjusted currency components summed | 6,888,318 | 6,925,582 | Direct growth was −3.176%, component-based growth −3.073%. |
| X12 | Q3 X-11 quarterly fit versus sum of monthly adjusted flows, both ending September 2026 | 21,433,619 | 21,311,852 | Same observed endpoint, different frequency of estimation |
| X13 | Q3 sum of monthly X-11 estimates using September versus October information | 21,311,852 | 21,255,145 | Same target quarter, one more observation available to the filter |

Amounts are in millions of rubles. X10 and X11 use `F` versus `R + X`. Across the 82 months the median absolute gap `100 × abs(direct / indirect − 1)` was 0.670% for X-11 and 0.535% for SEATS. The maxima were 5.853% and 3.013%. The unadjusted total differed from the components by at most one unit. That source discrepancy is preserved. It cannot plausibly explain the scale of the adjusted gaps on its own. The X-11 run for the foreign-currency and precious-metal component returned `f3.q = 1.66`, an additional reason to inspect the indirect route.

For X12, the quarterly model used the 27 complete raw quarter sums, period four, the same ARIMA orders and a four-quarter extension. Using the full October monthly run for this comparison would mix the aggregation effect with a later endpoint. X13 isolates that second effect.

### 7.4 How much can the endpoint move?

Run the same specification on prefixes of length 60 through 82. For each initial endpoint `t` through observation 81, compare its first adjusted level and growth with estimates of **the same month** after additional observations. Both operands of every growth rate come from the same fit. Each of the 22 shorter fits per method converged. For each method 21 of the 22 shorter runs emitted at least one warning.

| Code | Method and additional observations | Pairs | Median absolute level revision | Median absolute growth revision, pp | Largest absolute growth revision, pp | Sign reversals |
|---|---|---:|---:|---:|---:|---:|
| V11 | X-11, one month | 22 | 0.811% | 0.097 | 2.563 | 0 |
| V12 | X-11, three months | 20 | 1.023% | 0.294 | 3.225 | 1 |
| V13 | X-11, six months | 17 | 1.337% | 1.219 | 3.574 | 2 |
| V14 | X-11, twelve months | 11 | 1.444% | 1.545 | 4.981 | 1 |
| V15 | SEATS, one month | 22 | 0.643% | 0.215 | 1.385 | 0 |
| V16 | SEATS, three months | 20 | 0.846% | 0.448 | 3.334 | 0 |
| V17 | SEATS, six months | 17 | 0.471% | 0.531 | 4.085 | 0 |
| V18 | SEATS, twelve months | 11 | 1.004% | 1.139 | 3.552 | 1 |

Under X-11, July 2025 initially had **+0.316%** monthly growth, **−0.512%** after three further observations and **−0.903%** after six. The mix of periods differs by horizon. These rows cannot establish a typical trajectory or a winning decomposition.

An alternative comparison of each of the 22 first estimates to the single October 2026 fit gives median absolute revisions of 1.041 pp for X-11 and 0.911 pp for SEATS. The maxima were 5.926 pp for May 2025 and 3.178 pp for March 2025 respectively. No growth sign reversed in that particular comparison. A final-snapshot comparison alone would have missed intermediate sign reversals.

These are **pseudo-real-time endpoints**. Raw data came from one fixed extract. Re-estimation and future observations changed the estimates. Historical release delays, actual statistical revisions and historical calendar knowledge were not reconstructed. A genuine historical evaluation needs archived inputs available at each decision date.

### 7.5 A calendar effect with known ground truth

A separate 180-month synthetic flow includes a smooth trend, random variation, deterministic annual and semiannual cycles and a known calendar-like exposure. The target retains the trend and random variation. Exposure is artificial and is deliberately independent of any actual national calendar. The experiment asks whether an omitted variable can survive seasonal treatment even when a seasonal test looks reassuring.

| Code | X-11 fit on the same simulated values | Mean absolute percentage error against the known target | Final 12 months | Correlation of relative error with exposure | Adjusted QS probability |
|---|---|---:|---:|---:|---:|
| Z01 | Without exposure | 4.555% | 5.922% | 0.876 | 1.00000 |
| Z02 | Exposure included as a user trading-day regressor | 0.597% | 0.742% | 0.149 | 1.00000 |

The fitted log coefficient was approximately 0.04392 against the generating value 0.045. The X-11 summary Q moved from 1.20 to 0.51. This controlled case illustrates how two equal QS probabilities can accompany materially different adjusted series. It gives no estimate of the benefit of a particular real calendar. The exposure and full-sample centring are known by design here.

### 7.6 Three small failures that determine the provider design

| Code | Perturbation | Observed behaviour of the text executable | Required response |
|---|---|---|---|
| Z03 | Keep only the first 24 months | Process status 0, explicit error about three complete years, no D11 | Reject before fitting where possible. Inspect diagnostic errors even after a zero exit status. |
| Z04 | Replace the last value by zero under log and multiplicative treatment | Process status 0, explicit zero or negative value error, no D11 | Decline the profile. A separate additive choice requires justification. |
| Z05 | Omit observation 51, March 2024, from the dense input list and keep the original start | Process status 0, 81 adjusted observations, apparent last growth −5.836% | Refuse the compressed axis. October 2026 has been relabelled September and every later value after the gap has shifted. |

Z05 is especially important. Even a perfectly parsed output can describe the wrong calendar. Validate monthly positions against the original dates **before** serialising the numeric vector. Comparing only the lengths of the submitted and returned arrays misses this failure.

## 8. How to run X-13 through Strategy Box

### 8.1 Provider and acceptance responsibilities

**8.1.1 Resolve.** A method binding selects a named, reviewed specification template and a compatible executable. Capture the executable build and identity, report format, adapter, environment class, options, effective calendar and numerical policy. Capture the actual estimation sample independently of the visible request. Keep the executable an optional capability. The rest of the catalogue must work without it.

**8.1.2 Prepare.** Verify unit, measurement basis, ordering, exact date grid, values, missing policy and admissible transformation. Build the specification from typed options and approved regressor roles. Avoid arbitrary executable paths, shell fragments or raw specification directives in shared definitions. Separate untrusted display labels from file names and commands. Limit span, data size, elapsed time, memory, parallelism and the number of alternative fits.

**8.1.3 Execute.** Use a fresh private working directory per fit and a fixed argument list. Support cancellation, timeouts and cleanup. Make output ownership unambiguous. Do not let a previous successful D11 satisfy a later failed run. Parallel work can share a resolved immutable calendar, never a mutable engine directory.

**8.1.4 Parse.** Verify process completion, explicit engine errors, warnings, estimated model and the required output tables. Read actual dates and finite values and check their exact correspondence with the requested historical span. Identify extra model extensions separately. For the controlled profiles the primary tables are D11 for X-11 and S11 for SEATS. The corresponding 10, 12 and 13 tables carry supporting decomposition information [E06]. Check the meaning, scaling and preadjustment effects specified by the actual run before reconstructing components.

**8.1.5 Assess.** A typed provider result should carry an independently interpretable diagnostic record. An acceptance policy derives required checks from the record. The current successful adjustment contract requires complete assessments. Route a candidate awaiting review into a separate diagnostic or research result. Never mark it complete simply to transport its arrays through the accepted port.

### 8.2 A review record a statistician can challenge

| Code | Evidence to retain | Possible action |
|---|---|---|
| D01 | Observed input identities, native labels, sample span, cadence and missing mask | Stop on a gap, overlap, duplicate or unreviewed definition break. |
| D02 | Requested and effective transforms, ARIMA orders, coefficient estimates, interventions, outlier search, calendar effects and estimation warnings | Review implausible effects, unstable specification or a difference from the approved model. |
| D03 | Convergence, residual autocorrelation including lag choice and degrees of freedom, exceptional residuals and available distribution checks | Record an unavailable check explicitly. Review a fit with material unexplained dependence. |
| D04 | Seasonal and trading-day diagnostics on original, residual, adjusted and irregular series where available | Inspect conflicting diagnostics, especially when adjusted seasonality appears weak but calendar evidence remains. |
| D05 | X-11 filter and M/Q statistics or SEATS model and decomposition evidence | Apply method-specific rules. Identify approximation, substitution or inability to decompose. |
| D06 | Revisions at fixed horizons, changes in sign and ranking, rolling fits and sliding spans where supported | Quantify sensitivity at the horizon relevant to the user. Revisit treatment and headline permissions. |
| D07 | Direct and indirect reconciliation, monthly-to-quarterly consistency and any imposed annual constraint | Distinguish an independently fitted measure from a constrained or benchmarked publication. |
| D08 | Actual returned dates, component roles, missing outputs, actual forecast and backcast lengths, precision and retained diagnostics | Reject mismatched or stale results. |
| D09 | Reviewer, purpose, decision, review date, constraints and next trigger | Preserve the decision with the exact result. A new execution can require a new decision. |

For every test retain its name, target series, statistic, reference distribution when relevant, probability or criterion, precision, availability and decision. A failed eligibility check, engine failure, inconclusive seasonality, residual concern and stable reviewed estimate require different user messages. No single threshold on Q, QS, correlation or history length establishes publication fitness across all domains.

### 8.3 Revision policy and supported environments

| Code | Policy | Useful property | Cost |
|---|---|---|---|
| RP1 | Fixed specification, re-estimated parameters as data arrive | Isolates routine data and endpoint updates | A regime shift can invalidate the specification. |
| RP2 | Re-identify the model and interventions at every release | Adapts quickly | Additional model-selection revisions and unstable explanations |
| RP3 | Periodic specification review plus triggered review, concurrent estimates between reviews | Predictable explanations with a route for exceptional events | Requires a review schedule and documented triggers. |
| RP4 | Use projected factors for an agreed interval | Stable short-term publication procedure | Requires separate factor validity dates, re-estimation rules and retrospective reconciliation. |

Start with RP3 for reviewed products and RP1 as the reproducible reference. Trigger review on a material definition or calendar change, new persistent residual evidence, large revisions against product tolerance, a structural shock or loss of provider equivalence. A source change can affect a long stretch of a fitted series. Refit the affected estimation span and compare resulting points before limiting downstream invalidation.

**8.3.1** In Colab or Jupyter, a normal function should report whether the approved engine is available and which profile it can run. Permit a locally available executable or an explicitly configured provider under the same evidence contract. A desktop application can schedule the same request outside its interaction thread. A prepared result may be read wherever its provenance, scope and permissions match.

**8.3.2** With no eligible provider, return an availability reason, preserve access to ordinary calculations and offer a compatible retained estimate if one exists. A substitute smoother or a different method needs a different name. The model must work without bundling an executable into the statistical package or transferring user data to an external service.

**8.3.3** The local trials used isolated Linux executables. They verify the experimental fits and controls. They do not establish deployment behaviour on Windows, managed notebook hosts or offline installations. Those require environment-specific smoke tests and matching outputs on a frozen sample.

## 9. What a related indicator means

### 9.1 Start with the analyst's intention

Hovering over a cell can mean “What exactly is this?”, “Is this exceptional?”, “What explains the change?” or “Where should I look next?”. A ranked list of correlations answers only part of the last question. The fastest useful answer can often be supplied by a few deterministic calculations and a knowledge of the subject.

| Code | Relationship | Example for business lending | Basis for showing it |
|---|---|---|---|
| L01 | Identity or equivalent representation | The same amount in millions and billions | A verified unit transformation. Collapse duplicates. |
| L02 | Composition | Rubles versus other currencies and precious metals | A declared decomposition with coverage and residual |
| L03 | Definition or formula dependency | Overdue debt divided by total debt | The approved operand roles of a derived indicator |
| L04 | Economic counterpart | New lending, balances, repayments and valuation changes | A documented economic relationship. Mark any unavailable counterpart. |
| L05 | Comparable series | Household issuance, another region or a national reference | Comparable definition, time basis and stated differences in population |
| L06 | Shared source, methodology or release | Related indicators released together | A navigation aid with an explicit reason. It establishes no statistical dependence. |
| L07 | Empirical association | Monthly changes in two distinct lending flows | Transformation, window, overlap, lag, uncertainty and stability evidence |
| L08 | Possible lead or lag | A pattern strongest two periods earlier in one series | A declared lag search and validation on later observations. Economic timing and availability must both be shown. |
| L09 | Predictive contribution | A model improves on a specified baseline at a given horizon | Separate forecasting evidence using only information then available |
| L10 | Personal context | A comparison the user pinned in a previous analysis | A private preference within the current permissions. Keep it separate from general evidence. |

**9.1.1** Represent L01–L06 as typed, directional relationships with validity intervals, coordinate constraints, provenance, coverage and scope. Inverse navigation can be useful. For example, from a component show the total to which it belongs. A definition may have changed halfway through the observed history. Apply the relationship only to the compatible segment.

**9.1.2** Represent L07–L09 as calculated results. They have two resolved series, two transformations, a calendar, an estimation and validation window, a search family, method, diagnostics, information cutoff and expiry. A refresh produces new evidence. It leaves the old result reproducible.

**9.1.3** For each candidate, ask what the user gains from seeing it. A ruble component can account for more than 100% of the net increase because the other component declined. That is a stronger first clue for the October example than any correlation. A candidate still deserves to be shown as a component when it is ineligible as an independent association.

### 9.2 Generate a small and defensible candidate set

1. **Apply scope first.** Resolve the active selection, visible permissions, user purpose, geography, cutoff, frequency and minimum evidence. An inaccessible series must leave no trace in names, totals, rankings or counts.
2. **Add known relationships.** Start with definitions, side-by-side peers and the most informative decomposition. Include an explanatory sentence for every type.
3. **Reduce mechanical duplicates.** Traverse shared operands, unit aliases, identical series, totals containing the candidate, subgroups, duplicated publication routes and overlapping numerators or denominators. Label these for navigation. Exclude them from the independent discovery pool or use a specifically justified comparison, such as a subgroup versus the rest.
4. **Select meaningful transformations.** For a strictly positive flow consider comparable period changes, seasonally adjusted growth and matched YoY changes. For a rate use point changes. For an index use the correct base. Raw levels can be useful in a dedicated view. They are a poor universal discovery default.
5. **Compare only compatible support.** Align on economic dates at a valid common frequency. Preserve holes and report the common span and used pairs. A quarterly value copied into three monthly rows creates artificial observations. Align to quarters or use a separate mixed-frequency method.
6. **Evaluate and challenge.** Perform the tests in section 10, including later windows and any multiplicity adjustment. Retain the frozen candidate universe and failures as internal evidence subject to access rights.
7. **Choose a diverse answer.** Prefer one useful structural explanation, one credible peer and at most one empirical finding in the smallest preview. Remove near-duplicates across source families. Allow an empty empirical slot.

### 9.3 Ranking without false precision

Use successive decisions. First exclude unavailable or unqualified candidates. Next classify them by use. Within a class, prefer evidence that is current, covers the requested interval, survives stability checks and adds information beyond what is already visible. For equally qualified empirical peers, a transparent initial order is the smaller absolute correlation across discovery and validation windows with a common sign, then coverage, then stable identifier. Rank negative and positive associations on equal terms and display the sign.

Using a validation window for ranking makes it part of the selection process. Reserve a further untouched period for auditing the deployed rule or simulate the complete ranking and evaluate it prospectively. Pinning a favourite changes navigation only. Avoid a single score mixing popularity, author judgement, mathematical identities and statistical strength.

### 9.4 Other useful reference analytics

| Code | Quick question | Cheap, explainable response | Guard |
|---|---|---|---|
| H01 | Is the change unusual? | Its percentile among comparable past changes and the last larger change | Window, season, regime and minimum sample |
| H02 | Where did growth come from? | Top positive and negative additive contributions and residual | Coverage, common denominator and additivity |
| H03 | Has the direction changed? | Consecutive increases or decreases and the last turning observation | Missing periods break the streak. A filter endpoint can revise. |
| H04 | Is the figure fresh? | Economic period, observed release, revision since the last comparable extract | Unknown release time stays unknown. |
| H05 | How does the region compare? | National reference, median peer, rank and group size | Eligible peers at the same cutoff, appropriate weighting and geographical membership |
| H06 | How much of the total is covered? | Known components, unexplained remainder, source precision | Avoid treating absent members as zeros. |
| H07 | Is there a related benchmark? | A comparable rate, historical norm or approved target | Label the type and ownership. A forecast needs its own permissions and vintage. |

For a first release, H02, H04 and H06 are particularly valuable. They reuse calculation evidence and can be tested without building any large statistical discovery service.

## 10. How to test a relationship

### 10.1 What changes when the question changes?

Use the country panel in section 14. Let F and H be business and household issuance, R the ruble component of F, B and P the corresponding business and household balances, and D the overdue portion of B. The table shows Pearson correlations of levels, one-month changes in natural logs and twelve-month relative changes. The rank statistic is Spearman correlation on the one-month log changes.

| Code | Pair | Levels, 82 | Log changes, 81 | Rank, 81 | YoY changes, 70 | Main interpretation |
|---|---|---:|---:|---:|---:|---|
| E11a | B and P | 0.969 | 0.442 | 0.469 | 0.574 | Shared long movement makes the level association look much stronger. |
| E11b | F and H | 0.626 | 0.747 | 0.652 | 0.696 | Common within-year patterns may matter. |
| E11c | F and R | 0.962 | 0.984 | 0.971 | 0.925 | R is a component. Show the identity first. |
| E11d | B and D | 0.657 | 0.031 | −0.048 | −0.312 | The overdue balance is included in the total. The sign depends on the question. |
| E11e | F and B | 0.342 | 0.287 | 0.166 | 0.335 | A stock and a flow have an economic connection even with modest contemporaneous correlation. |
| E11f | P and H | 0.699 | 0.320 | 0.238 | 0.397 | A household flow and balance share a topic and have different dynamics. |

In B versus P, the first 35 and last 35 YoY observations gave 0.258 and 0.898. A single full-sample value masks that instability. For B versus D, the 36-observation rolling correlations of log changes ranged from −0.324 to +0.155. A criterion based only on the latest coefficient could reverse the description frequently.

Correlations of overlapping annual changes also reuse much of the same underlying monthly history. Seventy observations in the last column do not provide seventy independent replications. Differences and log changes reduce some trend effects. Neither guarantees independence or a stable relationship [E10, E11].

### 10.2 Does the apparent peer survive seasonal adjustment?

For F and H, fit each independently with the same baseline procedure and compare one-month log changes. The first subsample contains 40 changes and the second 41. The rolling range covers all consecutive 36-change windows.

| Code | Treatment of levels before taking log changes | Pearson | Spearman | First part | Second part | Rolling minimum to maximum |
|---|---|---:|---:|---:|---:|---|
| W01 | Original | 0.747 | 0.652 | 0.778 | 0.751 | 0.702 to 0.801 |
| W02 | X-11 | 0.384 | 0.342 | 0.446 | 0.213 | 0.075 to 0.472 |
| W03 | SEATS | 0.534 | 0.447 | 0.632 | 0.335 | 0.203 to 0.704 |

The raw relationship looks stable. The adjusted coefficients are lower and less stable, with the size of the change depending on the decomposition. This is a reason to compare the series. It is insufficient evidence to promote a stable independent relationship. The decomposition fits used the entire history. These splits measure retrospective sensitivity. Historical predictability remains untested. A real-time procedure must refit each transform at each permitted origin.

### 10.3 What a large search invents

A controlled search used 500 panels. Each panel contained one target and 80 candidate series of 144 observations after burn-in. The null series were mutually independent stationary AR(1) processes with coefficient 0.8. The search compared seven lags, zero through six. For every candidate and lag the discovery sample used the same 90 target observations. The later sample used a separate 42 target observations. No pairs crossed the split. Serial persistence nevertheless carries over between adjacent blocks.

Define `r(k) = corr(X[t−k], Y[t])`. Positive `k` places candidate X earlier than target Y. Select the greatest absolute correlation among 560 pairs on the first block. Freeze the candidate, lag and sign. Evaluate that choice on the second block. A comparison used independent innovations. A positive control injected a two-period relationship with the first candidate. The threshold 0.50 is a deliberately simple demonstration.

| Code | Generated case | Median selected absolute correlation | 95th percentile | Discovery ≥ 0.50 | Same sign on later block | Both ≥ 0.50 with same sign |
|---|---|---:|---:|---:|---:|---:|
| MC1 | Independent persistent series | 0.564 | 0.675 | 410/500 | 247/500 | 12/500 |
| MC2 | Independent innovations | 0.334 | 0.400 | 0/500 | 249/500 | 0/500 |
| MC3 | Persistent series with a known two-period signal | 0.809 | 0.900 | 499/500 | 495/500 | 477/500 |

In MC3 the search recovered the correct candidate **and** lag in 493 of 500 panels. Of the 477 cases passing both magnitude and sign checks, 476 selected the correct pair. The innovations in MC2 were known from simulation. They are an idealised control. Estimating a whitening filter on real data introduces additional uncertainty.

**A second test accounted for the search itself.** Generate 999 independent persistent null panels under the same known mechanism and save the largest absolute statistic from each full search. For a selected statistic `s` compute `(1 + count(null_max ≥ abs(s))) / 1000`. At a cutoff of 0.05, 18 of 500 MC1 panels and 456 of 500 MC3 panels passed. Adding the later-block same-direction magnitude requirement of at least 0.50 retained **3 of 500 null panels and 438 of 500 signal panels**. The second requirement trades sensitivity for fewer false displays. These are counts of retained panels. All 438 selected the injected pair and lag.

This experiment knows the generating law. A separate calibration with another random seed moved the estimated cutoff from 0.681 to 0.669. The numbers retained after both checks moved to 4 null panels and 443 signal panels, of which 442 recovered the right pair and lag. Even with the mechanism known, finite calibration has consequences near the boundary. Real economic series have different persistence, shared shocks, changing regimes, missing data and cross-sectional dependence. Do not copy the threshold into the application.

### 10.4 A defensible procedure for the product

| Code | Stage | Evidence and failure action |
|---|---|---|
| P01 | Define the family | Freeze the target, candidates, transformations, periods, lags, exclusions and ranking before measuring. Count searches across alternative windows and transformations. Preserve the selection rule. |
| P02 | Align | Keep the exact paired dates, mask, cutoff and longest gap. Require variation, enough observations by method, comparable release status and appropriate measurement bases. |
| P03 | Inspect | Compare plots, seasonal structure, outliers, level shifts, calendar effects, serial dependence and overlapping windows. Flag relationships driven by one unusual episode. |
| P04 | Estimate | Report Pearson for linear movement, rank correlation for monotonic sensitivity and separate estimates by regime. Use an appropriate transformation on each side. Do not switch silently to whichever statistic is larger. |
| P05 | Challenge the lag | Inspect neighbouring lags, prewhitening where justified, known publication schedules and economic plausibility. With a fitted input filter apply the same filter to the response for cross-correlation analysis [E12]. |
| P06 | Quantify uncertainty | For a fixed association, consider dependence-preserving intervals under declared assumptions. For discovery, simulate or resample a justified null and repeat the **whole** selection procedure. If no credible reference distribution exists, keep the result descriptive. |
| P07 | Validate later | Freeze transforms and discovery choices. Refit permitted nuisance parameters using only past information. Use chronological blocks with a gap suited to the dependence, transformations, overlapping target horizon and release delay [E13]. |
| P08 | Detect instability | Test signed effect, minimum meaningful size, sensitivity to a single period, alternative reasonable windows and the latest regime. Downgrade or retire an unstable result. |
| P09 | Publish narrowly | A descriptive association permits “moved together over this interval”. Earlier observation dates alone do not justify “predicts”, “drives” or “causes”. |

**10.4.1** An interval for one prespecified coefficient can use paired blocks that retain the joint dependence when the assumptions are adequate. A null of no association needs a different construction, for example independent simulated target innovations or an appropriate time-shift test under stationarity [E11]. Resampling the observed pairs together preserves their relationship and cannot on its own represent that null. Shuffling individual months destroys serial dependence. For many candidates preserve the candidate panel's internal relationships under the chosen null and account for any common factors that the question conditions on.

**10.4.2** A maximum statistic is natural when a card offers the single best match. For larger sets, false discovery rate control can be appropriate when valid individual probabilities exist. Benjamini–Hochberg and the more conservative Benjamini–Yekutieli option have different dependence conditions [E14]. Neither repairs invalid input probabilities or undisclosed selection. Repeating a search on every new release adds a monitoring problem. Define the review schedule and track the rate of later withdrawals.

**10.4.3** Partial association after controlling for common inflation, a macro factor or a shared trend can answer a valuable second question. Record the controls and fit them on eligible data. Excluding a genuine shared economic channel can also remove the effect of interest. For persistent levels with a plausible long-run equilibrium, investigate cointegration under a separate reviewed method. Reserve nonlinear dependence and broad lead searches for a deliberate comparison view until their stability and explanation are demonstrated.

### 10.5 The difference between preceding and predicting

Suppose X for January is released on 20 March and Y for February on 5 March. X is one month earlier in economic time. On 5 March it is unavailable. A correlation at lag one is therefore irrelevant to that decision. A credible predictive comparison needs historical availability, the then-current data vintage, a baseline using only the target's eligible history, a prespecified horizon and loss, repeated rolling origins and an untouched assessment period. All seasonal preprocessing must respect those origins. Even improved forecast accuracy would leave causality as a separate question.

Begin with contemporaneous descriptive comparisons and curated economic links. Enable a lead label only with an explicitly stated meaning and evidence. Keep predictive claims outside an ordinary hover card.

## 11. What the analyst sees

### 11.1 Three ways to try the idea before committing to a layout

| Code | Interaction | Strong use | Main risk | Suggested trial |
|---|---|---|---|---|
| U01 | Brief preview on hover or keyboard focus | Scan many rows and decide where to look | Covering the next row, flicker or too much text | Value, two comparisons and one useful explanation. Keep the preview dismissible. |
| U02 | Pinned inspector beside a table or chart | Investigate while keeping the original context | Changes in selection can silently replace the question | Freeze selected series, cell date, scope and edition until the user deliberately changes them. |
| U03 | Comparison workspace | Compare windows, transformations, methods, components and evidence | Too many choices for routine reading | Open from one selected clue. Carry the original comparison into the new view. |

For a touch device, tapping the same affordance can open a sheet. On desktop keep focus and pointer routes equivalent, support dismissal, avoid colour-only evidence and let the reader move into an expanded view without losing the selection. Never make a hover the sole route to an explanation. The same interaction contract can serve an AppDock surface or an independently hosted local application.

### 11.2 What a compact preview might actually say

> **Business lending · October 2026**  
> New lending · country total · 7,975.5 billion rubles  
> **+4.08%** since September · **−16.47%** since October last year · nominal ruble amounts  
> Ruble lending rose by 395.4 billion. Other currencies and precious metals fell by 83.1 billion.  
> **Inspect change** · **Compare with households**

This short preview deliberately shows no fitted coefficient. It already gives the reason to investigate. The October change is mainly a currency composition story in arithmetic terms. “Inspect change” can reveal the one-million residual, the precise amounts and the three contributions. The empirical comparison remains a choice.

A pinned inspector can carry the following additional information without hiding the table.

| Code | Inspector area | Example answer |
|---|---|---|
| UI1 | Period and scope | October monthly flow. The last complete quarter is Q3. The displayed series includes individual entrepreneurs. |
| UI2 | Change | September to October, +312.392 billion. Show exact operands and offer the publisher's 4.4% on a different valuation basis [E16]. |
| UI3 | Components | Ruble issuance +5.160 pp of total growth, other currencies and precious metals −1.084 pp. Show residual at native precision. |
| UI4 | Seasonal view | Research estimates require calendar review. Open the unadjusted line, X-11, SEATS, warnings and revision history. |
| UI5 | Related measure | Business debt rose by 1,168.825 billion. Open the stock-flow explanation. |
| UI6 | Peer comparison | Household issuance. Raw monthly log changes moved together over 81 pairs. The estimate weakens after adjustment. |
| UI7 | Reuse | Copy a qualified sentence, show the calculation, export the rows or save the question for a later refresh. |

If the user picks UI6, start with two aligned plots, mark gaps and breaks, and display the same transformed interval on both axes. Show the common date range, paired count, transformation, coefficient, sign, lag convention and stability. A switch between unadjusted, adjusted and YoY comparisons should recompute the evidence for that exact choice. Show the full-sample dependence of a historical adjusted plot. Keep the raw values one step away.

### 11.3 One concept, several surfaces

| Code | Surface | Useful initial capability | What stays shared |
|---|---|---|---|
| U11 | Python, Jupyter and Colab | A normal function returns a typed result, a compact table and an explanation. Optional plots can be rendered inline. | The same selection, method, profile, availability checks and evidence as the desktop |
| U12 | Tabularium and workbook production | A build can materialise a small selected set of values, changes, comparison dates and explanations. A notebook can operate on a declared extract. | The same calculations and result identities. A saved table requires no persistent computation service. |
| U13 | Desktop application | Preview, pin, switch comparison, inspect diagnostics and schedule an explicitly requested expensive fit | A presentation layer consumes results and capability descriptions. |
| U14 | Compact or touch surface | A small initial answer, expansion on tap and deferred detailed charts | The same meaning, selected period, permissions, caveats and evidence |
| U15 | Agent or analytical consumer | Structured requests with bounded output and an explanation suitable for a citation | Identical rules for admissibility and confidentiality. The caller cannot skip them through natural language. |

The initial notebook result can be as short as the following. These rows illustrate the proposed output of a call, including an explicit refusal.

| Code | Selection | Calculation | Result | Detail |
|---|---|---|---|---|
| NB1 | F, October | Previous month | +4.076562% | Baseline September, 7,663,124 million |
| NB2 | F, October | Year earlier | −16.470291% | Baseline October 2025, 9,548,119 million |
| NB3 | F, Q4 | Quarter total | Missing | October present, November and December absent |
| NB4 | F, October | Adjusted previous month | Review required | Open the two model estimates and the trading-day warning. |
| NB5 | F and H | Explore comparable series | 81 pairs | Monthly log changes, zero lag, sensitivity to seasonal treatment |

A workbook can contain values and a compact explanatory table without macros. A notebook can show the same card or chart interactively if desired. Neither requires waiting for a full desktop release to test whether analysts understand the wording.

### 11.4 Prototype the reading task

Present three questions, first with just U01, then U01 plus U02, then U03. Ask the reader to identify the last complete quarter, explain the October increase despite the annual decline, and decide whether the household relationship is safe to quote. Observe whether the reader can reveal the denominator, spot an incomplete interval and distinguish composition from co-movement. Measure correct interpretation, time to evidence, unwanted preview activations and whether the original selection was lost.

Try the same tasks on a rate, a cumulative budget series, a region with an absent month and a series with no eligible peer. Include a keyboard-only route and a notebook rendering. Promote a preview rule only after evidence that it helps a reader answer accurately. The layout and the number of items remain open product choices.

## 12. Where calculations live

### 12.1 Data routes and ownership

**12.1.1** Source processing owns the meaning of native observations, including original dates, rounding, published adjustment and measurement conventions. Harmonisation makes comparable coordinates explicit. A calculation may operate on qualified records, a fully harmonised Universe selection or a self-contained user input with adequate declarations. A one-off calculation on records requires no database.

**12.1.2** Within the data hierarchy, an acquisition may produce originals, readables or records as appropriate. Calculations can consume records for a direct wiki product or consume a published Universe edition. Only fully harmonised inputs and explicitly admitted derived measures belong in Universe. A chart, workbook or preview can use an ephemeral result without enrolling it as a new canonical measure.

**12.1.3** A retained derived series needs a stable definition, scope, native unit, time basis, method identity, input edition references, derivation, review status and an update rule. Keep it distinguishable from reported, reconstructed, adjusted and forecast values. The user can retrieve the original series even after requesting multiple transformations. Results fit existing observation, product and evidence roles. A separate general-purpose data tier for calculation output would duplicate those responsibilities.

**12.1.4** A forecast document can operate independently of statistical data. If a user explicitly links an actual measure, record the target definition, scenario, horizon, unit, aggregation, adjustment profile, permitted actual vintage and comparison rule. An approved forecast must survive a later statistical revision unchanged. A comparison can be recomputed as a new result. Model extensions from X-13 are never submitted forecasts or a reason to require a forecast subsystem.

### 12.2 Execution options

| Code | Where to work | Good fit | Required comparison against the reference |
|---|---|---|---|
| B01 | In-process typed operations | Small extracts, user calculations, reference arithmetic and explanations | Exact decimal arithmetic, classifications and operand lineage |
| B02 | Vectorised columnar execution | Large regular panels, rolling methods, prepared candidate screens | Missing masks, period positions, unit and type preservation, ordering, deterministic tie rules and tolerances |
| B03 | Database execution through an adapter | Filtered grouped sums, partitioned queries, eligible joins and repeated reads | Calendar correctness, null semantics, denominator selection, precision, stable edition and access scope |
| B04 | Statistical provider | X-13 fits and explicitly reviewed model operations | Actual model, warnings, components, run identity, time alignment and numerical agreement |
| B05 | Prepared projection | High-frequency reading of a bounded set of indicators | Match the exact selection, scope, edition and method. Rebuild when any relevant dependency changes. |

The economic method is portable across storage engines. A row-based SQL lag can have the same January-to-March failure as V05. A database sum can ignore missing rows and still return a plausible number. Push work into an adapter only if it can prove expected membership, completeness, date mapping and numerical equivalence. Otherwise retrieve the bounded inputs and use the reference calculation.

### 12.3 What to compute eagerly

| Code | When | Work |
|---|---|---|
| F01 | On admission or definition change | Validate frequency, measurement traits, declared component and peer relationships, likely method eligibility and source precision. |
| F02 | On a new eligible observation | Refresh affected comparisons, complete windows, simple shares, additive explanations and freshness information for active questions. |
| F03 | On an approved schedule or explicit request | Run statistical adjustments, diagnostics, revision studies and bounded association searches. |
| F04 | On hover or focus | Read a small authorised projection, format it and offer expansion. Avoid fitting models, initiating network acquisition or launching a full statistical search. |
| F05 | On pin or expansion | Load exact evidence, series plots, alternate methods and explicit recalculation options. Cancel obsolete requests when the selection changes. |

A small performance exercise measured **one** prepared target against 500, 5,000 and 20,000 total dense series with 120 observations. The matrices were already centred and normalised. Computing zero-lag inner products and selecting three absolute maxima took median times of **0.058, 0.970 and 4.771 ms** over 51 repetitions. Corresponding 95th percentiles were 0.743, 2.130 and 7.887 ms. One local executable run, including input and output handling in the harness, took medians of **26.6 ms** for X-11 and **51.5 ms** for SEATS over 20 repetitions each. The 95th percentiles were 47.8 and 99.4 ms.

These are indicative single-host microbenchmarks. They omit user-interface work, source access, policy checks, missing-value alignment, multiple lags, recalibration and durable evidence. They suggest that simple arithmetic and restricted comparisons can be inexpensive. They do not establish an application latency guarantee. For 20,000 series a full undirected graph already has 199,990,000 possible pairs before windows or lags. Prioritise active questions and economically related groups. Store bounded results with admission evidence. Preserve enough information to reconsider previously rejected candidates when the universe changes.

### 12.4 Identity, reuse and invalidation

Cache a computation by the resolved definition and profile, input identities and editions, native support, transformations, parameters, calendar, provider and numerical policy. Include the authorised data boundary and information cutoff. For a relationship include both sides, the candidate family, exclusions, search grid and validation policy. A presentation key can additionally include language, display units, rounding and view settings. Recheck permissions on access and evict inaccessible previews.

| Code | Event | Minimum work to reconsider |
|---|---|---|
| R01 | One monthly flow corrected | Its own value, comparisons using it as current or base, containing quarter and year, affected rolling windows, ratios and contributions |
| R02 | One cumulative value corrected | The period ending there and the next difference within the cycle, affected interval endpoints and derived values |
| R03 | One closing balance corrected | Changes on either side, shares at that close, coarser closing periods only where it is their eligible endpoint |
| R04 | One X-13 input or calendar changed | Refit the affected span under the revision policy. Compare the full adjusted result before refreshing dependent comparisons. |
| R05 | A new candidate or shared definition appears | Reassess the search family, multiplicity, duplicate suppression and rankings, including apparently unaffected top items. |
| R06 | Permission or audience changed | Re-evaluate the visible candidate set, cached outputs, exports and evidence access before reuse. |
| R07 | Only a display label changed | Re-render eligible presentations. Preserve the numerical result when meaning is unchanged. |

Distinguish a saved fixed answer from a saved question that follows new data. When refreshing the latter, show the earlier answer, current answer and the reason for change. For an adjusted series, a comparison with fixed raw inputs and a changed specification helps isolate a method change. When several inputs changed, report the combined effect unless the order of attribution has been defined.

## 13. How to test and introduce the design

### 13.1 Reference cases that should travel with every binding

| Code | Test | Expected decision |
|---|---|---|
| AT01 | January 100 and March 120 with missing February | Adjacent observations differ by 20. March month-on-month is unavailable. An explicit two-month comparison is +20%. |
| AT02 | Monthly cumulative sequence 10, 25, 21 under an eligible signed policy | Flows 10, 15, −4. Reaccumulation gives the original sequence. |
| AT03 | First observation in June with unknown reset history | Decline a monthly flow. Accept a later endpoint difference only for the precise covered interval. |
| AT04 | June 90, July 115, August missing, September 180 cumulative | Q3 equals 90. The two missing monthly flows remain unresolved. |
| AT05 | Three period flows 0, missing, 5 | No complete quarter. Replacing missing by a reported zero gives 5. |
| AT06 | Missing closing balance with earlier observations | No close unless a separately authorised as-of rule applies. |
| AT07 | Same period with several releases or methodologies | Require an edition and compatibility decision before a join. Avoid duplicated rows. |
| AT08 | Rate 12% to 11.5% | −0.5 pp, −50 basis points, about −4.167% relative. |
| AT09 | Growth base 0, negative base, sign switch and 100 to 0 | Separate undefined and signed cases. Last case gives −100% under ordinary growth. |
| AT10 | Index 105 on a year-earlier percent base | +5% against the stated base. A second YoY transformation requires a different question. |
| AT11 | Part shares 1/2 and 9/90 | Aggregate share 10/92. Label 30% only as a mean of monthly shares. |
| AT12 | Fiscal start outside January, leap-year February or a 53rd week | Use a known calendar map or give a reason. No positional approximation. |
| AT13 | A provider returns a stale file, reordered dates, a log-zero error or an unsupported horizon | Reject the attempted result with the observed failure. Existing accepted evidence remains intact. |
| AT14 | Two identical series under different scales and a component of the target | Collapse aliases and identify the component. Exclude both from independent discovery. |
| AT15 | A lagged candidate released too late, a revised past observation or a future-dependent filter | Decline a real-time lead claim. A retrospective comparison can carry an explicit label. |
| AT16 | A previously visible candidate becomes inaccessible | All applicable displays and cached suggestions respect the changed scope. |
| AT17 | The same plan in a notebook, product build and desktop | Match statuses, named operands, economic periods and numeric results at the declared precision. |
| AT18 | A batch with one valid member, one gap and one unsupported measure | Preserve each outcome and prevent a partial result from masquerading as a complete release. |
| AT19 | October issuance growth calculated from the ruble levels and the publisher's rate excluding exchange-rate revaluation | Label +4.08% and +4.4% separately. Do not treat the mismatch as rounding or seasonal adjustment [E16]. |

Add property tests over generated calendars and partitions. Complete additive windows must agree when summed directly or through eligible subperiods. Converting a complete cumulative series to flows and back must recover the original. Multiplying both operands by the same positive scale must leave a share unchanged. Contributions plus the residual must reconcile to aggregate growth. A shift in the input order should either normalise to the same calendar or be rejected before calculation. A changed label should leave numerical identity intact. Include deliberate violations of each precondition.

### 13.2 Sequence the work around a usable outcome

| Code | Delivery | Acceptance evidence |
|---|---|---|
| P11 | Callable comparisons and period conversion | Run Q01–Q05 in a notebook on local input and harmonised records. Demonstrate interval projection, missing reasons, scale changes and the live example in section 14. |
| P12 | Reusable profile descriptions and prepared context | A user can ask which calculations apply, see why one was declined and reproduce the same change in a workbook build. |
| P13 | X-13 research capability | Run both decompositions, the short and zero failures, the omitted-month check, known-calendar control and endpoint trials. Show actual diagnostics. |
| P14 | First reviewed seasonal family | Agree the applicable calendar, economic target, treatment of structural changes, evidence requirements and review policy. Demonstrate parity in intended environments. |
| P15 | Useful contextual reading | Show components, denominator, freshness, known peers and a pinned comparison using the same evidence in desktop and notebook trials. |
| P16 | Empirical suggestions | Control false displays on null panels resembling the real data, recover known links, test stability prospectively and permit no suggestion. |
| P17 | Optional lead studies | Demonstrate a reproducible advantage at the required horizon using actual release vintages before introducing predictive language. |

P13 can proceed alongside P11. P15 can start with a prepared card before any model is accepted. A technically complex method should not delay access to simple, reliable arithmetic. A functioning preview should not force statistical approval.

### 13.3 What remains to decide

**13.3.1** Adopt the separation of economic method, profile, implementation and user request as the target for review. Resolve the common interval projection and calendar comparison gaps first. Establish which stock, flow, index and rate treatments each domain can certify.

**13.3.2** Choose a first seasonal family with sufficient history and a maintainable local calendar. Review competing adjustments with a specialist and users who quote the series. Establish acceptable revision sizes by the decisions that the estimates inform. The examples here do not choose a universal filter or release threshold.

**13.3.3** Test whether a brief explanation plus an optional comparison serves users better than a headline coefficient. Decide whether an empirical suggestion should appear automatically, only in the inspector or only after a deliberate request. Measure its contribution to correct interpretation and its false-display rate. The evidence supports separating the three layers now and settling the layout after observation.

## 14. Reproducible experiments

### 14.1 Existing Strategy Box invocation

The first example uses the actual invocation path examined in this study. It needs the statistical package and no numerical provider. The series is an explicitly constructed control. Its source assessment covers the four supplied months. The requested quarterly coverage is assessed separately.

```python
from datetime import date
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.period_conversion import PeriodConversion
from stratbox.shared.data.timeseries import TimeSeries

s = TimeSeries(
    {"metric": "example.issued", "subject": "country"},
    ("2026-07", "2026-08", "2026-09", "2026-10"),
    (8139930, 7183059, 7663124, 7975516),
    "million_rubles", "monthly", "flow",
    assessment=Assessment("complete"),
)
spec = PeriodConversion("quarterly", "sum", last=date(2026, 12, 31))
with StrategyBox() as box:
    response = box.invoke("operation.timeseries.aggregate",
                          inputs={"series": s, "conversion": spec})
    assert response.outcome == "succeeded", response.diagnostics
    quarters = response.output("series")
    assert quarters.values == (22986113, None)
    assert quarters.assessment.status == "partial"
```

To reproduce the other contract probes, use these controls.

| Code | Input and operation | Observation to check |
|---|---|---|
| RE1 | Replace `flow` by `stock` and request `sum`. Then restore `flow` and request `end`. | Both incompatible rules fail. Set August to `None` and request a flow sum to observe the Q3 gap. |
| RE2 | Build a one-grain stock dataset with reported decimal values 100 and 120, common unit, scale, subject, perimeter, definition, method and reference identities and the two V05 dates. Send it as `observations` to the two change calls. | Inspect the absolute result and repeat at the calculation layer with an explicit one-month and two-month lag. |
| RE3 | Give a local test provider the original series as both the original and adjusted fields. Bind its fingerprint to both adjustment and diagnostics. Use a test method, complete assessments and the Boolean checks `residual_seasonality` and `outlier_policy`. | Use the two date sequences in section 2.4 and toggle the first check. The provider performs no seasonal calculation. |
| RE4 | Use the fiscal profile `minfin.budget.period_flows` with coherent synthetic scope fields, `flow`, `basis=ytd` and calendar-year intervals. Prepare one series from the derived observations. | Compare direct quarterly conversion before and after the checked closing-date projection. Delete the second month to test rejection. |

The focused local test set comprised `test_adjustment_acceptance`, `test_period_conversion`, `test_timeseries`, `test_calculation_quantity_outputs`, `test_scientific_calculation_profiles` and `test_calculation_guards`. The date of the examined implementation matters if the existing contracts subsequently change.

### 14.2 Fixed data for the numerical comparisons

The following data are an explicit reproducibility fixture. The research used national aggregates in an economic workbook available through Tabularium. The banking rows are derived from public Bank of Russia statistics [E01, E15]. Use the dates as economic month labels in this extract. The panel omits the surrounding boundary months and uses the common complete span. It does not certify publication dates, reflect an independent extraction of each historical release or identify a vintage known to an analyst at the time. Figures were converted from billions to integer millions of rubles. The largest observed floating conversion residue before rounding was below 0.000001 million.

| Code | Field | Time treatment |
|---|---|---|
| F | New lending to legal entities and individual entrepreneurs, total | Monthly flow |
| R | Ruble component of F | Monthly flow |
| X | Foreign currency and precious metals component of F, in ruble equivalents | Monthly flow |
| H | New lending to individuals, total | Monthly flow |
| B | Outstanding loans to legal entities and individual entrepreneurs | Closing balance |
| D | Overdue loans included in B | Closing balance |
| P | Outstanding loans to individuals | Closing balance |

Save the following block as `panel.csv` for the numerical examples. The canonical bytes are UTF-8 with LF endings and a final newline. The SHA-256 digest is `99b6ce6469e508b0f3153992a12ab342f058aa522db283c84e1da84335496008`.

```csv
month,F,R,X,H,B,D,P
2020-01,4617849,4040312,577538,1055279,33151910,2376550,17704026
2020-02,5544875,4390093,1154781,1172619,33474521,2358407,17916773
2020-03,6771486,5485236,1286250,1399299,35397372,2431602,18219292
2020-04,4850420,4037216,813204,755189,35500425,2369671,18085341
2020-05,4291768,3481412,810356,851706,35104261,2368646,18105602
2020-06,6156469,4910614,1245855,1156542,35255061,2411733,18283966
2020-07,7509367,5822441,1686926,1351874,35918490,2405430,18569191
2020-08,6367056,5013372,1353684,1439930,36475290,2400775,18929530
2020-09,6903226,5734639,1168587,1532348,37288118,2400374,19284924
2020-10,6848848,5857887,990962,1577122,37725303,2402236,19670887
2020-11,6521789,5438399,1083390,1564715,37637636,2355647,19799600
2020-12,8429188,7250583,1178605,1714536,37242452,2367515,19925665
2021-01,4515167,3953431,561736,1171575,37472462,2370941,20086737
2021-02,5449873,5046731,403141,1404144,37430870,2323702,20375898
2021-03,6974057,6440122,533935,1756246,37780901,2292735,20813283
2021-04,7684793,7161612,523181,1843216,38430848,2286393,21252394
2021-05,6119425,5849675,269750,1688035,38757235,2298692,21716466
2021-06,7358359,6844591,513768,1871096,39117154,2839510,22246726
2021-07,8269601,7712644,556957,1728203,39947688,2749228,22639709
2021-08,8152490,7105933,1046557,1819084,40585321,2779185,23097365
2021-09,7565237,6792790,772447,1824882,41066703,2756240,23532034
2021-10,7414571,6820666,593906,1810365,41705361,2776053,23902365
2021-11,6982998,6001619,981379,1861646,42517475,2921732,24121739
2021-12,9160939,7348340,1812599,2081786,42734654,2873322,24479744
2022-01,5399672,4188455,1211217,1468824,43198738,2871701,24725702
2022-02,6370846,5292700,1078146,1722833,44920464,2845577,25165054
2022-03,5318699,3822230,1496468,1341044,45149405,3023639,25193666
2022-04,4768289,4223781,544508,885630,44706617,2971109,24962647
2022-05,3932303,3794060,138243,1031224,44097226,2934154,24891462
2022-06,5209410,5058279,151130,1347559,43511653,2767353,24993365
2022-07,4874474,4657423,217051,1488402,44783450,2768145,25247935
2022-08,5843503,5377296,466207,1729077,45974431,2766351,25526493
2022-09,5802989,5055029,747960,1751222,46746473,2731866,25946336
2022-10,5617528,5022626,594902,1635039,48375202,2758033,26216720
2022-11,4794354,4485865,308489,1772574,49160438,2766446,26538592
2022-12,7954843,7260308,694535,2112455,50844958,2809116,26869679
2023-01,4058145,3866568,191577,1400865,50689389,2840432,27034176
2023-02,5429306,5087947,341358,1606227,52214096,2816464,27311746
2023-03,5618630,5319429,299202,2060838,53380389,2780528,27808293
2023-04,5150388,4990482,159906,2008304,54560439,2830238,28301704
2023-05,5420690,4952347,468343,2142591,55422437,2865181,28875219
2023-06,5963631,5705901,257729,2202388,56607930,2851718,29489943
2023-07,7023145,6244022,779123,2309026,58767517,2850347,30025252
2023-08,7067386,6668543,398843,2652680,60277217,3321785,31009718
2023-09,6556567,6377635,178932,2577153,61810593,2810898,31936015
2023-10,7302982,7009036,293946,2435353,63018974,2765190,32653774
2023-11,6224989,5967160,257829,2328429,63807852,2767459,33114086
2023-12,8577321,8015727,561594,2411909,64812246,2671317,33161519
2024-01,4596928,4364669,232259,1714940,64996225,2692536,33400964
2024-02,6027719,5508044,519675,1953716,65759590,2706019,33680785
2024-03,8051676,7582469,469207,2422830,66958932,2683310,34247228
2024-04,7461371,6826962,634409,2449177,68142568,2688156,34697724
2024-05,7456865,6851741,605123,2711138,69464050,2690698,35221343
2024-06,7028601,6607691,420910,2994920,70078625,2718355,36046250
2024-07,7803340,7410097,393244,2329917,71559747,2737470,36078672
2024-08,7581651,7246262,335389,2284986,73081593,2687547,36453090
2024-09,7942667,7777204,165463,2131527,74670874,2697735,36522017
2024-10,8805629,8503423,302206,1976931,76810979,2706179,36357620
2024-11,6103109,5770350,332759,1717922,78177723,2664421,35509526
2024-12,8861635,8632210,229425,2114816,77729359,2661202,34968261
2025-01,4206060,4071336,134724,1386982,76471037,2700514,34766820
2025-02,5414295,4958150,456145,1490467,75753369,2729691,34656777
2025-03,7021816,6746360,275456,1705169,76215638,2765709,34652400
2025-04,6770923,6466426,304497,1715099,77055646,2751340,34685101
2025-05,5451048,5225593,225455,1761900,77220396,2772521,34815608
2025-06,6933972,6667746,266226,1815716,77783537,2808072,34837725
2025-07,7572988,7024931,548057,1971050,78659225,2816229,34792201
2025-08,7947951,7350308,597643,2085008,79684852,2827694,35110119
2025-09,7734324,7410389,323935,2041947,80744404,2881803,35339043
2025-10,9548119,8857103,691017,2219135,82716928,2955877,35657960
2025-11,6794636,6409622,385014,2169592,83998237,3031326,35863355
2025-12,9586359,9063128,523230,2562440,84950836,2876832,36030312
2026-01,4856693,4284857,571836,1866750,84081987,2918400,36317600
2026-02,6306065,5935337,370728,1787791,84117880,2982031,36348128
2026-03,7170686,6938787,231899,2138913,84562266,3012092,36482776
2026-04,7746817,7391053,355765,2103064,85289107,3124396,36589548
2026-05,5847103,5501228,345875,2180071,85659789,3188781,36840183
2026-06,7651721,7041478,610243,2362978,86839397,3170900,37197884
2026-07,8139930,7596759,543171,2278577,88450215,3185881,37413036
2026-08,7183059,6688568,494492,2336795,90145692,3239385,37626981
2026-09,7663124,7170822,492302,2492423,91110656,3318779,37666225
2026-10,7975516,7566268,409247,2235211,92279481,3333905,37789908
```

For the cross-frequency checks, use groups of three or twelve starting in January 2020, truncate only the final incomplete group and apply the field-specific time treatment. As additional control totals, the six annual F amounts were 74,812,341, 85,647,510, 65,886,910, 74,393,180, 87,721,191 and 84,982,491. The comparison against the then-available quarterly and annual workbook cells was a separate inspection. A later regenerated workbook may contain revised values.

The next block contains the cumulative fiscal controls in billions of rubles, one row per calendar year from 2020 through November 2026. Preserve the decimal strings as supplied for arithmetic replay. Their precision reflects the workbook representation. Save as `budget.txt`.

```text
1556.54942081998,2818.89017184149,4731.33638950965,7001.9931719292,7891.0404463902,9091.8705867754,10399.7058269605,11688.3300815192,13216.6821900242,15145.3955783227,16528.6052830826,18719.0899352138
1503.98518598817,2755.56375325246,5299.92350505028,7486.8261652169,9320.26958909553,11265.7703208131,13651.1284674495,15697.7515377488,17923.8715622089,20431.7456777972,22440.0334363578,25286.3775834946
2088.81280417342,4205.52332894014,7163.12245915296,10033.7912710266,12042.74077247057,14017.1171916644,15774.3699399982,17606.5543546596,19739.23709567913,22139.4668230871,24779.8318229313,27824.39291459144
1357.005667142382,3164.240401760805,5678.939682499364,7785.107003502068,9818.72965170907,12381.58785899452,14525.46534001601,16991.5364317933,19734.4708159222,23107.35210290707,25964.02832621038,29124.04991449174
2397.321319259283,5027.80920530773,8721.640807966882,11689.30833113127,14292.09857683373,17097.45834702477,19753.0581692201,23036.2300994082,26284.73314079464,29678.79404463602,32677.3980389954,36708.6089542217
2672.363898121249,5347.224476601101,9055.055924786559,12279.47296031995,14740.3396265277,17594.31878923125,20327.5773157958,23739.49019541651,26953.5158404676,29939.5191898292,32945.6709978539,37283.7722227787
2364.33723779394,4769.616364985766,8314.98289253254,11726.9622815325,14787.4037561984,18641.86705445849,22134.9800761895,25952.4277935925,29665.2895889313,33202.6636823001,37000.25298162259
```

```python
from decimal import Decimal
from pathlib import Path

values = [Decimal(s) for line in Path("budget.txt").read_text().splitlines()
          for s in line.split(",")]
assert len(values) == 83
flows = [v if i % 12 == 0 else v-values[i-1] for i, v in enumerate(values)]
direct = [values[i] if i % 12 == 2 else values[i]-values[i-3]
          for i in range(2, len(values), 3)]
sums = [sum(flows[i-2:i+1]) for i in range(2, len(values), 3)]
assert len(sums) == 27 and direct == sums
print(direct[-3:])
```

### 14.3 X-13, endpoint and correlation replay

The local numerical setup used Linux x86-64, Python 3.12.16, NumPy 2.3.5 and SciPy 1.17.0. The main executable identified itself as X-13ARIMA-SEATS 1.1 build 62 with text reports. A second isolated executable identified itself as build 61 with HTML reports. The experimental distributions were `x13as 1.1.62.post1` and `x13binary 1.1.61` respectively. These details identify the trial environment. They impose no distribution or packaging choice on Strategy Box.

The following research harness expects `X13_TEXT` to point to a trusted local text executable. Read the panel from the current working directory. The first part through the six raw comparisons runs independently of the executable. The last control deliberately simulates a caller that lost its dates. The harness is limited to these fixed specifications and dense numeric fixtures. It reports numerical output even when warnings would prevent publication.

```python
import csv
import os
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory
import numpy as np
from scipy.stats import spearmanr

with open("panel.csv", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
dates = [r["month"] for r in rows]
assert dates == [f"{2020+i//12}-{1+i%12:02d}" for i in range(82)]
F, R, X, H, B, D, P = [np.array([int(r[c]) for r in rows]) for c in "FRXHBDP"]
assert F[-4:-1].sum() == 22986113
assert np.count_nonzero(F-R-X) == 17
assert abs(F-R-X).max() == 1

def growth(x):
    return 100 * (x[1:] / x[:-1] - 1)

def compare(x, y):
    corr = lambda u, v: np.corrcoef(u, v)[0, 1]
    a, b = np.diff(np.log(x)), np.diff(np.log(y))
    w = [corr(a[i:i+36], b[i:i+36]) for i in range(len(a)-35)]
    j = len(a) // 2
    print(corr(x, y), corr(a, b), spearmanr(a, b).statistic,
          corr(x[12:]/x[:-12]-1, y[12:]/y[:-12]-1),
          corr(a[:j], b[:j]), corr(a[j:], b[j:]), min(w), max(w))

for x, y in [(B, P), (F, H), (F, R), (B, D), (F, B), (P, H)]:
    compare(x, y)

engine = Path(os.environ["X13_TEXT"]).resolve(strict=True)

def lines(x):
    return "\n".join(" ".join(map(str, x[i:i+4])) for i in range(0, len(x), 4))

def fit(x, method="x11", extra="", year=2020, period=12):
    assert method in ("x11", "seats") and period in (4, 12)
    suffix = "d11" if method == "x11" else "s11"
    end = ("x11 { mode=mult save=(d11 d10 d12 d13) }" if method == "x11"
           else "seats { save=(s11 s10 s12 s13) }")
    spec = f"""series {{
 start={year}.1
 period={period}
 data=(
 {lines(x)}
 )
}}
transform {{ function=log }}
arima {{ model=(0 1 1)(0 1 1) }}
{extra}
estimate {{ }}
check {{ }}
forecast {{ maxlead={period} }}
{end}
"""
    with TemporaryDirectory() as temp:
        d = Path(temp)
        (d / "case.spc").write_text(spec, encoding="ascii")
        proc = subprocess.run([str(engine), "case", "-s"], cwd=d,
                              capture_output=True, timeout=30)
        err = (d / "case.err").read_text(errors="replace")
        output = d / ("case." + suffix)
        if proc.returncode or "ERROR:" in err or not output.exists():
            raise ValueError(proc.returncode, err)
        table = np.loadtxt(output, skiprows=2)
        assert len(table) == len(x) and np.isfinite(table).all()
        expected = [(year+i//period)*100 + i%period+1 for i in range(len(x))]
        assert np.array_equal(table[:, 0], expected)
        udg = (d / "case.udg").read_text(errors="replace")
        return table[:, 1], err, udg

for method in ("x11", "seats"):
    runs = [fit(x, method) for x in (F, R, X, H)]
    a, b, c, h = [r[0] for r in runs]
    print(method, a[-1], growth(a)[-1], runs[0][1])
    print("indirect", (b+c)[-1], growth(b+c)[-1])
    print("gap", np.quantile(abs(100*(a/(b+c)-1)), [.5, 1]))
    compare(a, h)
    for extra in ("outlier { }", "regression { variables=(td) }",
                  "regression { variables=(td) }\noutlier { }"):
        adjusted, errors, diagnostics = fit(F, method, extra)
        print(extra, adjusted[-1], growth(adjusted)[-1])
    z = {n: fit(F[:n], method)[0] for n in range(60, 82)}
    z[82] = a
    print("Q3 with September and October cuts", z[81][-3:].sum(), a[-4:-1].sum())
    for horizon in (1, 3, 6, 12, None):
        result = []
        for n in range(60, 82):
            end = 82 if horizon is None else n+horizon
            if end > 82:
                continue
            u, v = z[n], z[end][:n]
            g, j = growth(u)[-1], growth(v)[-1]
            result.append((100*(v[-1]/u[-1]-1), j-g, g*j < 0))
        e = np.array(result)
        print(horizon, len(e), np.quantile(abs(e[:, :2]), [.5, 1], axis=0),
              e[:, 2].sum())

print("quarterly", fit(F[:81].reshape(27, 3).sum(1), period=4)[0][-1])
for invalid in (F[:24], np.r_[F[:-1], 0]):
    try:
        fit(invalid)
    except ValueError as exc:
        print("expected refusal", exc)
    else:
        raise AssertionError("Unexpected successful adjustment")
print("compressed vector control only", growth(fit(np.delete(F, 50))[0])[-1])
```

To check the diagnostic claims, examine the returned text and the `.udg` entries for `nobs`, `nfcst`, `arimamdl`, `converged`, `qssadj`, `peaks.td` and method-specific fields including `f3.m07`, `f3.q` or `seatsmdl`. The second build used the same two baseline specification texts and the same numerical table comparison, with its HTML error report read separately. The text-only harness assumes a `.err` file and should not be pointed at the HTML build unchanged.

### 14.4 Known exposure and selection controls

Continue after the `fit` definition to reproduce Z01 and Z02. The additional year supplies the required regressor extension. The target contains genuine irregular variation, so the comparison rewards retaining that variation.

```python
rng = np.random.default_rng(1322)
z = rng.integers(-2, 3, (16, 12))
x = (z - z[:15].mean(axis=0)).ravel()
t = np.arange(180)
target = 10000*np.exp(.002*t + .02*np.sin(2*np.pi*t/43)
                      + rng.normal(0, .018, 180))
raw = np.rint(target*np.exp(.12*np.sin(2*np.pi*t/12)
              + .07*np.cos(4*np.pi*t/12) + .045*x[:180])).astype(int)
extra = ("regression { user=(work) start=2010.1 usertype=(td) data=(\n"
         + lines([f"{v:.8f}" for v in x]) + "\n) }")
for options in ("", extra):
    sa, warnings, diagnostics = fit(raw, extra=options, year=2010)
    error = sa/target-1
    print(100*abs(error).mean(), 100*abs(error[-12:]).mean(),
          np.corrcoef(error, x[:180])[0, 1])
```

The next experiment runs independently with NumPy. The first calibration continues the stream after the 500 panels. The second restarts it with the specified new seed. Columns numbered from zero in `select` refer to the 80 candidates, excluding the target. The “correct” pair is meaningful only in the signal case.

```python
import numpy as np
rng = np.random.default_rng(22026)

def scan(x, lo, hi):
    y = x[0, lo+6:hi]
    y = y - y.mean()
    w = np.stack([x[1:, lo+6-k:hi-k] for k in range(7)])
    w = w - w.mean(axis=-1, keepdims=True)
    return (w*y).sum(-1) / np.sqrt((y*y).sum() * (w*w).sum(-1))

def select(x):
    a, b = scan(x, 0, 96), scan(x, 96, 144)
    k, j = np.unravel_index(abs(a).argmax(), a.shape)
    return a[k, j], b[k, j], k, j

def simulate():
    e = rng.standard_normal((81, 204))
    z = e.copy()
    for i in range(1, 204):
        z[:, i] += 0.8*z[:, i-1]
    z = z[:, 60:]
    signal = z.copy()
    signal[0, 2:] = 0.8*z[1, :-2] + 0.6*z[0, 2:]
    return select(z), select(e[:, 60:]), select(signal)

ans = np.array([simulate() for i in range(500)])
for seed in (None, 22027):
    if seed is not None:
        rng = np.random.default_rng(seed)
    reserve = np.array([abs(simulate()[0][0]) for i in range(999)])
    print("calibration", seed, np.sort(reserve)[949])
    for case in ans.transpose(1, 0, 2):
        a, b, k, j = case.T
        strong = abs(a) >= .5
        later = np.sign(a)*b >= .5
        correct = (k == 2) & (j == 0)
        print(np.quantile(abs(a), [.5, .95]), strong.sum(), (a*b > 0).sum(),
              (strong & later).sum(), correct.sum(), (correct & strong & later).sum())
        probability = (1 + (reserve[:, None] >= abs(a)[None, :]).sum(0)) / 1000
        print((probability <= .05).sum(), ((probability <= .05) & later).sum(),
              ((probability <= .05) & later & correct).sum())
```

### 14.5 Repeating the performance and robustness checks

**14.5.1** For each matrix size in section 12.3 draw a new `n × 120` standard normal matrix with `default_rng(22)`, subtract each row mean and divide by its Euclidean norm. Outside the preparation stage, time the row-wise sum of `z[0] * z[1:]` and the last three entries of `argpartition(abs(r), -3)`. Take 51 samples with a monotonic high-resolution clock. The local run set one OpenBLAS thread. The matrices are complete and require no missing-data work.

**14.5.2** Time 20 fresh engine invocations per baseline on F. The timed harness reused a per-method scratch directory after clearing its prior case files. Each sample included writing the specification, running the process, capturing output and parsing the adjusted table. The replay example uses a fresh temporary directory for clarity and isolation. Its timing will differ.

**14.5.3** For a stronger challenge, change the random persistence, length, lag grid, regime, selection family and missing pattern one at a time. Compare the probability of any false display, the probability of choosing the correct pair and lag, and subsequent withdrawals. Repeat the seasonal comparison on a long and stable series, on a signed series under a separate additive profile, and with an independently reviewed real calendar. These extensions remain open work.

## 15. External evidence

The references support the specific methodological and publisher claims listed below. The numerical estimates, product choices, catalogue names and simulation outcomes in this study are local analyses. Rolling publication pages can change. Section 14 fixes the values used for the calculations.

| Code | Source | Claim supported and scope |
|---|---|---|
| E01 | [Bank of Russia, methodological comments on lending and funds statistics](https://www.cbr.ru/statistics/pdko/sors/summary_methodology/) | Monthly lending volume measures loans granted in the reporting period. Outstanding and overdue debt are balances, and total outstanding debt includes the overdue portion. These distinctions govern Q01, T01–T04 and the arrears share. |
| E02 | [IMF, Monetary and Financial Statistics Manual and Compilation Guide, chapter 5](https://www.elibrary.imf.org/display/book/9781498388313/ch005.xml) | A change in financial positions can reflect transactions, revaluations and other changes in volume. This is the reason to keep issuance and changes in outstanding debt separate. |
| E03 | [US Bureau of Economic Analysis, annualised quarterly changes](https://www.bea.gov/help/faq/122) and [year-earlier comparisons](https://www.bea.gov/help/faq/167) | A quarterly rate expressed at an annual rate compounds four quarterly changes. A comparison against the same quarter a year earlier spans four actual quarters. These are separate calculations in M03 and N02. |
| E04 | [US Census Bureau, seasonal adjustment questions and answers](https://www.census.gov/data/software/x13as/seasonal-adjustment-questions-answers.html) | Seasonal movements and calendar effects have distinct interpretations. Adjustment can make neighbouring periods easier to compare. |
| E05 | [US Census Bureau, X-13ARIMA-SEATS capabilities](https://www.census.gov/data/software/x13as.About_X-13.html) | The program supports regression with ARIMA errors, X-11 adjustment and model-based SEATS signal extraction. A request specifying only X-13 leaves important decisions open. |
| E06 | [US Census Bureau, X-13ARIMA-SEATS reference manual](https://www2.census.gov/software/x-13arima-seats/x13as/unix-linux/documentation/docx13as.pdf) | The series, transform, regression, outlier, ARIMA, check, forecast, X-11 and SEATS specifications govern the controlled runs. The save tables, diagnostics, history and sliding-span facilities support separate inspection of the output and revisions. |
| E07 | [Eurostat, ESS Guidelines on Seasonal Adjustment, 2024 edition](https://ec.europa.eu/eurostat/documents/3859598/19355229/KS-GQ-24-012-EN-N.pdf) | Calendar treatment, shock modelling, aggregation order, revision policy and short histories need explicit choices. The guidance distinguishes very short series under three years and calls for more frequent review of short histories under seven years. |
| E08 | [Bank of Russia, methodology for seasonal adjustment of the consumer price index](https://www.cbr.ru/Content/Document/File/108630/meth_cpi.pdf) | The distinction between adjusting an aggregate directly and first adjusting the underlying components is relevant to section 6. The CPI-specific weighting scheme is not applied to lending. |
| E09 | [US Census Bureau, X-13ARIMA-SEATS build 62 release notes](https://www.census.gov/data/software/x13as/x13as-archive/release-notes-v11-b62.html) | Documented corrections include a change in critical values for Cochran's C test under a particular calendar-sigma option and output handling. Agreement for one saved series across builds cannot guarantee parity for every diagnostic and specification. |
| E10 | [Hyndman and Athanasopoulos, dynamic regression and estimation](https://otexts.com/fpp3/estimation.html) | Serially correlated errors and nonstationary variables can undermine ordinary regression inference. Transformations and the modelling of dependence matter for the interpretation of relationships. |
| E11 | [Yuan and Shou, a statistical test for correlations between stationary time series](https://journals.plos.org/plosbiology/article?id=10.1371/journal.pbio.3002758) | The truncated time-shift test addresses temporal dependence under specified stationarity assumptions. It illustrates why an arbitrary permutation of months is an unsuitable general null. |
| E12 | [Penn State, STAT 510, prewhitening and intervention analysis](https://online.stat.psu.edu/stat510/Lesson09) | Filtering an input series and applying the corresponding filter to the response can help interpret cross-correlations at different lags. |
| E13 | [Hyndman and Athanasopoulos, time series cross-validation](https://otexts.com/fpp3/tscv.html) | Rolling forecasting origins use earlier observations for training. The historical release and revision restrictions in this study further constrain the eligible data. |
| E14 | [SciPy, false discovery control](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.false_discovery_control.html) | The procedure distinguishes the Benjamini–Hochberg and Benjamini–Yekutieli adjustments and their dependence conditions. It assumes meaningful input probabilities. |
| E15 | [Bank of Russia, lending and funds statistics](https://cbr.ru/statistics/bank_sector/sors/) | The publisher separates lending to businesses and individuals and provides breakdowns by currency and measure. The exact numerical sample used here is printed in section 14. |
| E16 | [Bank of Russia, lending to legal entities and individual entrepreneurs, October 2026 issue](https://www.cbr.ru/statistics/bank_sector/sors/credit) | The national table reported 7,976 billion rubles in new lending, monthly growth of 4.4% and portfolio growth of 1.7%. The note specifies exclusion of exchange-rate revaluation from the growth measures. The link is a rolling issue page. |
