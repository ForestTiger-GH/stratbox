# User-defined indicators and change analysis

**RESE-020 · 30 December 2026 · Strategy Box · Economic measurement, analyst-defined methods, attribution, reproducibility and handoff**

**Recommendation for review.** Let an analyst select two series, choose **Quarter from cumulative amounts**, subtract the second region from the first and attach the resulting comparison to a sentence. Keep the definition, the particular calculation and the words it supports separately identifiable. For a one-off answer the same method can return a small explanation in memory. An analyst should be able to check the four operands before deciding whether to save anything.

An author writes that A led B by 10 billion roubles. Six hours after the first release, one corrected March figure turns that lead into a deficit of 20. Both calculations concern the same quarter. A further trap appeared in local tests. A calculation that accepted a June 29 close produced a June 30 result with a passing assessment. This research distinguishes observed behavior, mathematical conclusions and proposed product choices. It includes a controlled second-reader experiment and no observations of human users.

## Contents

1. **The sentence that changed** — Reconstruct the two releases, the correction alternatives and the forecast comparison.
2. **What the calculation commands actually accept** — Follow an observation, an expression and a statistical table through their different owners.
3. **Four ways to do the same work** — Compare a named method, a small builder, a notebook and a workbook on common inputs.
4. **An indicator a colleague can inspect** — Fill in one definition and one result, then change territory, period, unit and method.
5. **Choosing operations by economic meaning** — Specify admissible combinations, missingness, support dates and output units.
6. **Explaining a change without inventing a cause** — Separate valuation, mix, membership, growth contributions and revisions.
7. **A debt ratio with two observation dates** — Challenge the denominator, the information cutoff and the default join.
8. **From a table to a defensible quotation** — Design a path through charts, evidence and text, including a return to the original view.
9. **Direct observations, records and Universe** — Compare three actual routes, the evidence they expose and their measured cost.
10. **Saving, sharing and recalculating** — Test a second reader, lost access, equal totals and alternative reuse strategies.
11. **Independent reproduction** — Run the critical probes and distinguish the limits of each experiment.
12. **What belongs in the target model** — Assign responsibilities, state falsifiers and separate owner decisions from findings.
13. **External evidence** — Identify the exact methodological and software claims used here.

## 1. The sentence that changed

### 1.1 Four numbers are enough for the arithmetic

All dates, areas, releases and amounts in the running case are fictional. On 18 July 2026 at 09:00 a publisher supplies cumulative gross lending to firms, measured from 1 January in billions of RUB. Each figure covers its closing day. Assume an additive measure, stable boundaries, a confirmed reset and a comparable first quarter within each release. The reports use one clock, UTC+03:00. The author actually used the morning release at 11:00. A replacement appears at 15:00 at the same address.

| ID | Series | March, June at 09:00 | Q2 at 09:00 | March, June at 15:00 | Q2 at 15:00 | Revision to Q2 |
|---|---|---|---:|---|---:|---:|
| A | Area A | 100, 260 | 160 | 130, 260 | 130 | −30 |
| B | Area B | 90, 240 | 150 | 90, 240 | 150 | 0 |
| C | Area C | 40, 100 | 60 | Absent | Unknown | Unknown |
| N | Published country | 500, 1,000 | 500 | 500, 1,000 | 500 | 0 |
| G | Signed difference A minus B | Four selected closes | +10 | Four selected closes | −20 | −30 |

**1.1.1 Quick use.** Pick the two areas in order. The method expands Q2 to the March and June closes, checks their meaning, shows **160 − 150 = +10** and offers **Show inputs** and **Quote**. Opening June alone would show 260 and 240, a difference of +20. The wrong shortcut even preserves the wrong leader after the correction.

**1.1.2 Explanation.** Write `G = J_A − M_A − J_B + M_B`, where J and M denote June and March cumulative amounts. The factor table gives a reviewable correction to the note.

| ID | Operand | Old → revised | Change | Coefficient | Contribution to revision, RUB bn |
|---|---|---|---:|---:|---:|
| G1 | June A | 260 → 260 | 0 | +1 | 0 |
| G2 | March A | 100 → 130 | +30 | −1 | −30 |
| G3 | June B | 240 → 240 | 0 | −1 | 0 |
| G4 | March B | 90 → 90 | 0 | +1 | 0 |
| G5 | Reconciliation | +10 → −20 | −30 | | **−30** |

The revision of A's Q2 estimate is −18.75% of its old estimate. On the revised time series, Q1 and Q2 both equal 130. Measured quarter-on-quarter growth is zero. On the morning basis it was +60%. The change in the measured growth rate is −60 percentage points. A percentage change in the signed gap across zero would make a poor description of a reversal. Use the two signs, the change in units and the date of the revision.

### 1.2 The publisher's replacement rule changes what can be asserted

**Worked cases checked by arithmetic replay.** For a complete replacement the obligation stays A, B, C and country. The selected A–B comparison needs only A and B. The two completeness judgements can differ.

| ID | Evidence at 15:00 | A, B, C, country for Q2 | What can go into a new note |
|---|---|---|---|
| F | Complete replacement as above | 130, 150, gap in coverage, 500 | Gap A−B is −20. Three of four requested results are available. Mark C missing from this edition. |
| P | Authorized correction to A only, based on the exact morning issue. Unmentioned members survive. | 130, 150, 60, 500 | Gap −20. Four of four results. Record the parent, amended positions and inheritance rule. |
| U | Only A is supplied with two comparable closes. Replacement scope unknown. | 130, unresolved, unresolved, unresolved | A alone changed by −30 against its earlier estimate. Comparing this A to **morning B** gives −20 under that explicit mixed selection. The new cross-section remains unresolved. |
| U1 | Only March A = 130 arrives. No rule establishes the June basis. | All four current results unresolved | The March assertion changed by +30. Ask which June total and prior release it amends, whether the earlier subtotal was restated and what omission means. |
| U2 | The later material explicitly supplies complete A, B and country pairs, but says nothing about replacement scope | 130, 150, unresolved, 500 | The supplied pairs support −20 and 500. Only C needs the omission rule. |
| E | Both A closes increase by 30, all other rows retained | 160, 150, 60, 500 | Gap +10 again. Two changed inputs offset. Recheck the explanation and preserve the new basis. |

A correction identifying March alone can suffice under P **if** its instructions explicitly make June 260 comparable with the new March, or provide equivalent evidence. Without that assurance the arithmetic is a what-if. In F the new issue covers six of eight expected closes. The old three-region subtotal of 370 and the new two-region subtotal of 280 differ by −90. On common support A+B moved from 310 to 280. Another −60 reflects C leaving the observed set. C's economic change is unknown. The two- and three-region totals cannot replace the national figure. A repeated national 500 still needs a check of both closes, coverage, definition, authority and permitted use.

**1.2.1 Controls.** Changing only June A from 260 to 270 gives A = 170 and G = +20. Then changing March to 110 restores A = 160 and G = +10. An identity based only on the displayed result loses both edited inputs. A formula watching only June misses G2 altogether.

### 1.3 What survives the next workbook

Record which calculation the author actually opened or cited. Publication before 11:00 alone cannot prove use. Keep the exact sentence and its location in the issued note, the selected result and display, the authoring or issuance event and time, and the supporting selection described in section 4. Distinguish publication, authorized availability, capture, selection and use. A fixed reference to retained bytes or selected evidence can be sufficient. A moving address, a digest without recoverable material or a list of eligible releases cannot independently reconstruct what was on screen. An unrecorded human observation remains unprovable after the fact.

The issued forecast for A stays at 150. Under **forecast minus actual**, scoring against first and revised actuals yields −10 and +20. The author made no edit. Its absolute error against these targets changed from 10 to 20. Keep evaluation time, information set and verification rule. The forecast can still be opened when neither actual is accessible.

| ID | Sentence for the note | Evidential status |
|---|---|---|
| Q1 | “The revised release puts B ahead of A by RUB 20 billion in Q2. The entire RUB 30 billion reversal comes from A's higher March base.” | Established under F or P with comparable closes. |
| Q2 | “Some activity may have been reassigned to the first quarter.” | Hypothesis. Seek a publisher explanation or dated transaction evidence. |
| Q3 | “The revised series shows a RUB 30 billion decline from Q1 to Q2 in A.” | Contradicted by 130 and 130. |

## 2. What the calculation commands actually accept

### 2.1 Baseline and evidence levels

**Inspection and local execution.** The tested Stratbox revision was `fed99a5d58cae1bd4c2f37b9d6d361fc13369350`, reporting `26.1229.1437`. Windows `0.2.1` at `4348d8f3e23bd2c2787feda81d4edade282a8b6a` requires core `26.1221.2053` with HTTP, dataframe and Excel extras. Separate processes actually imported that core from `0a0a2221beb101f61cd0d88dd2c71c8e427d636d` and the newer core from the study revision. The latter is a deliberate mixed-source probe.

With each import the headless Windows operation registry exposed three analytical operations and diagnostics. The eight underlying analytical tasks included a regional workbook task. Neither enumerated route offered a general indicator editor. This checks two registries on Linux only. It establishes no Windows installation, Qt interaction, AppDock launch or absence of all other ways to run Python.

**Evidence labels.** “Run” below means local execution of the identified implementation. “Prototype” means a separate temporary experiment. Worked examples establish implications of stated assumptions. Mock screens and recommendations have no implementation or adoption claim. Prior research is used for hypotheses and compatibility. The quarterly increment specification describes a target promise. Short row codes refer to their local table or subsection. A passing calculation is insufficient evidence of conformity to that promise.

### 2.2 Declaration, binding and execution are separate gates

`FormulaSpec` holds an expression, an operand-name to metric mapping, output metric and unit, grouping axes and a semantic profile. Its default grouping is period, subject and perimeter. The standard `command.calculate.formula` contract accepts a dataset port and declares either a derived dataset or statistical table as output. The parameters include format, issue, source, member and use. Expression entry is outside that parameter list. A calculation target can supply settings or select a different method entirely.

| ID | Actual probe on the public command | Result | Interpretation |
|---|---|---|---|
| D1 | SourceDataset with no target or formula settings | Failed, `internal.error` | The empty route gave no useful authoring guidance. Do not rely on this diagnostic as a contract. |
| D2 | Same input with inline `expression` parameter | `parameter.unknown` | The expression belongs to configured work. |
| D3 | Scientific `x-y` on a temporary registered calculation with matching same-period total 260 and part 100 | SourceDataset, DerivedDataset and IntegratedDataset each returned a DerivedDataset with 160, 3/3 | DerivedDataset and IntegratedDataset both extend SourceDataset. This is a same-period residual. |
| D4 | Same generic binding on valid native, enriched, aligned and derived StatisticalTable fixtures | 4/4 refused with `formula.expression_not_admitted` | The generic adapter guards the whole table class before expression evaluation. |
| D5 | The D4 native credit table through `cbr.corporate_lending.debt_apk` with member `lpk` and use `regional` | Derived statistical table `lpk.debt.rub`, both results 50 | A bound interpretation can recognize native components, parentage and permitted use. |
| D6 | `command.calculate.flow` on comparable YTD observations 100 and 260 | Q2 = 160 with April–June interval and period-flow basis | A separate time operation changes the meaning. |

**Critical distinction.** D3 preserved the January–June interval and YTD basis. D6 returned April–June. Presenting D3 as D6 because the amounts happen to agree would be a silent economic error. Changing the metric caption cannot repair it. A native table can also encode a nested total, suppressed members, a source-specific coordinate or a proof for selected properties. Converting its rows to dictionaries and discarding those obligations would defeat the reason for D4.

**Recommendation.** Keep the guard. Permit three routes in the builder. Use an admitted domain method directly when available. Otherwise allow a reviewed projection of selected properties to observations with the original keys, loss report, proof scope and restrictions. For unsupported sources offer visual inspection or an explicitly provisional notebook calculation. An aligned date or translated caption alone cannot authorize an additive relation. If projection loses the control that establishes a result, stop that use and explain which domain rule is missing.

### 2.3 Where a mathematically ordinary expression stops

**Run on the shared mechanisms.** The formula evaluator parses names, numeric literals, unary signs and the four ordinary arithmetic operations. It checks unique operands within groups, a separate semantic grain, equality of input units and scales with a matching requested unit, applicability, and output dimensions. A scientific profile requires pass or conditional applicability. An unqualified profile can carry uncertainty. A numerical profile still encounters structural checks. None of these profiles makes an arbitrary economic identity true.

| ID | Single variation on D3 | Observed outcome | Consequence for authoring |
|---|---|---|---|
| X1 | Put one operand in March and one in June, or omit one operand in a represented region | `formula.operand_missing` | Expand times explicitly before arithmetic. |
| X2 | Duplicate the component | `formula.duplicate_operand` | Ask for the missing key or aggregation rule. |
| X3 | Change currency alone, scale alone, methodology alone | `formula.semantic_mismatch`, `formula.incompatible_unit`, `calculation.semantic_mismatch` respectively | A coarse grouping key grants no conversion. |
| X4 | Remove one methodology identity | Scientific refusal, `calculation.applicability_unproven`. Unqualified result 160 with unknown applicability and assessment. | Show what remains unknown at the point of use. |
| X5 | Add a metric unrelated to the expression | Still 160 | A wholly absent expected group requires an independent roster. |
| X6 | Supply otherwise matching rows with different extra `edition` labels | 160, pass | Ad hoc labels provide no verified constraint on allowed combinations. This test supplied one dataset. Verification of separate releases belongs to selection. |
| X7 | Divide two RUB amounts and request `ratio`, then request RUB | `formula.incompatible_unit`, then `formula.output_dimension_mismatch` | Use a ratio operation with explicit roles. |
| X8 | Subtract two rates labeled `percent` and request `percent` | `formula.output_dimension_mismatch` | Define a rate spread with output in percentage points. |
| X9 | Divide by zero in the expression with RUB output, then in the separate ratio mechanism | Expression refused with `formula.zero_denominator`. The ratio row had no value and status `undefined` with applicability pass and dataset assessment complete. | A complete set of operands can yield an undefined answer. Inspect row state. |
| X10 | Call `abs(x-y)` | `formula.expression_not_admitted` | Offer reviewed functions by purpose. |

**2.3.1 A precision boundary before decimal arithmetic.** With y = 100, `y * 0.123456789012345678901` yielded `12.34567890123456800`. Using `y * 123456789012345678901 / 1000000000000000000000` gave `12.3456789012345678901`. The difference is 0.0000000000000001099. The expression tree already contains a floating literal when the evaluator takes its string form. The subsequent decimal context starts at 80 significant digits and can expand with input size. It cannot recover digits lost in parsing. Preserve the decimal token or exact coefficient as entered, bind its scale, reject nonfinite values and test equality before display rounding.

### 2.4 An inadequate close can pass a scientific calculation

**New run.** With the same reviewed dimensions, hold the January start, first amount 100 and second amount 260 fixed. Enumerate March days 1–31 and June days 1–30. An independent calendar check admits exactly 31 March and 30 June for full Q2. The other 929 pairs lack the required opening or closing boundary.

| ID | Local route | Valid pair returned 160 | Invalid pairs represented as complete Q2 | Invalid pairs rejected |
|---|---|---:|---:|---:|
| T1 | `calculate_flow`, quarterly, YTD, scientific profile, complete synthetic dataset | 1/1 | **929/929** | 0/929 |
| T2 | `convert_series`, quarterly source labels with actual ISO dates, `flow_ytd` and `difference` | 1/1 | 0/929 | **929/929** |

T1 checks the end month, step, start and economic comparability, then constructs calendar endpoints. T2 checks the supplied day against the actual month end. On 29 June both the public generic flow command and the named fiscal flow command also produced 160 through 30 June with applicability pass. Those two command calls corroborate one invalid pair. The grid exercised the mechanisms, without a publisher parser. It measures the behavior of constructed inputs, with no estimate of occurrence in published data.

Further T1 controls rejected a stock, missing comparator, changed method, changed reference, withheld close and shifted origin. A close of 99 after 100 returned −1. That is valid arithmetic for a signed cumulative balance. A gross nonnegative measure requires an additional policy. Even T2 cannot establish that the last day was fully covered or that March agrees with the subtotal embedded in June. A month label such as `2026-06` already presupposes a close.

**Proposed first check.** Validate the native boundaries, coverage of the entire day, sign convention, reset and evidence for the earlier subtotal before constructing a period label. A truncated 29 June amount could answer a separately requested through-date question. Preserve the actual end and require a new comparison window. Neither relabeling it nor suppressing the explanation is defensible.

## 3. Four ways to do the same work

### 3.1 Start with one region and one period

Use a synthetic fiscal revenue series for a comparison with a real named method. The problem is to recover Q2 from cumulative March and June values, then rerun after a revision. The same arithmetic applies to the lending case once its own assumptions are established. A fiscal method has no authority over a lending series.

| ID | Route and status | First 100, 260 → revised 130, 260 | Work the person supplies | When it wins |
|---|---|---|---|---|
| R1 | Named `minfin.budget.period_flows` via SDK, executed | 160 → 130. June 270 with March 100 gave 170. | Choose the valid target and supply the typed observations. Inspect actual bounds separately. | Repeated work on its supported scope, especially with specialized evidence. |
| R2 | Builder prototype with two selected roles and calendar checks | A = 160 → 130 by the same subtraction, B = 150, gap +10 → −20 | Select measure, ordered roles and Q2. Inspect the resolved closes. Define the signed comparison once. | Repeated comparisons that reuse reviewed operations and change parameters. |
| R3 | Jupyter in-process kernels, executed | A = 160 → 130, gap +10 → −20, repeat with offsetting correction +10 | Supply the tight input pairs and the method. Save the input selection and cell if recovery matters. | Exploration, new sensitivities and diagnostics beyond the menu. |
| R4 | XLSX authoring and independent readback, executed | Row calculations were 160 → 130. The revised gap cache deliberately retained +10 while fresh arithmetic gave −20. | Bind headings and dates, enter formulas, preserve the workbook, check recalculation and labels. | Small shared tables whose users already understand the model. |

**3.1.1 Short path today.** For a person who has already established the assumptions, this actual notebook cell is enough to get the comparison. The strings encode the evidence the caller is assuming. The cell validates calendar placement through a core mechanism. It does not retrieve the data, verify publication authority, bind the subject labels or certify provenance.

```python
from stratbox.shared.data.period_conversion import PeriodConversion, convert_series
from stratbox.shared.data.timeseries import TimeSeries


def q2(pair):
    t = TimeSeries({}, ("2026-03-31", "2026-06-30"), pair, "RUB_bn", "quarterly", "flow_ytd")
    return convert_series(t, PeriodConversion("quarterly", "difference"))[0].values[-1]


def gap(a, b):
    return q2(a) - q2(b)


print(gap((100, 260), (90, 240)), gap((130, 260), (90, 240)))
```

Run the cell in a clean kernel and evaluate `q2((None, 260))` and `gap((130, 290), (90, 240))`. Two separate processes each running an in-process Jupyter kernel produced +10, −20, a missing Q2 for the incomplete pair, and +10 for the offset. The demonstration uses Python-level modules from the specified checkout. A proposed public convenience call should take explicit operands and return an explanation without obliging the user to register a domain or open a persistent space.

### 3.2 Workbook controls solve different problems

**Run.** Create three small workbooks. Use A for area, B for March, C for June and `=C2-B2` and `=C3-B3` for Q2. Put `=D2-D3` in E2. Specify the cached E2 value when writing. Read each workbook once with formulas and once with cached values. Recalculate independently from the raw cells, once by position and once by area key.

| ID | Rows in order | E2 cache | Positional arithmetic | A minus B by key |
|---|---|---:|---:|---:|
| W1 | A 100,260 then B 90,240 | +10 | +10 | +10 |
| W2 | A 130,260 then B 90,240 | +10 | −20 | −20 |
| W3 | B 90,240 then A 130,260 | +20 | +20 | −20 |

One cache was deliberately stale. In W3 recalculation by position would still produce the wrong answer for the named comparison. A better workbook uses a keyed table with unique member counts, explicit date headers, numeric presence tests, matched scales, locked support ranges, visible provenance and a fixed copy. A simple `IF(COUNT(B2:C2)=2,C2-B2,NA())` guards numeric presence alone. For weighted rates check matched numeric rows and a positive weight total before `SUMPRODUCT` [S2]. No installed Excel engine or interactive recalculation was used [S3, S4].

### 3.3 The smallest improvement and the cases it misses

**Prototype, fixed test population.** Start with two rows already containing the two closes. Compare (i) positional subtraction, (ii) selection by exact area and one match per role, and (iii) the same selection plus a fixed list of required semantic facts and exact scale conversion. Success means the right signed value or a refusal on an inadmissible pair. All cases are equally weighted challenge cases, deliberately skewed toward errors.

| ID | Selection strategy | Correct decisions | Correct values on 4 eligible cases | Unsound values on 14 ineligible cases |
|---|---|---:|---:|---:|
| B1 | First two rows | 2/18 | 2/4 | 14/14 |
| B2 | Unique named roles | 5/18 | 3/4 | 12/14 |
| B3 | Named roles with the stated checks | 18/18 | 4/4 | 0/14 |

The four eligible cases were unchanged, reversed order, an unrelated C appended and A re-expressed in millions. Replacing B with C gave +100 by position. Duplicating A before B gave 0. Both were silent membership errors in B1, 2/2, and both were refused by B2 and B3, 0/2 silent. A scale change alone produced +159,850 in B1 and B2. Section 11 specifies the remaining cases. B3 embodies the tested conditions and needs independent extension tests before reuse. These counts compare rules that could be implemented in any client, including Excel.

**3.3.1 Count the work fairly.** In a scripted transfer protocol one manual transformation is one separately authored mapping, formula range, conversion or changed rule. Selecting an existing option, refreshing or reading a result is counted separately from transformations. Assume clean, labeled rows already available, no extraction or publisher interpretation cost.

| ID | Protocol for the A−B note | Initial transformations | Same shape next release | Extra when raw A changes scale |
|---|---|---:|---:|---:|
| H1 | Positional sheet, fill the Q2 range and enter the signed gap | 2 | 0 if formulas survive | 1 manual conversion to recover correctness |
| H2 | Keyed sheet, additionally define a role lookup and a uniqueness check | 4 | 0 | 1 unless a scale rule was also authored |
| H3 | Builder with established quarter template and converted units | 1 signed comparison | 0 | 0 for an attested multiplier |
| H4 | Notebook, author the pair selection, quarter function and comparison | 3 | 0 with a stable adapter | 1 for the bare cell above |

A ready single-series method takes zero new formula transformations. A two-series question adds the comparison. The builder moves effort into the reviewed method library. It still needs a first selection, validation of substitutions and explicit acceptance of a changed scope. These are counts from the prescribed operations, without measured human effort. For one known pair a checked worksheet or direct cell may cost less than preparing a reusable source mapping.

## 4. An indicator a colleague can inspect

### 4.1 Filled definition and result

**Proposed indicator card.** The analyst creates a personal definition called **Quarterly lending lead**. Its meaning is the signed difference in gross new lending between two chosen areas over one calendar quarter. A public caption can change independently of its meaning. The definition below is concrete enough to calculate by hand. Identifiers are fictional local keys.

| ID | Field | Filled value |
|---|---|---|
| I1 | Definition and responsibility | `lead-firms`, immutable method revision `L1`, personal author role, draft for comparison, no team endorsement |
| I2 | Parameters | Year 2026, Q2, ordered roles primary A and comparator B. Reject identical roles for a peer comparison. |
| I3 | Input semantics | `issued.gross.firms`, monetary flow, companies, all included instruments, one agreed classification `zones-26`, original boundaries, all-currency total reported in RUB |
| I4 | Support | Cumulative Gregorian year since the evidenced 1 January reset. Exact closes 31 March and 30 June inclusive. An earlier subtotal attestation for each area is required. |
| I5 | Selection | One coherent effective issue per comparison, accepted and available by the specified cutoff. Preserve amendments and inherited positions. Refuse ambiguous candidates. No implicit “latest” in replay. |
| I6 | Matching | Exactly one reported numeric amount per role and close. Common definition, method, territory regime and perimeter. Region is deliberately different **between** roles. Compare within each region first. |
| I7 | Transformation | Convert each amount exactly to RUB. Compute Q2 for each role under the nonnegative rule. Return primary Q2 minus comparator Q2, a signed contrast in RUB. |
| I8 | Missingness and precision | No fill, no truncation and no sign repair. Unknown earlier basis blocks a quarterly conclusion. Preserve input precision and bounds. Display RUB billions to one decimal, ties to even. Decide signs on unrounded evidence. |
| I9 | Intended use | An analytical note and optional actual reference. No country aggregation, approval, external distribution or causal interpretation implied. |
| I10 | Verification | Base +10, reverse roles −10, amended −20, compensation +10, missing March unavailable. A missing C blocks a complete regional table only. |

| ID | Calculation record for the 11:00 quotation | Retained evidence |
|---|---|---|
| O1 | `run-am` applied `L1` to A and B. Requested at 11:00 on 18 July. | Fixed selection `am`. Illustrative publication 09:00, capture 09:04, authorized availability 09:10, selected 10:58. Preserve these as separate assertions. |
| O2 | Four coordinates in `am`, with explicit dates in I4 | `A/mar` 100, `A/jun` 260, `B/mar` 90, `B/jun` 240. All reported, multiplier 10⁹ RUB, exact in the fixture, full coverage, unchanged earlier subtotal per area, method `m`. |
| O3 | Arithmetic and checks | A = 160, B = 150, G = +10 billion. All four operands present. Qualification limited to this selection. Store exact converted amounts and the two subtraction steps. |
| O4 | Display, claim and use | `note-am`, paragraph 2, “In Q2, A led B by RUB 10 billion.” Predicate `G > 0` plus displayed magnitude, unit and order of roles. Preserve the exact text, display rule, cited result and the event that connects them. |
| O5 | What a reader can obtain | An allowed selected extract plus recoverable, content-checked originals under separate rights when available. Preserve identity, coordinate, access scope and verification result for each. |
| O6 | Successor | `run-pm` replaces the current analytical basis when accepted. G = −20. Mark the current quotation for review and keep `note-am` intact. |

A small personal answer can carry I2–I8 and O2–O3 directly. Retention and reliance require more. A method identifier is sufficient only if its exact meaning remains recoverable. A digest binds content but cannot recover a vanished input or prove publisher authenticity. A script digest alone cannot supply its data, execution conditions or authorization.

### 4.2 Reuse the intention and expose the changes

| ID | User action | Numerical or procedural result | Required confirmation |
|---|---|---|---|
| P1 | Repeat the original | +10 on `am`, even after 15:00 | No reselection. Check present permission to reopen. If lost, report the surviving evidence level. |
| P2 | Compare A with C on the morning edition | 160 − 60 = +100. Under F the comparison is unavailable. | Show the changed role, coverage and geographic binding. Keep B in the original definition instance. |
| P3 | Move to Q3, new issue with A 260 → 400, B 240 → 405 | July–September = 140 and 165. Gap −25. | Re-expand supports to June and September, validate both inside the new issue and update the quotation separately. |
| P4 | Re-express A's March and June as 100,000 and 260,000 million RUB | Exact gap still RUB 10,000,000,000. | Verified scale conversion can be automatic. Preserve physical units and display rounding. A different currency requires a conversion method. |
| P5 | Change from absolute gap to relative premium over B | 100 × 10/150 = 6⅔% on `am`. Revised premium −13⅓%. | New output unit, denominator and sign rule. Create another method and ask before replacing the old claim. |
| P6 | Change to a new industry classification with identical totals | No comparable movement until a dated mapping or a matched overlap exists. | Preview splits, exclusions and assumptions. Reconfirm the question when the population changes. |
| P7 | Switch from local input to a Universe pin | Equivalent **if** the exact selected measurements, allowed substitutions, proof and rights agree. | A different location can be transparent. A different occurrence or weaker proof must be visible. |

A change in measurement method with the same algebra can matter more than a rewritten expression. Store a method revision, input binding, computation result and displayed assertion independently. Validate any simplification against the **defined domain**, including missing rows. For example, cancelling March in `(June − March) + March` can justify an annual or half-year total on its own evidence. It cannot certify the intermediate quarter the note discusses. Even `0 × withheld` cannot authorize disclosure or a claim that the source was checked.

### 4.3 Who may change the rule

| ID | Authority | Editable object | Admission and downstream effect |
|---|---|---|---|
| A1 | Individual analyst | Clone a private method, edit a formula or assumption, run a preview | Keep the old calculation accessible. The fork gets its own inputs and status. No silent update to team products. |
| A2 | Team method custodian with an independent reviewer | Publish a named method for a defined use | Compare old and candidate results on frozen fixtures and real authorized overlap. Show eligibility, precision, explanation and output changes. Record who accepted which revision for which uses. |
| A3 | Domain method owner | Establish interpretation, restrictions and proofs specific to a publication or family | Require controls for exceptional rows, classifications, approved mappings, precision and method changes. Bind the eligible implementation and test its failure cases. |
| A4 | Report or forecast editor | Accept a result or wording for one output | An accepted method does not automatically approve a new observation, an edited sentence or a new forecast. |

On save, resolve method dependencies to fixed revisions. Reject cycles and unresolved names. For a successor list direct and transitive dependents, including selection rules, comparison sets, charts and registered quotations. A pinned dependent retains its original. A follower can obtain a candidate under its update policy. Replacement needs the relevant authority. A local fork may compare L1 and a new assumption side by side without granting permission to publish either.

## 5. Choosing operations by economic meaning

### 5.1 A join is an economic decision

**Proposed obligations.** Start with the requested output grain and expected positions. Expand the roles needed to answer it. A relation may require different dates, territories or units. A list of columns common to two tables cannot specify those exceptions.

| ID | Check before arithmetic | Failure example and useful response |
|---|---|---|
| J1 | Bind the concept, quantity kind, measurement basis, currency, unit definition, multiplier and decimal evidence | An amount, loan count and outstanding balance share a caption. Ask for the role. Scaling from millions is exact. FX translation requires a valuation date, direction, rate and convention. |
| J2 | Bind subject namespace, territorial edition, population, category, coverage and classification effective dates | A code survives a split. Require a reviewed crosswalk or show a break. Exclude overlapping parent and child totals. |
| J3 | Distinguish instant, interval, frequency, comparison basis, actual coverage and displayed date | A 1 January count displayed at December close stays a January observation. Never silently turn it into the annual mean. |
| J4 | Resolve release succession, observations available at the cutoff, permissions and allowed combinations | A correction came after the forecast decision. Offer a separate retrospective comparison. Two sources can have distinct release dates under one declared policy. |
| J5 | Check cardinality per operand, including missing members and duplicates, before joining | Two balances of 60 and 40 joined to two copies of one denominator can duplicate a total. A count of two cannot distinguish A,B from A,A. |
| J6 | Preserve states for unknown, pending, withheld, disputed, not applicable, missing, zero, reconstructed and undefined | A missing denominator, an observed zero and a withheld cell require different explanations. Suppress values and indirect disclosures where restricted. |
| J7 | Check output kind, sign, proof, numerical limits and precision against the intended use | An arithmetic pass can coexist with an undefined row, incomplete population or unresolved authority. Return a specific limitation. |

Use an expected-key left join for an ordinary comparison, a full union with presence indicators to analyze membership, and a matched intersection only for an explicitly common cohort with exclusions visible. Permit many-to-one joins for a documented reusable denominator. Apply it once at the intended grain. Recompute the aggregate from compatible totals. A many-to-many relation needs a dated allocation with conservation checks or a separate method. A nearest-date join without direction and tolerance can import the future. An as-of join also needs an availability cutoff, tie rule, staleness limit and permission for that lag.

### 5.2 A compact library of economic operations

| ID | Question and operation | Evidence and output | Discriminating example |
|---|---|---|---|
| M1 | Change since previous period or year ago, `100 × (x_t / x_b − 1)` | Match exact calendar lag and comparable windows. Require a positive meaningful base for the ordinary growth label. | January 100 and March 110 cannot establish March month-on-month growth. With prior March 88, year-on-year growth is 25%. |
| M2 | Change since year start | Compare a stock with previous year-end, or return the cumulative flow from its own reset. | Year-end balance 80 to June 100 is +20 or +25%. June YTD issuance 260 is neither of those. |
| M3 | Rolling amount | Sum complete disjoint period flows. For YTD across a reset, use exact split windows. | Prior June 210, December 500, current June 260 yield 550 over twelve months if the two parts share a basis. |
| M4 | Share | Prove numerator containment and a positive denominator for the same population. Multiply by 100. | 30 of 120 is 25%. Two overlapping groups of 30 and 45 do not establish a union of 75. |
| M5 | Weighted rate | Match exposure or business-volume weights to each rate and window. For nonnegative weights require positive total and known membership. | An increase from 4.6% to 8.4% equals +3.8 percentage points or +380 basis points. Relative growth is about 82.61%. |
| M6 | Contribution to growth | Divide each comparable component change by the **old total**, then multiply by 100. | +6 and −2 percentage points sum to 4% growth. Shares of the net change answer a different question. |
| M7 | Per-person amount | Divide the correctly scaled amount by the stipulated population. Retain both native dates and sets of subjects. | June debt per January resident is a labeled benchmark. It cannot establish mean debt per borrower. |
| M8 | Real change | Under a matching price relative P and nominal relative V, compute `100 × (V/P − 1)`. | Value 100 → 112 with prices 100 → 105 gives +6⅔%, versus the 7 point difference of rates. |
| M9 | Index linking | Chain successive relatives for the same conceptual series when links apply. Divide levels on one fixed base. Require appropriate weights for aggregate indices. | Successive 102, 99 and 103 give +4.0094%. On one fixed base the first-to-last change is about +0.9804%. |

**5.2.1 Practical limits.** A balance change can be signed even when percentage growth is inadmissible. Mark a zero base as undefined. For a negative base or sign reversal offer a signed difference unless the domain specifies an interpretable alternative. Match seasonal adjustment, calendars, benchmark revisions, price coverage and currency treatment. Do not equate chained quantities with additive nominal components. A single price index cannot justify all component contributions. An average of group rates needs weights representing the correct business concept [S5].

**5.2.2 Precision belongs in the wording.** If the four independent reported closes in G are rounded to the nearest billion, each underlying amount is within 0.5 of the report. By adding the four half-steps, the gap enclosure is [8,12] in the morning and [−22,−18] later. Both signs survive. With nearest tens the morning enclosure becomes [−10,30]. The statement that A led is then unsupported for the underlying amounts. If the identical June and B observations are genuinely shared across calculations, cancel their errors in the revision. If reissued with independent rounding, identical printed digits do not warrant cancellation. Unknown precision supplies a nominal difference with an unknown bound.

### 5.3 Two checks against actual workbook behavior

**Run, regional.** Select `credit.corp.issued.total` and `credit.corp.debt.total` from the quarterly regional catalogue. Apply the actual aggregation rule and its independent workbook control to synthetic end-of-month April, May and June cells in common display units.

| ID | April, May, June | Issuance over Q2 | Debt at Q2 end |
|---|---|---:|---:|
| V1 | 40, 50, 70 | 160 | 70 |
| V2 | 40, absent, 70 | Unavailable, May missing | 70 |
| V3 | 40, 0, 70 | 110 | 70 |

The two implementations agreed in 6/6 decisions. The regional issuance rule sums **monthly flows**. The principal example uses two **YTD closes**. Both routes can give 160. Requiring all three months for a valid pair of cumulative endpoints would reject useful evidence. Applying `sum` to the March and June cumulative reports would give 360.

**Run, macro.** The economic workbook cascade resolves the regional ledger first and passes snapshot, audit and evidence to the national projection. In a separate national-renderer test, the three supplied monthly retail amounts 4,912.1, 4,844.4 and 5,591.4 summed to 15,347.9. Over three runs the explicitly reported Q1 amount read from AD20 was 15,347.7, 15,347.8 and 15,347.9. Discrepancies were −0.2, −0.1 and 0. All three have the same nearest-integer display, 15,348. The renderer preserved the independent quarter. A matched display under this format proves little about a revision.

If all four reports were rounded to the nearest tenth, the conservative discrepancy bound from rounding alone would be ±0.2. At the endpoint the tie convention matters. Treat a discrepancy as a reconciliation question. Establish common coverage, method and reporting precision before inferring an error. A national tab derived from a regional ledger is also a dependent view. It is unsuitable as the only independent check on that same ledger.

## 6. Explaining a change without inventing a cause

### 6.1 Identify which comparison the analyst means

**Proposed first question in “Explain”.** Are we comparing dates, releases for the same date, populations, methods, scenarios or displayed versions? Show the two selected states before naming a factor. A mathematical attribution reconciles an outcome under a stated comparison rule. It alone establishes no behavioral cause.

Consider an initial report of 100 at date 0 and a later report of 115 at date 1. In the later vintage, date 0 under the old method equals 102. Date 1 under that same method equals 112 and under the new method equals 115. With matched populations the observed change decomposes as follows.

| ID | Transition | Amount | Evidence needed |
|---|---|---:|---|
| D1 | Original to revised date 0 under the old method | +2 | Both publication occurrences for date 0 |
| D2 | Date 0 to date 1 under the old method in the later vintage | +10 | Comparable measurements on a common basis |
| D3 | Old to new method for date 1 in the later vintage | +3 | An actual overlap or approved dual calculation |
| D4 | Reconciled difference | +15 | Same units and linked intermediate values |

If the date 1 overlap under the old method is only bounded by [108,114], the comparable movement lies in [6,12] and the method effect in [1,7]. They sum to 13, so +12 and +7 are impossible together. Without the overlap or a justified bound, show a joint +13. A further path starting with the method switch needs date 0 recomputed under the new method. A label change alone provides no such observation.

### 6.2 Foreign exchange and gross lending

**Worked identity with checked witnesses.** A portfolio moves from 100 to 112. Known exchange-rate revaluation contributes +5 in the reporting unit. The residual is +7. The accounting identity allows transactions, valuation changes and other volume changes [S1]. For this simplified example write `12 = advances − repayments − write-offs + FX + other`. The bookkeeping convention must allocate write-offs and other changes once.

| ID | Advances | Repayments | Write-offs | FX | Other | Closing balance |
|---|---:|---:|---:|---:|---:|---:|
| FX1 | 7 | 0 | 0 | 5 | 0 | 112 |
| FX2 | 14 | 7 | 0 | 5 | 0 | 112 |
| FX3 | 97 | 90 | 0 | 5 | 0 | 112 |
| FX4 | 20 | 10 | 3 | 5 | 0 | 112 |

With only nonnegative advances and repayments and all other terms except FX fixed at zero, `(7+t, t)` works for every nonnegative t. There is no finite upper bound for advances. If FX itself lies in [3,7], the residual lies in [5,9]. Neither result identifies gross activity. A model translating foreign-currency quantities at two exchange rates must also address the cross-term `Δquantity × Δrate` and the dates of transactions. An observed valuation adjustment and a model estimate deserve distinct labels.

| ID | Note wording | Status |
|---|---|---|
| FX5 | “The balance rose by 12, including 5 of exchange revaluation. Seven remains after that adjustment.” | Established. |
| FX6 | “New lending may have outpaced repayments.” | Plausible. Obtain the transaction and other-change accounts. |
| FX7 | “Exchange revaluation accounts for the full increase.” | Contradicted. The stronger inference that gross advances must equal seven is also defeated by FX2. |

### 6.3 A rising average while both rates fall

**Worked calculation and exact enumeration.** Use percentage units for rates and shares summing to one for weights. Groups are mutually exclusive and exhaustive, covering the same type of funding on both dates. Let `R(w,r) = Σ wᵢrᵢ`. The initial weights are (0.9,0.1) and rates (4,10). Final weights are (0.1,0.9). Cross the two sets of weights with the two sets of rates.

| ID | Final rates | Old weights, old rates | Old weights, new rates | New weights, old rates | New weights, new rates | Change, pp |
|---|---|---:|---:|---:|---:|---:|
| R1 | 3%, 9% | 4.6% | 3.6% | 9.4% | 8.4% | +3.8 |
| R2 | 3%, 8% | 4.6% | 3.5% | 9.4% | 7.5% | +2.9 |

**Decomposition.** Relative to the starting point the terms are `P = Σ w₀ Δr`, `W = Σ r₀ Δw` and `I = Σ Δw Δr`. Multiplying out the final average gives `ΔR = P + W + I`. Changing rates first assigns I to mix. Changing weights first assigns I to rates. A symmetric descriptive allocation averages those two paths. It equals the change in rates evaluated at average weights plus the change in weights evaluated at average rates. This follows by distributing half of I to each term.

| ID | Case and convention | Within-group rates, pp | Mix, pp | Explicit interaction left, pp | Total, pp |
|---|---|---:|---:|---:|---:|
| R3 | R1, either order | −1.0 | +4.8 | 0 | +3.8 |
| R4 | R2, both measured at initial values | −1.1 | +4.8 | −0.8 | +2.9 |
| R5 | R2, change rates first | −1.1 | +4.0 | 0 | +2.9 |
| R6 | R2, change mix first | −1.9 | +4.8 | 0 | +2.9 |
| R7 | R2, symmetric | −1.5 | +4.4 | 0 | +2.9 |

Use R5 to answer what repricing alone would have done to the initial book. Use R6 to answer what changed rates were worth on the final book. For a descriptive two-factor chart with no preferred order, offer R7 and expose the other paths. Keep R4 available when the interaction itself matters. Never stack R7 and a separate −0.8. For three or more interacting factors require an explicit admissible path or a declared averaging rule over valid paths. Some cross-combinations are economically impossible. Do not populate them merely to fill a chart.

**Prototype check.** Enumerate four group rates independently from {3,4,8,9,10} and each period's first-group share from 0.1 to 0.9 in tenths. In 50,625/50,625 exact rational cases both orders and the symmetric formulas reconciled with direct aggregation. Interaction was nonzero in 40,320 cases. In 142 cases both rates strictly fell while the mean strictly rose. These counts describe the grid only.

| ID | Note wording | Status |
|---|---|---|
| R8 | “The average rose 3.8 percentage points. At unchanged mix, group rates reduced it by one point. The shift in weights added 4.8 points.” | Established for R1. |
| R9 | “Customers may have shifted toward longer maturities.” | Hypothesis. Group definitions, volumes and customer movements are needed. |
| R10 | “Both groups became more expensive.” | Contradicted by the two reported rate declines. |

### 6.4 Entrants and exits can defeat an apparently exact allocation

Keep the initial groups and add a third at the final date. Final weights are (0.08,0.72,0.20) and rates (3,9,6). The new aggregate is 7.92%. The two continuing groups, normalized to their own total, still give 8.4%. A transparent path first measures +3.8 points on that continuing set and then −0.48 from including the entrant at its final weight. Total change equals +3.32 points. For exits, first compare the old full set with its continuing subset at old weights. Then compare continuing groups, then admit entrants. Report each denominator. Empty common support defeats the middle step.

The entrant had zero initial weight. Its unobserved initial rate z can take any value without changing the old aggregate. If a separate assumption bounds z between 4 and 10, the symmetric within-rate effect is `−0.3 − 0.1z`, between −1.3 and −0.7 points. The symmetric mix effect is between +4.02 and +4.62. The two endpoint pairs were checked by exact arithmetic. Each sums to 3.32. A point allocation here would assert more than the observations establish. Prefer the explicit continuing-set path when no counterfactual is justified. Never silently enter zero for an unavailable rate.

### 6.5 Contributions to growth and shares of a net increase

**Worked calculation.** For an additive partition with positive old total T, divide each component difference by T. For a share of the net change divide by the sum of those differences instead.

| ID | Segment | Old | New | Own growth | Contribution to total growth | Share of net change |
|---|---|---:|---:|---:|---:|---:|
| C1 | First | 60 | 66 | +10% | +6 pp | +150% |
| C2 | Second | 40 | 38 | −5% | −2 pp | −50% |
| C3 | Total | 100 | 104 | +4% | +4 pp | 100% |

The equivalent check is `0.6 × 10% + 0.4 × (−5%) = 4%`. A new component with zero starting value still has an amount contribution if its membership is established, although its own growth rate is undefined. With final amounts 66 and 34, the two contributions are +6 and −6 points. The net increase is zero. No net shares exist. Near zero those shares are unstable.

**Prototype check.** Vary both new integers from 0 to 80, holding 60 and 40 fixed. The difference and weighted-growth identities agreed in 6,561/6,561 cases. Net shares summed to one in all 6,500 nonzero cases. Withhold both net shares in the 61 remaining cases. For an independently reported total, reconcile the difference in the two periods' unallocated balances. Show it as a separate residual unless its source is proved. A changing classification, overlap or nonadditive index requires a different method.

| ID | Note wording | Status |
|---|---|---|
| C4 | “The first segment contributed six percentage points and the second subtracted two, leaving 4% total growth.” | Established for this partition. |
| C5 | “Business may have moved from the second segment to the first.” | Hypothesis. Matched entities or a transition table would test it. |
| C6 | “The first segment grew by 150%.” | Contradicted. Its own growth was 10%. |

## 7. A debt ratio with two observation dates

### 7.1 Give the denominator a name and a date

A regional analyst needs a comparable intensity measure while population estimates arrive infrequently. Define **30 June outstanding resident household debt per resident counted on 1 January of the same year**. Both sources refer to the same fixed territory. The numerator is a debt stock allocated by residence. The denominator includes all residents, including people with no debt. The two perimeters are related by the definition, rather than identical. The dates are deliberately different. This indicator cannot answer a question about June borrowers, the mean resident population during the year or repayments.

| ID | Observation and authorized availability in the invented case | Calculation | Result |
|---|---|---|---:|
| K1 | 1 January count 2,000,000 available 5 March. June 30 debt RUB 120 billion available 12 July. | At 11 July the June stock is unavailable. | No answer |
| K2 | Both eligible at 18 July | 120 × 10⁹ / 2,000,000 | RUB 60,000 |
| K3 | Same January population revised to 1,920,000 on 20 August | 120 × 10⁹ / 1,920,000 | RUB 62,500 |
| K4 | Sensitivity only, assumed contemporary population 1,950,000 | 120 × 10⁹ / 1,950,000 | About RUB 61,538.46 |

The January count fell by 4% **between estimates**. The ratio rose by RUB 2,500 or 4⅙%. The debt numerator is unchanged. For a policy using an annual mean, bind the required observations and formula separately [S6]. A later second endpoint might only become available after the cutoff. The apparent precision of a per-capita measure does not compensate for an unstated lag.

**Run, ratio mechanism.** A controlled equal-date case with a common stipulated scope and a `RatioSignature` for stock in billions of RUB divided by a count in persons gave RUB 60,000 per person. Changing only the denominator date to 1 January produced `ratio.incompatible_inputs`. Grouping by subject alone produced `calculation.semantic_mismatch`. The general ratio can specify heterogeneous units without removing the temporal check. Actual input perimeters in K2 also need a reviewed relation.

**Proposed route.** Bind the source dates independently, require January 1 of the same year, admit only the intended geographic and residence relationship, check both availability times and approval for the lag, forbid a nonpositive count and compute on the two original coordinates. This is a named two-source method or an explicit exploratory calculation. Moving the count to June just to satisfy an equality join would corrupt provenance. In the examined regional product, a January population observation can occupy the previous December display position while retaining the native date. Such presentation conventions supply no as-of policy.

| ID | Note wording | Status |
|---|---|---|
| K5 | “June debt per opening-year resident rose from RUB 60,000 to RUB 62,500 after a revision to the population estimate.” | Established for the two specified selections. |
| K6 | “The earlier count may have overstated the population.” | Hypothesis about measurement accuracy. A later publication alone cannot settle it. |
| K7 | “Debt increased by 4.17% between the two releases.” | Contradicted by the unchanged 120 billion. |

### 7.2 When both inputs change

With debt rising from 120 to 126 billion as the population estimate changes from 2 million to 1.92 million, the new ratio is 65,625. Updating debt first gives +3,000 from debt and +2,625 from the denominator. Updating population first gives +2,500 from the denominator and +3,125 from debt. The symmetric allocation is +3,062.50 and +2,562.50. It reconciles to +5,625. The interaction of +125 is already allocated. Specify whether the numerator itself was revised for June or changed across dates before interpreting this example.

## 8. From a table to a defensible quotation

### 8.1 A workspace returns to the selected question

**Proposed interaction, no interface trial.** An analyst starts in an existing table, selects two regional rows and the quarter, then asks **Explain the gap**. Preserve both the subject identity and the location in this particular rendering. A later sort may change the location. A reader opening the original should still see the exact table and sentence.

| ID | View and user action | What should be visible | Incorrect shortcut prevented |
|---|---|---|---|
| U1 | Table → Calculate | “Q2 lending, RUB bn · A minus B · 09:00 release”. Show four supports, the reset and one-click preview. | Selecting the June YTD amount as the quarter. |
| U2 | Select the +10 cell → Compare releases | “Q2 fixed · first +10 · replacement −20 · revision −30”. Show a separate time comparison. | Drawing a line from 09:00 to 15:00 and calling it quarterly contraction. |
| U3 | Select −30 → Factors | G1–G4 with both amounts and signs. Allow a switch to an exact table from each bar. | Mistaking the unchanged June figure for unchanged Q2. |
| U4 | Select March A → Evidence | Show 100 and 130 at their own coordinates, units, issue identities and restatement basis. Limit details to permitted evidence. | Using the current workbook address to stand in for the earlier cell. |
| U5 | Return → Quote | Preview O4 alongside a proposed replacement sentence and the unresolved C status. Let the author choose whether C belongs to its scope. | Automatically changing human prose or marking a whole report complete. |
| U6 | Open a month later | “Open cited result”, “Recompute from cited inputs”, “Find eligible update”, “Try an assumption”. Show the last verified time and current access. | Reopening an old link as the newest selection. |

**Quotation record.** A quotation binds a result, a comparison and a text span. For G store the order A−B, source period, unit, unrounded sign test, stated magnitude, rounding policy, display, qualification and exact surrounding assertion. A positive-to-negative reversal contradicts the present-tense comparison. A change from +10 to +8 preserves the sign but breaks the stated magnitude. A new basis with +10 can preserve both while invalidating “according to the first release” if attached to the new result. An unsupported causal clause remains for human review. Register a dependency only for the span actually bound. A pasted paragraph with no link cannot be promised an automatic impact assessment.

### 8.2 Choose a display for the decision

| ID | Question | Most helpful view | How a chart can mislead |
|---|---|---|---|
| V1 | Which amount changed and by how much? | Exact contribution table G1–G5, with a signed waterfall from +10 to −20 | A waterfall without the −30 March label resembles a time series. Display zero and the fixed quarter. |
| V2 | Did lending slow between quarters? | Q1 and Q2 points for each fixed release, with different series for the two vintages | Connecting Q1 from the morning with Q2 from the afternoon invents a growth rate from mixed evidence. |
| V3 | Which regions have a result and how comparable is it? | Two maps with common boundaries and scale, or a ranked table for only three areas | Color C as unavailable with a distinct pattern. A zero color invents a collapse. A rescaled legend can suggest movement where none occurred. |
| V4 | Why did funding become more expensive? | Paired group rates with weight bars and a decomposition table for both orders | A single rising aggregate hides two falling rates. A pie of +150% and −50% has no useful part-to-whole interpretation. |
| V5 | Can I still use this sentence? | Side-by-side text, changed facts, evidence status and a link back to the exact cell | A green “unchanged” badge based on rounded magnitude can mask a method or coverage change. |

On a small screen, put period, source issue, signed result and the unresolved condition above the chart. Offer the same numeric table without color dependence. When offline, show the permitted saved view and its age. A later response for another selection must never replace the visible one. A resumed client should check authorization before revealing restricted evidence or synchronizing a draft.

### 8.3 A checked alternative to one all-powerful client

**External pilot inspection and local calculation.** AppDock's Analytical Workspace separates specifying work, executing a reviewed rule, reading a finished result and making a browser request. In its calculator, one row with quantity 4 and price 25 and two rows with quantities 2 and 2 at 25 both yielded 100 gross. A charge of 5 per row changed the results to 95 and 90. The same visible subtotal lost information needed by the second method. This small counterexample tests the computation only. No deployed service or transfer was exercised.

Adopt the distinction between an authorized request, the actual calculation and a read-only result. A viewer can inspect a permitted saved explanation without submission rights. A notebook can provide the full machinery locally. Separate installations and a permanent server add no mathematical assurance to the two-close problem. A managed worker becomes useful for durable jobs, controlled access, shared heavy computations or repeatable distribution.

## 9. Direct observations, records and Universe

### 9.1 One comparison across three routes

**Run.** Use three synthetic input families for cumulative issuance, household debt and population. Bind area, definition, reporting basis, scales, reference, chosen occurrence and coverage for the intended use before computing. The fixture fixes the definitions and eligibility assumptions externally. It uses three separate files in each selection, even where an unaffected payload repeats. It tests numeric transport and selected controls, with no simulation of publisher authorization. The debt exercise uses two distinct source families. The issued values supply the additional regional and national checks.

1. With **supplied observations**, pass preselected exact integers to the quarter method and to the explicitly defined January-denominator calculation. The caller supplies the basis. No storage is required.
2. With **records**, read three exact CSV members from local storage, resolve each key once and apply the same methods. Suitable records can feed a workbook or a note directly. The reader needs the member identities, interpretation and use restrictions.
3. With **Universe**, register the reviewed area mappings and measure requirements, integrate a strict expected set, query the fixed pin, and retrieve contribution evidence separately. The implementation uses local SQLite here. A consumer choosing another adapter should obtain the same logical selection, qualification and evidence or an explicit shortfall.

The **target** admits fully harmonised facts for the requested use. Preserve native dates, measurement meaning, units, population, reference edition, method, availability, provenance and limits. Raw staging or a successful integration call alone cannot confer those properties. A derived indicator first belongs to its author or product. Promotion into a common edition requires the same meaning and evidence checks, identified derivation, review and a distinct admission decision.

| ID | Selection | Facts | CSV bytes | G, C, country in RUB bn | RUB per January resident |
|---|---|---:|---:|---|---:|
| L1 | Morning | 10 | 1,674 | +10, 60, 500 | 60,000 |
| L2 | Full replacement, explicitly restricted technical selection | 8 | 1,452 | −20, missing, 500 | 60,000 |
| L3 | Effective patch retaining C | 10 | 1,674 | −20, 60, 500 | 60,000 |
| L4 | Both A closes up 30 | 10 | 1,674 | +10, 60, 500 | 60,000 |
| L5 | Morning lending with revised denominator | 10 | 1,674 | +10, 60, 500 | 62,500 |

All 15 route-by-selection tuples matched the independent expectations, including absence. Across the five selections 48 fact occurrences had 48 contribution records. For each selection the set of evidence digests matched the three selected members. All five pins and five sets of references reopened after the store was closed. This checks recoverability within one retained store. It does not show cross-store portability of local identifiers or independent authentication of economic meaning.

**Two deliberate failures.** Strict integration using all ten obligations for L2 refused the missing C pair. Replacing the reviewed issuance method `m1` with `m2` under the same model also failed. Both returned `universe.unresolved_inputs`. A smaller eight-position scope was separately constructed for L2 only to demonstrate the available subset. The four-area comparison still reports C missing. Selecting the surviving keys as the original expectation would falsely guarantee completeness.

### 9.2 Cost of answering versus cost of retaining evidence

**Local observations in milliseconds.** For each case time one integration into the open store after registration and publication. Warm up each read path once. Take the median of 31 in-process reads including calculation. Use a preselected dictionary for direct work, a read and CSV parse for records, and a pinned facts slice for Universe. Compare the returned answer outside the timed interval.

| ID | Integration once | Direct | Records | Universe |
|---|---:|---:|---:|---:|
| L1 | 36.934 | 0.8454 | 3.8498 | 6.1397 |
| L2 | 25.482 | 0.3855 | 2.8708 | 8.9741 |
| L3 | 19.898 | 0.4730 | 3.0879 | 5.4808 |
| L4 | 24.044 | 0.5108 | 2.9502 | 4.3940 |
| L5 | 30.797 | 0.4603 | 3.1731 | 4.6259 |

The table shows why a one-off subtraction should not require database setup. It also shows how little a tiny calculation says about database choice. These paths differ in guarantees and setup. Evidence traversal, source validation, remote transfers, publishing, kernel startup and independent review are excluded. Bytes are exact logical CSV payloads per records read. Facts are logical rows returned by the other routes. Disk pages, compressed traffic and peak memory were not measured. The local temporary filesystem was memory-backed and machine load varied. In a separate rerun of L1, integration took 42.420 ms and the three median reads took 1.0085, 4.6055 and 6.4737 ms. The times illustrate local costs only.

### 9.3 What must survive a different executor

Pass the ordered role bindings, pinned edition or specific observations, exact time supports, expected tuples, scope of permitted substitutions, arithmetic policy, method, evidence level and desired output. Require a reply with the resolved identities, current permission outcome, coverage, values or reasons, units, precision and direct derivation links. Materialize missing or disputed keys without inventing substitutes. Confirm that page boundaries and predicate pushdown preserve all supports and controls.

An adapter returning only totals can serve a permitted reader of those totals. It cannot certify the mix explanation, the full release roster or source-level replay. If an adapter cannot supply a required property, fall back to authorized records or narrow the claim visibly. Execution time, storage layout and selection authority remain distinct. A database preference cannot select a different economic target.

## 10. Saving, sharing and recalculating

### 10.1 What a second reader could actually do

**Prototype, eight isolated runs.** Each new Python process received a fixed reader, a saved record and only the permitted synthetic source files in an otherwise empty working directory. It knew how to interpret the method grammar. It had no author session or workbook. It tried to display the issued number, identify the computation, derive the old table from the available operands, check the selected inputs against independently opened files, change one assumption and produce a replacement table. Missing files model unavailability. This is a functional experiment, without an access-control test.

A successful update here produces a new three-value table in memory. Issuance, saving an XLSX and exchanging human messages are outside this trial. The original table is **A 160, B 150, gap +10**. The sensitivity asks whether the lead is strictly greater than 5 or 15 billion. The same saved inputs give yes and no respectively. This is a private change to the materiality rule, with no change to the amount. The updated table is **A 130, B 150, gap −20**.

| ID | Saved object and available material | Issued value stored | Rule identified | Recompute old and vary threshold | Check both old source files | Build new table | Saved / read bytes |
|---|---|---|---|---|---|---|---:|
| H1 | Value, period and unit only, all files present | Yes | No | No | No | No | 44 / 44 |
| H2 | Definition with exact old and new input references, all files present | No | Yes | Yes | Yes | Yes | 355 / 413 |
| H3 | Value plus definition and references, all files present | Yes | Yes | Yes | Yes | Yes | 398 / 456 |
| H4 | H3 plus four retained operands, all files present | Yes | Yes | Yes | Yes | Yes | 430 / 488 |
| H5 | H4 with both B files unavailable | Yes | Yes | Yes | No | No | 430 / 460 |
| H6 | H3 with both B files unavailable | Yes | Yes | No | No | No | 398 / 428 |
| H7 | H4 with only old B unavailable | Yes | Yes | Yes | No | Yes | 430 / 474 |
| H8 | H3 with only old B unavailable | Yes | Yes | No | No | Yes | 398 / 442 |

“Read” counts the serialized record and payloads actually read, excluding the interpreter and reader. In H1 there was no binding from the number to files. Choosing by chance or guessing the rule was disallowed. In H2 the reader reconstructs +10 but cannot prove that the author ever issued it. In H8 independent calculation of a new table remains possible despite lost historical replay. Keeping the operands cost 32 additional bytes in this deliberately tiny encoding. Production sizes depend on the encoding, metadata and evidence policy.

**A subtle limit.** H6 still has A and the signed gap. Under the assumed formula the reader can infer B's quarterly amount of 150. It cannot infer the unique March and June closes. Both (90,240) and (100,250) fit. Solving an input back from the answer cannot independently check that answer. If B itself is restricted, showing A and the gap together may already disclose too much. Apply permission to the joint disclosure. H5 assumes the reader may retain the old selected numbers. Revocation of permission to read those copies requires the stricter path.

A durable quotation therefore benefits from both the method and result, together with a small authorized operand extract when justified. Preserve originals or verifiable references where independent checking is required. Store only a permitted display for a viewer whose role precludes the inputs. A method alone works for recalculating on new data when the old issue has no evidential purpose. A static result alone can serve an archive of issued text. Distinguish viewing, reproducing arithmetic, checking source coordinates, independently validating interpretation and authorizing a new release.

### 10.2 A selective update must compare explanations

**Prototype.** Consider 4,096 independent rows of the two-group rate example. Each starts at (4%,10%) with first share 0.9 and ends at (3%,9%) with first share 0.1. From a saved table update the first k entries, cycling equally through four changes. In every touched entry the supporting evidence changes. The other entries have an explicit unchanged basis in this model.

| ID | New state | Result | What equality of the final average misses |
|---|---|---|---|
| S1 | Lower the second final rate to 8% | 7.5% | Numerical change is visible. |
| S2 | Set final rates to 12% and 8% | Still 8.4% | Symmetric rate and mix contributions become +3 and +0.8 pp, replacing −1 and +4.8. The assertion “both fell” is now false. |
| S3 | Same rates with replacement evidence | Still 8.4% | Numerical reuse may be sound. The new supporting occurrence needs a new check and link. |
| S4 | Remove the second final rate | Unavailable | The denominator still includes its weight. Dropping that group changes the population. |

**Measured median microseconds per whole returned list.** Compare full recomputation, a supplied exact list of affected positions and a full comparison of compact input tuples followed by selective computation. The latter two copy the previous output list. All include materializing the list. An independent rational oracle evaluates both counterfactual orders while the timed paths use integer twentieths of a percentage point.

| ID | Changed / 4,096 | Full | Supplied positions | Scan then recompute | Stale records if only final value compared | Of these, wrong factor values |
|---|---:|---:|---:|---:|---:|---:|
| C1 | 4 | 2,129.5 | 26.8 | 257.2 | 2 | 1 |
| C2 | 256 | 1,805.1 | 96.8 | 370.0 | 128 | 64 |
| C3 | 2,048 | 1,872.0 | 667.7 | 1,195.8 | 1,024 | 512 |
| C4 | 4,096 | 2,111.2 | 4,169.6 | 2,765.7 | 2,048 | 1,024 |

For each method and k, warm once and time 101 runs. All 1,212 timed tables matched their independent expected records, including evidence identity and unavailable rows. Comparing only the final value left 2,048 of 4,096 records stale at full churn, even though all displayed averages agreed with fresh computation. The discrepancy is intentional in this negative control.

The input comparison has linear cost, as does copying the list. The fast path presupposes a trusted change set. In a separate rerun from the embedded code the k = 4,096 medians were 957.0, 1,017.9 and 1,374.8 microseconds in table order. The ranking there survived the change in load, while the margins varied substantially. The times exclude discovery, building and maintaining a reverse index, disk reads, permissions, publication and UI. A larger run may choose a different crossover. At k = 4 the known-position route recomputed just four rows. With every row affected full calculation was faster in this run. No fixed switch percentage follows.

### 10.3 When to invalidate more than the changed cell

| ID | Dependency | Minimum safe reconsideration |
|---|---|---|
| F1 | March YTD | Q1 and Q2, comparisons, component explanations and quotations that use them. A December-only annual total may remain numerically reusable. |
| F2 | One monthly flow | Every rolling window whose support includes the month, plus comparison windows using those outputs. |
| F3 | A rate or weight | The entire affected denominator group and all normalized weights and contributions. A new member can matter without an existing data edge. |
| F4 | A reference, method, unit convention or coverage rule | Re-resolve the candidate set, eligibility, exclusions and proof for all affected scopes, including previous empty results. |
| F5 | Rendering or text only | Recheck rounding, stated magnitude, sign, comparison basis and review scope. Retain the numerical result when its inputs are equivalent. |
| F6 | Full replacement with no reliable difference list | Verify expected membership and relevant evidence first. Prefer a full scan or rebuild when dependency completeness or cost is uncertain. |

For a continuing evaluation, the decision is whether discovery, verification, selective execution and rechecking outputs together cost less than the corresponding full route at equal assurance. Even a free calculation cannot make omitted evidence valid. Keep a recoverable old result while preparing the candidate. A partial failure changes the candidate's status. It never rewrites an earlier citation.

### 10.4 What remains a human question

A human trial should give a second analyst only a permitted package, withhold the author and randomize which of H3–H6 is seen first. Ask the reader to recover the 11:00 claim, name the changed operand, explain the difference between a revision and a quarterly decline, change the threshold, locate the affected sentence and report the first unsupported step. Repeat with a row reorder, a withdrawn right and a changed method. Record starts, completed tasks, wrong-but-confident answers, missed disclosures, transformations, time and requests for help per task and condition. The strongest counterexample to the proposed card would be a reader who accepts a current claim based solely on a reproducible old number. The scripts do not test language comprehension, chart interpretation, accessibility, trust or usability.

## 11. Independent reproduction

### 11.1 Scope, controls and execution conditions

**Observed on 30 December 2026.** Linux x86-64, CPython 3.12.16, pytest 9.2.0, openpyxl 3.1.5, XlsxWriter 3.3.5, ipykernel 7.4.0 and jupyter-client 8.10.0. Use a disposable checkout of the core revision in section 2, its declared test dependencies and the optional kernel dependencies. Run from the repository root with `src` on the Python import path. The Python examples below are independent except for the explicitly continued dispatch probe. They create no persistent Strategy Box workspace outside temporary directories.

**Selected existing tests.** A first subset had 69 passes and one missing legacy XLS dependency. After supplying the missing support, the expanded selection below passed **104/104** in 355.66 seconds. No product file was changed. The scope includes command behavior, native industry tables, applicability, time conversion, economic workbooks, formula reuse and Universe. This is a targeted run. The additional tests of closing dates and user workflows are separate experiments.

```bash
PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -m pytest -p no:cacheprovider -q \
  tests/integration/standard_routes/test_numerical_grain.py \
  tests/integration/standard_routes/test_calculation_quantity_outputs.py \
  tests/integration/standard_routes/test_economic_marts.py \
  tests/unit/shared/qualifications/test_relation_signatures.py \
  tests/domains_target/test_scientific_calculation_profiles.py \
  tests/unit/macrobanks/test_apk_native_qualification.py \
  tests/unit/base/test_common_processing_routes.py \
  tests/integration/standard_routes/test_period_conversion.py \
  tests/integration/space/test_universe.py \
  tests/unit/macrobanks/test_industry_derived_records.py
```

**Boundary of the runs.** Local socket restrictions prevented a separately connected Jupyter kernel over TCP and IPC. Two clean in-process kernel sessions executed the calls and their result variables were checked after execution. To extend this evidence, run the section 3 cell under a separate authorized kernel, restart and repeat from an empty session. Check the actual imported core and reopen a saved selection without the author. For Excel, recalculate W1–W3, save, reopen and compare the recalculated outputs to the independent keyed result. For Windows, run the declared installation and the first supported editor on the target OS. Test stale selections, tab reordering and a permission change while a view is open. None of those client trials is claimed here.

### 11.2 Reproduce the date and binding probes

The following grid prints the same-period residual's YTD meaning, then counts triples of correct calendar membership, T1 acceptance and T2 acceptance. Expect 929 instances of (false, true, false) and one of (true, true, true). A refusal for a different reason is not evidence that the appropriate boundary was checked.

<details>
<summary>Calendar grid and exact input construction</summary>

```python
import itertools
from collections import Counter
from decimal import Decimal as D

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.calculations import FormulaSpec
from stratbox.shared.data.datasets.calculations import calculate_flow, calculate_formula
from stratbox.shared.data.datasets.models import SourceDataset as SD
from stratbox.shared.data.period_conversion import PeriodConversion, convert_series
from stratbox.shared.data.timeseries import TimeSeries
from stratbox.shared.identity import ByteIdentity


def row(metric, val, end="06-30", **kwargs):
    return dict(
        dict(
            metric=metric,
            subject_namespace="zone",
            subject="A",
            perimeter="firms",
            unit="RUB",
            scale=D(10**9),
            value=D(val),
            value_status="reported",
            measure_kind="flow",
            basis="ytd",
            frequency="quarterly",
            period_kind="interval",
            period=("2026-01-01", "2026-" + end),
            dimensions=(),
            methodology_identity="m",
            reference_identity="r",
            definition_identity="d." + metric,
            evidence_ref=metric + end,
            currency="RUB",
        ),
        **kwargs,
    )


def src(*rows, cls=SD):
    return cls(
        "sample",
        rows,
        issue_id="first",
        assessment=Assessment("complete"),
        lineage=(ByteIdentity.of(b"sample"),),
    )


p, q = row("issue", 100, "03-31"), row("issue", 260)
a, b = row("total", 260), row("part", 100)
spec = FormulaSpec("x-y", dict(x="total", y="part"), "gap", "RUB", semantic_profile="scientific")
result = calculate_formula({"dataset": src(a, b)}, spec, {})["dataset"]
print(result.rows[0]["value"], result.rows[0]["period"], result.rows[0]["basis"])
cnt = Counter()
for i, j in itertools.product(range(1, 32), range(1, 31)):
    l, r = "03-%02d" % i, "06-%02d" % j
    valid = (i, j) == (31, 30)
    rows = (row("issue", 100, l), row("issue", 260, r))
    result = calculate_flow({"observations": src(*rows)}, {"semantic_profile": "scientific"}, {})[
        "dataset"
    ]
    ok = (
        result.semantics["applicability_outcome"] == "pass"
        and result.rows[-1]["value"] == 160
        and result.rows[-1]["period"] == ("2026-04-01", "2026-06-30")
    )
    try:
        alt = (
            convert_series(
                TimeSeries(
                    {}, ("2026-" + l, "2026-" + r), (100, 260), "RUB_bn", "quarterly", "flow_ytd"
                ),
                PeriodConversion("quarterly", "difference"),
            )[0].values[-1]
            == 160
        )
    except Exception as e:
        alt = False
        assert "invalid_periods" in str(e)
    cnt[valid, ok, alt] += 1
print(cnt)
```

</details>

Continue in the same interpreter for D3–D6. The public fixtures supply source-specific structure. The enriched fixture removes the aligned-only property and its receipt together. A table rejected at construction would be an inconclusive test of dispatch.

<details>
<summary>Public calculation and domain dispatch</summary>

```python
from dataclasses import replace
from runpy import run_path

from stratbox.actions.model import CalculationSpec, DomainSpec
from stratbox.domains.russia.cbr.calculations.industry.records import derive
from stratbox.sdk import StrategyBox
from stratbox.shared.data.datasets.models import DerivedDataset, IntegratedDataset

native = run_path("tests/unit/macrobanks/test_industry_derived_records.py")["native"]()
tables = run_path("tests/integration/standard_routes/test_statistical_products.py")
aligned = tables["_aligned"](tables["SME"])
enriched = replace(
    aligned,
    kind="enriched",
    receipts=tuple(x for x in aligned.receipts if x.property_id != "comparable"),
    additions={k: v for k, v in aligned.additions.items() if k != "comparable"},
)
derived = derive(native, "lpk")
cmd = "command.calculate.formula"
target = "fixture.gap"
with StrategyBox() as box:
    calc = CalculationSpec(target, {}, settings=spec)
    snap = box.overlay(domains=(DomainSpec("fixture", {}, {}, calculations={target: calc}),))
    for day in ("06-30", "06-29"):
        with box.invoke(
            "command.calculate.flow", inputs={"observations": src(p, row("issue", 260, day))}
        ) as res:
            out = res.output("dataset")
            print(
                day,
                out.rows[-1]["value"],
                out.rows[-1]["period"],
                out.semantics["applicability_outcome"],
            )
    for cls in (SD, DerivedDataset, IntegratedDataset):
        with box.invoke(
            cmd, target=target, inputs={"dataset": src(a, b, cls=cls)}, snapshot=snap
        ) as res:
            assert res.output("dataset").rows[0]["value"] == 160
    for table in (native, enriched, aligned, derived):
        with box.invoke(cmd, target=target, inputs={"dataset": table}, snapshot=snap) as res:
            assert res.outcome == "failed"
            assert "formula.expression_not_admitted" in {x.code for x in res.diagnostics}
    with box.invoke(
        cmd,
        target="cbr.corporate_lending.debt_apk",
        inputs={"dataset": native},
        parameters={"member": "lpk", "use": "regional"},
    ) as res:
        out = res.output("dataset")
        assert out.kind == "derived" and out.table == "lpk.debt.rub"
        assert [x["value"] for x in out.rows] == [50, 50]
```

</details>

For D1 and D2 invoke `cmd` on `src(a,b)` with no target or overlay, first with no parameters and then with `parameters={"expression":"x-y"}`. For X1–X10 vary one field or expression at a time as in section 2. For the zero ratio use `calculate_ratio` from the same mechanisms module with `numerator=src(a)` and `denominator=src(dict(b,value=0))` as input entries, scientific settings and empty parameters. Inspect the row's status separately.

**Named method control.** Take the quarterly row construction from `test_sdk_deaccumulation_returns_actual_period_intervals_resets_year_and_cannot_repeat` in the public fiscal domain tests. Use only 2026, multiplier 10⁹ and the pairs in section 3.1, row R1. For the truncated case change both the actual interval end and explicit period end to 29 June. Invoke the named flow target and inspect the resulting interval, value and applicability.

**Regional and macro controls.** Use `sheets_for("ru-macro","quarterly")` in the regional period catalogue. Pass the selected sheet's rule, the June close and the three date-to-decimal mappings in V1–V3 to `aggregate_period`. In V2 omit May. Compare with `controls.expected` on a matrix whose `facts` returns the same mapping. For the macro control take `VALUES` and `_item` from `test_economic_marts.py` above. Vary only the first tuple's reported quarterly value. Render the August input through 30 November 2026. Read monthly cells for January–March in row 20 and the cell at the March quarter header in the quarterly tab. Compare decimal text conversions, stored values and number format. No cell coordinate should function as the long-term identity of a series.

### 11.3 Challenge the builder and the economic identities

**Prototype scope.** The builder below represents already bound, fictional pairs for quarters after Q1 in 2026. The proof flag represents an already verified common basis. The prototype takes that assertion as given. The fixture uses one issue label and a simplified time comparison. The inputs have known fields and numeric types. A production interpreter must also deal with withholding, malformed records, duplicate closes before pairing, access, unknown precision, references and jointly admissible editions. The full Q1 reset is a separate rule.

<details>
<summary>Three selection policies and eighteen controlled inputs</summary>

```python
import calendar
from collections import Counter
from datetime import date
from fractions import Fraction as F


def row(k, l, r):
    return dict(
        k=k,
        l=l,
        r=r,
        unit="RUB",
        s=10**9,
        kind="gross-ytd",
        method="m",
        ref="areas",
        year=2026,
        origin="01-01",
        group="firms",
        issue="o",
        lo="03-31",
        hi="06-30",
        full=True,
        available=9,
        proof=True,
        status="reported",
    )


a, b, c = row("A", 100, 260), row("B", 90, 240), row("C", 40, 100)


def run(rows, mode, q=2, roles="AB", issue="o", cut=11):
    if mode == "pos":
        x, y = rows[:2]
        return (x["r"] - x["l"]) - (y["r"] - y["l"])
    pick = [r for r in rows if r["k"] in roles]
    if Counter(r["k"] for r in pick) != Counter(roles):
        return
    values = []
    for k in roles:
        item = next(r for r in pick if r["k"] == k)
        if mode == "checked":

            def close(m):
                return date(2026, m, calendar.monthrange(2026, m)[1]).strftime("%m-%d")

            wanted = {**row(k, 0, 0), "lo": close(q * 3 - 3), "hi": close(q * 3), "issue": issue}
            if any(item[f] != wanted[f] for f in wanted if f not in ("l", "r", "s", "available")):
                return
            if item["available"] > cut or item["s"] not in (1, 10**3, 10**6, 10**9):
                return
            if not (0 <= item["l"] <= item["r"]):
                return
        values.append((item["r"] - item["l"]) * (F(item["s"], 10**9) if mode == "checked" else 1))
    return values[0] - values[1]


cases = [([a, b], 10), ([b, a], 10), ([a, c], None), ([a, a, b], None), ([a, b, c], 10)]
for change in [
    dict(l=100000, r=260000, s=10**6),
    dict(hi="06-29"),
    dict(kind="stock"),
    dict(ref="new"),
    dict(group="all"),
    dict(method="new"),
    dict(issue="p"),
    dict(unit="USD"),
    dict(proof=False),
    dict(full=False),
    dict(available=15),
    dict(l=261),
    dict(origin="02-01"),
]:
    cases.append(([a | change, b], 10 if "s" in change else None))
for mode in ("pos", "key", "checked"):
    results = [run(rows, mode) for rows, _ in cases]
    print(
        mode,
        results,
        sum(v == e for v, (_, e) in zip(results, cases)),
        sum(v is not None and e is None for v, (_, e) in zip(results, cases)),
    )
print(run([c, a, b], "checked", roles="AC"))
print(
    run(
        [
            r | dict(lo="06-30", hi="09-30", l=r["r"], r=v, issue="s", available=10)
            for r, v in [(a, 400), (b, 405)]
        ],
        "checked",
        q=3,
        issue="s",
    )
)
```

</details>

For the revisions, use the four explicit rows in section 1. Substitute the A values for each release before applying `run`. For a full replacement remove C, for a patch apply only the instructed positions, and for unknown omission semantics withhold unsupported roles before arithmetic. This isolates selection from calculation. The trial does not attempt to infer release semantics from file differences.

<details>
<summary>Independent rational checks of interaction, growth and valuation</summary>

```python
from fractions import Fraction as F
from itertools import product


def mix(lo, hi, w):
    return w * lo + (1 - w) * hi


def split(x, y, u, v, a, b):
    # x,y and u,v are group rates. a,b are the first group shares.
    old = mix(x, y, a)
    new = mix(u, v, b)
    rate = mix(u, v, a) - old
    comp = mix(x, y, b) - old
    inter = (b - a) * ((u - x) - (v - y))
    assert rate + comp + inter == new - old
    assert (rate + inter, comp + inter) == (new - mix(x, y, b), new - mix(u, v, a))
    assert (rate + inter / 2, comp + inter / 2) == (
        mix(u - x, v - y, (a + b) / 2),
        (b - a) * (x + u - y - v) / 2,
    )
    return old, new, rate, comp, inter


a, b = F(9, 10), F(1, 10)
for h in (9, 8):
    print(tuple(map(str, split(4, 10, 3, h, a, b))))
count = inter = flip = 0
for x, y, u, v in product((3, 4, 8, 9, 10), repeat=4):
    for i, j in product(range(1, 10), repeat=2):
        o, n, r, w, k = split(x, y, u, v, F(i, 10), F(j, 10))
        count += 1
        inter += k != 0
        flip += u < x and v < y and n > o
print("rate", count, inter, flip)
count = zero = 0
for c, d in product(range(0, 81), repeat=2):
    growth = F(c + d, 100) - 1
    assert 60 * F(c - 60, 60) + 40 * F(d - 40, 40) == 100 * growth
    if growth:
        assert F(c - 60, c + d - 100) + F(d - 40, c + d - 100) == 1
    else:
        zero += 1
    count += 1
print("growth", count, zero)
for t in (0, 7, 90):
    assert 100 + 5 + (7 + t) - t == 112
print("fx", [(v, 12 - v) for v in (3, 7)])
for base in (2000000, 1920000):
    print("intensity", F(120 * 10**9, base))
print("real growth", 100 * (F(112, 105) - 1))
```

</details>

For the entrant case, compute the scalar product of average weights with rate changes and the scalar product of weight changes with average rates. Use weights (90,10,0) and (8,72,20) divided by 100. Try entrant rates 4 and 10 in the first period. The within-rate endpoints must be −0.70 and −1.30 and the corresponding mix endpoints +4.02 and +4.62.

### 11.4 Recreate the local reads and their evidence

The fixture uses complete integer unit conventions. Its compact reader is valid only after the controlled construction and matching checks. It is intentionally insufficient for unreviewed CSVs. The five expectations are independent of the quarter converter. The sixth attempt changes the issuer method. All results fit on one page. A real client must exhaust continuations and preserve unresolved rows.

<details>
<summary>Supplied values, retained records, pinned Universe, two refusals and reopening</summary>

```python
import csv
import io
from fractions import Fraction as F
from pathlib import Path
from statistics import median
from tempfile import TemporaryDirectory
from time import perf_counter_ns as tick

from stratbox.core.storage.space import SpaceStore
from stratbox.sdk.space.universe import Universe
from stratbox.shared.data.period_conversion import PeriodConversion, convert_series
from stratbox.shared.data.timeseries import TimeSeries

units = dict(
    issued=("RUB", 10**9, "flow_ytd"), debt=("RUB", 10**9, "stock"), people=("person", 1, "count")
)
dates = ("2026-03-31", "2026-06-30")
areas = "abcn"
old = dict(a=(100, 260), b=(90, 240), c=(40, 100), n=(500, 1000))
latest = dict(a=(130, 260), b=old["b"], n=old["n"])
cases = [
    (old, 2000000),
    (latest, 2000000),
    (old | {"a": (130, 260)}, 2000000),
    (old | {"a": (130, 290)}, 2000000),
    (old, 1920000),
]
expect = [
    (10, 60, 500, 60000),
    (-20, None, 500, 60000),
    (-20, 60, 500, 60000),
    (10, 60, 500, 60000),
    (10, 60, 500, 62500),
]


def make(data, people):
    rows = {(k, "issued", d): v for k, p in data.items() for d, v in zip(dates, p)}
    return rows | {("a", "debt", dates[1]): 120, ("a", "people", "2026-01-01"): people}


def measure(x):
    def quarter(k):
        t = TimeSeries(
            {}, dates, tuple(x[k, "issued", d] for d in dates), "RUB_bn", "quarterly", "flow_ytd"
        )
        return convert_series(t, PeriodConversion("quarterly", "difference"))[0].values[-1]

    c = quarter("c") if ("c", "issued", dates[1]) in x else None
    intensity = F(x["a", "debt", dates[1]] * 10**9, x["a", "people", "2026-01-01"])
    return quarter("a") - quarter("b"), c, quarter("n"), intensity


def encode(x, m, method):
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(
        (
            "subject_namespace subject period_kind period period_start period_end "
            "perimeter metric unit scale measure_kind value_status value raw_token "
            "evidence_ref methodology_identity reference_identity"
        ).split()
    )
    for (k, key, d), v in x.items():
        if key == m:
            p = ["interval", "", "2026-01-01", d] if m == "issued" else ["as_of", d, "", ""]
            pop = dict(issued="firms", debt="resident-debt", people="residents")[m]
            w.writerow(["area", k, *p, pop, m, *units[m], "reported", v, v, k + d, method, "map"])
    return buf.getvalue().encode()


def take(rows, keys):
    x = {}
    for r in rows:
        k, m, d = (r[z] for z in keys)
        key = k, m, d or r["period"]
        assert key not in x
        x[key] = int(r["value"])
    return x


def read(refs):
    return take(
        (row for ref in refs for row in csv.DictReader(io.StringIO(store.read(ref).decode()))),
        ("subject", "metric", "period_end"),
    )


def look(pin):
    rows = u.slice(
        pin,
        dict(projection="facts", conflicts="reject", entities=list(areas), measures=list(units)),
    ).rows
    return take(rows, ("entity", "measure", "period_end"))


def timeit(f, answer):
    assert f() == answer
    times = []
    for _ in range(31):
        a = tick()
        result = f()
        times.append((tick() - a) / 1e6)
        assert result == answer
    return round(median(times), 4)


def expected(x):
    return [dict(entity=k, measure=m, period_end=d) for k, m, d in x]


with TemporaryDirectory() as t:
    root = Path(t)
    saved = []
    with SpaceStore(root, create=True) as store:
        u = Universe(root, store)
        g = u.register(
            "mappings",
            "place",
            {"entities": [dict(namespace="area", subject=k, entity=k) for k in areas]},
        )
        model = u.register(
            "models",
            "model",
            {
                "measures": [
                    dict(
                        target=m,
                        metric=m,
                        measure=m,
                        unit=v[0],
                        scale=str(v[1]),
                        measure_kind=v[2],
                        methodology_identity="m1",
                        reference_identity="map",
                    )
                    for m, v in units.items()
                ]
            },
        )
        for i, case in enumerate(cases + [cases[0]]):
            x = make(*case)
            refs = [
                store.publish(
                    "records",
                    "world/surveys/test/" + m,
                    {"rows.csv": encode(x, m, "m2" if i == 5 and m == "issued" else "m1")},
                    metadata={"target": m, "issue": str(i)},
                    basis="observation-v1",
                )[0]
                for m in units
            ]

            def build(req):
                return u.integrate(refs, model=model, mappings=[g], strict=True, expected=req)

            if i in (1, 5):
                try:
                    build(expected(make(*cases[0])))
                except ValueError as exc:
                    print("refused", i, exc)
                else:
                    raise AssertionError("unexpected acceptance")
                if i == 5:
                    break
            a = tick()
            pin = build(expected(x)).pin
            setup = (tick() - a) / 1e6
            assert read(refs) == look(pin) == x
            times = [
                timeit(lambda: measure(f()), expect[i])
                for f in (lambda: x, lambda: read(refs), lambda: look(pin))
            ]
            proof = [
                e["sha256"]
                for r in u.facts(pin.snapshot_id)
                for e in u.evidence(pin.snapshot_id, r["fact_id"])
            ]
            assert set(proof) == {ref.sha256 for ref in refs} and len(proof) == len(x)
            saved.append((refs, pin, x))
            print(i, len(x), sum(r.size for r in refs), round(setup, 3), times, measure(x))
    with SpaceStore(root) as store:
        u = Universe(root, store)
        for refs, pin, x in saved:
            assert read(refs) == look(pin) == x
        print("reopened", len(saved))
```

</details>

### 11.5 Repeat the handoff and recomputation tests

In the first block a fresh interpreter gets only the reader algorithm, with no example-specific values in its code. The receipt supplies the formula, access to the named inputs or both. The miniature grammar is closed. Source payloads contain the area and a March–June pair in agreed units. The digests check selected content. They supply neither authority nor protection from a party able to replace both payload and receipt.

<details>
<summary>Eight second-reader scenarios with exact logical byte counts</summary>

```python
import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

reader = r"""from pathlib import Path
import json,hashlib
size=0
def read(n):
    global size
    if not Path(n).is_file(): return None
    b=Path(n).read_bytes()
    size+=len(b)
    return b
r=json.loads(read('receipt'))
rule=r.get('method')==['YTD-June minus YTD-March','A minus B','gap > threshold',5]
def derive(x):
    if not rule or x is None:return None
    a,b=x
    return [a[1]-a[0],b[1]-b[0],(a[1]+b[0])-(a[0]+b[1])]
def external(period):
    if not rule or period not in r:return None
    rows=[]
    for region,digest in zip('AB',r[period]):
        raw=read(period+region)
        if not raw or hashlib.sha256(raw).hexdigest()!=digest:return None
        name,pair=json.loads(raw)
        if name!=region:return None
        rows.append(pair)
    return rows if len(rows)==2 else None
original=external('old')
frozen=r.get('operands')
if frozen and original: assert frozen==original
values=derive(frozen or original)
if values and 'gap' in r: assert values[-1]==r['gap']
sensitivity=[values[-1]>t for t in (5,15)] if values else None
print(r.get('gap'),rule,values,original is not None,sensitivity,derive(external('new')),size)
"""


def pack(x):
    return json.dumps(x, separators=(",", ":")).encode()


X = [[100, 260], [90, 240]]
Y = [[130, 260], [90, 240]]
files = {
    p + k: pack([k, row]) for p, data in [("old", X), ("new", Y)] for k, row in zip("AB", data)
}
index = {p: [hashlib.sha256(files[p + k]).hexdigest() for k in "AB"] for p in ["old", "new"]}
screen = dict(gap=10, unit="RUB bn", period="2026Q2")
definition = dict(method=["YTD-June minus YTD-March", "A minus B", "gap > threshold", 5], **index)
links = screen | definition
rich = links | dict(operands=X)
for doc, miss in [
    (screen, ()),
    (definition, ()),
    (links, ()),
    (rich, ()),
    (rich, ("oldB", "newB")),
    (links, ("oldB", "newB")),
    (rich, ("oldB",)),
    (links, ("oldB",)),
]:
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)
        (path / "receipt").write_bytes(pack(doc))
        for n, b in files.items():
            if n not in miss:
                (path / n).write_bytes(b)
        print(
            len(pack(doc)),
            subprocess.check_output(
                [sys.executable, "-I", "-S", "-c", reader], cwd=d, text=True
            ).strip(),
        )
```

</details>

In the next block the first k indices model a complete affected list. Repeat with randomly distributed positions and a real discovery cost before selecting a production scheduling policy. Expected values are computed outside the timed interval.

<details>
<summary>Full, targeted and scan-based recalculation against an independent oracle</summary>

```python
from fractions import Fraction as F
from statistics import median
from time import perf_counter_ns

N = 4096
# One fixed comparison per key. A weight is measured in tenths.
base = (3, 9, 1, 1)
variants = [(3, 8, 1, 2), (12, 8, 1, 2), (3, 9, 1, 2), (3, None, 1, 2)]


def explain(t):
    x, y, a, proof = t
    if y is None:
        return None, None, None, proof
    # rates measured in percentage points, outputs in twentieths of a point
    new = 2 * (a * x + (10 - a) * y)
    rates = (a + 9) * (x - 4) + (11 - a) * (y - 10)
    mix = (a - 9) * (4 + x - 10 - y)
    assert rates + mix == new - 92
    return new, rates, mix, proof


def oracle(t):
    x, y, a, p = t
    if y is None:
        return (None, None, None, p)
    old = F(46, 10)
    new = F(a * x + (10 - a) * y, 10)
    rates_first = F(9 * x + y, 10)
    weights_first = F(a * 4 + (10 - a) * 10, 10)
    return (
        20 * new,
        10 * ((rates_first - old) + (new - weights_first)),
        10 * ((weights_first - old) + (new - rates_first)),
        p,
    )


def clock(f, expected):
    assert f() == expected
    samples = []
    for _ in range(101):
        t = perf_counter_ns()
        out = f()
        samples.append((perf_counter_ns() - t) / 1000)
        assert out == expected
    return round(median(samples), 1)


old = [base] * N
saved = list(map(explain, old))
for k in (4, 256, 2048, 4096):
    new = old.copy()
    new[:k] = variants * (k // 4)
    exp = list(map(oracle, new))

    def patch(changes):
        out = saved.copy()
        for i in changes:
            out[i] = explain(new[i])
        return out

    def full():
        return list(map(explain, new))

    def indexed():
        return patch(range(k))

    def scan():
        return patch(i for i in range(N) if new[i] != old[i])

    stale = [b if a[0] != b[0] else a for a, b in zip(saved, full())]
    print(
        k,
        [clock(f, exp) for f in (full, indexed, scan)],
        sum(a != b for a, b in zip(stale, exp)),
        sum(a[1:3] != b[1:3] for a, b in zip(stale, exp)),
    )
```

</details>

## 12. What belongs in the target model

### 12.1 Conclusions to carry forward and questions still open

**Supported by the evidence.** The analyst needs an executable comparison with an explicit basis and an inspectable result. Simple calculation, saved evidence, review and distribution have different costs and preconditions. A valid formula can still answer the wrong question. An exact closing-date test, the right role bindings and visible coverage are higher priorities than additional expression syntax.

| ID | Earlier finding retained | Refinement or new evidence here | What would break the proposed connection |
|---|---|---|---|
| K1 | [Calculation and integration](RESE-005_Calculations-integration-reconstruction-and-forecasting.md) separate an applicable method from numerical work. | Four table kinds hit the same generic refusal. An explicitly bound domain method succeeded. A correct-looking 160 can have different periods. | Converting any aligned table to unqualified rows to avoid the refusal. |
| K2 | [Analytical workspaces](RESE-016_Engineering-and-product-lessons-from-AppDock-and-its-pilots.md) should return to a saved question. | A reader can rerun a selected calculation while lacking evidence of what was issued. A saved claim needs its own binding. | Opening the latest table in place of the cited copy. |
| K3 | [Harmonised editions](RESE-017_Harmonised-Universe-editions-and-portable-analytical-execution.md) separate semantics from execution. | Three routes agreed on all five controlled selections. Two-source alignment requires an explicit relation even after unit checks. | A faster executor that returns the same level but loses a requested factor, boundary or proof. |
| K4 | [Economic selection](RESE-018_Economic-search-and-series-selection.md) should return a resolved choice. | Consume series, role, frequency, basis, expected members, exact supports and selection policy. Resolve again only on a requested refresh. | Repeating a search string after a new near-match appears. Ask for the missing choice instead. |
| K5 | [Revision impact](RESE-019_Release-calendars-and-revision-impact.md) needs registered downstream dependencies. | Return operand-level differences, membership changes, evidence-only changes, truth and magnitude checks and unresolved text. | Without a registered citation, flag possible exposure at the document level. Avoid claiming exhaustive sentence detection. |
| K6 | A forecast can remain independent of live facts. | Pass the exact derived measure, method, use, vintage, explicit assumptions and result. Keep the 150 issue, both scores and any manual override distinct. | If the forecast consumer supports only a number, transfer it as labeled context. Defer automatic recalculation and scoring. |

These results reinforce the scientific requirements for actual interval coverage, distinction between reference dates and availability, explicit weights, common populations, precision and independent evidence. They narrow the proposed quarterly promise at its first failing implementation boundary. They also show that a **factor explanation can change while the result, sign and printed sentence remain numerically identical**. A comparison of totals cannot protect a statement about its components.

### 12.2 A first useful set of operations

1. **Start with a short approved menu.** Select named observations, convert verified scales, choose a close or exact lag, recover a quarter, sum a complete window, subtract, calculate a guarded ratio, growth or share, form a weighted mean and show additive contributions. Include a difference between releases. Make the order of roles, exclusion count, unit and time basis visible before execution.
2. **Allow bounded edits.** Combine admitted, typed outputs with arithmetic and explicit decimal constants. Show a readable expression and a preview of the resolved operands. Support named reusable steps, unit propagation, revision comparison, an explanation of refusals and a test example. Fixed templates are enough when the only choices are period, region and accepted method.
3. **Use a notebook for open analysis.** Try a new decomposition, unfamiliar lag policy, simulation or counterfactual. Preserve inputs, assumptions, environment, cells and independently checkable output when a result leaves that session. An arbitrary cell cannot silently become a trusted shared method.
4. **Create a subject method when interpretation becomes reusable.** Source hierarchies, changing classifications, cross-date population rules, protected totals, specialized weights and adjustments requiring external evidence warrant a named owner and testable qualifications. Promote only after review against examples that can reject the wrong rule.

A first release can omit general code execution in the editor, a universal query language, automatic causal narratives, always-on services, new database engines, maps and a dedicated factor-chart service. A table with input drill-down, a contribution column and a bound quotation already answers the principal question. If the audience only consumes a fixed, reviewed workbook, prioritize a retained copy with cell explanations. If a team repeatedly codes the same admissible transformation, a named method with reusable tests is cheaper to review than many copied notebooks. Measure actual repetition and reader failures before expanding the editor.

### 12.3 Ownership and boundaries

| ID | Owner | Responsibility in the proposed route | Without that component or capability |
|---|---|---|---|
| O1 | Stratbox and the relevant statistical domains | Observation meaning, temporal and dimensional relations, calculation, attribution conventions, qualification, restrictions and explanatory evidence | Direct use still works with adequate supplied operands. Insufficient semantics limit the claim. |
| O2 | Engine when used | Resolve authorized resources, bind work, schedule, reuse, retain, track impact and recover a known outcome. Enforce scope before a read or a write. | Local foreground calculation can return to its caller. No durable background continuation or shared decision is promised. |
| O3 | Desktop, browser, mobile and notebook clients | Capture intent, preview bindings, preserve state, show limits, support drill-down and record the cited span | A permitted reader may open an extract. Editing, refresh and evidence access depend on actual grants. |
| O4 | Forecast | Own authored values, assumptions, linked formulas, manual changes, approved issues and scoring policy | An unlinked document still opens. Failure to resolve an optional actual leaves that link pending. |
| O5 | Resource providers | Report actual capabilities, identities, permitted views, read consistency and write receipts within their scope | An unavailable proof cannot be replaced by a success flag. Use a permitted alternate copy or report reduced capability. |

The tested fact loader resides in the present forecasting implementation. It checks an accepted dataset reference, selection, period end, numeric status, unit and scale. The period-end check by itself cannot certify availability at a historical decision. The proposed extractable Forecast package starts at `src/stratbox_forecast/` with the same import after separation. Keep its originals and records apart from factual storage. A derived actual is optional. A user override retains author, reason and the overridden calculation. A separate approved, fully harmonised forecast subset may enter Universe with an explicit forecast role. Failure of that transfer leaves the issued forecast intact.

**Decisions reserved to the owner.** Choose who endorses shared methods, which cross-release and lag policies may be preapproved, whether the symmetric chart is the default, how much operand evidence may be retained and who can replace an issued narrative. Seek an explicit policy for a claim that remains true after an evidence-only revision. The recommended default retains the historical text and asks for review of current reliance when the material premise changed.

### 12.4 Consolidation and falsification

Each row describes a candidate for later review. The scientific condition explains the recommendation, WHAT states the observable promise, HOW gives the mechanism, Architecture names the responsible parties and LLD identifies a discriminating check. These are research findings and proposals.

| ID | Science | WHAT | HOW | Architecture | LLD acceptance or rejection example |
|---|---|---|---|---|---|
| Z1 | A difference isolates Q2 only with compatible coverage, reset and earlier basis. | See the actual quarter or the blocking premise. | Expand native supports and validate before relabeling. | Statistical method and domain | Reject 29 June for full Q2 and require proof of the earlier subtotal even for 30 June. |
| Z2 | Equal dimensions cannot establish an economic identity. | Understand eligible operations on a selected table. | Dispatch a named method or carry proven properties through projection. | Domain and calculation library | Refuse an unbound native role. Preserve a legitimate bound calculation giving 50. |
| Z3 | Unit, calendar, grain, precision and population determine the meaning of an expression. | Trust a supported formula and recognize its limits. | Bind typed operands, exact constants, expected keys and row states. | Statistical library and editor | Million-to-billion rescaling preserves +10. An unconverted currency or duplicate fails. Zero division yields no numeric answer. |
| Z4 | Comparison of releases differs from movement between dates. | See why the leader reversed. | Keep publication time, information time and observation time distinct. Follow the signed operands. | Statistical library and Engine | March correction changes G by −30 while revised Q1 to Q2 movement in A is zero. |
| Z5 | Interaction depends on order and counterfactual availability. | Choose a defensible decomposition or a range. | Expose both paths, common support, residuals and optional symmetry. | Statistical method owner | R2 must reconcile to +2.9 once. Missing entrant history cannot produce a unique symmetric split. |
| Z6 | A component's growth, contribution and net share have different denominators. | See units and undefined cases beside each figure. | Preserve base total, net change and partition proof separately. | Statistical library and client | For 66 and 34 show +6 and −6 pp with no net shares. |
| Z7 | Native dates and allowable lags determine a two-source ratio. | Identify the particular resident base and its availability. | Choose both dates explicitly and retain each cutoff check. | Cross-source method and resource reader | Reject a January count under a same-date requirement. Under the declared lag, 60,000 becomes 62,500 only after revision. |
| Z8 | Equivalent arithmetic does not imply equivalent proof. | Use the shortest sufficient route and reopen the same selected basis. | Bind direct observations, records or a pin to one logical request. | Statistical library, Engine and providers | Missing C prevents full coverage. A subset can still support the exact A−B calculation. |
| Z9 | A result, its method and the issued assertion can change separately. | Reopen the earlier text and try a private alternative. | Freeze definitions, calculations, displays and cited spans with separate rights. | Author, custodian, editor and client | H5 permits arithmetic but cannot verify B. H8 allows refresh without historical replay. |
| Z10 | Same totals can conceal changed explanations. | See which factors or evidence need review. | Track dependencies on membership, operands, methods, controls and evidence. Compare selective and full outputs. | Engine and method owner | S2 keeps 8.4% but invalidates “both fell”. S3 changes proof only. |
| Z11 | An issued forecast and its verification target are distinct. | Keep the forecast and compare scoring vintages. | Pass a typed actual with provenance and a role. Keep overrides distinct. | Forecast and optional fact reader | Preserve 150 on disconnection. Score −10 and +20 under the stated convention. |
| Z12 | Disclosure is a property of the released combination. | Understand what can be viewed, checked and shared. | Check joint inference, permission, scope and actual receipt. | Resource authority, Engine and client | If B must remain secret, prevent its recovery from A and the signed gap. |

Keep local timings, the adversarial grids, trial scripts, transient diagnostics, exact experimental revisions and untested interface assumptions in research. A maintained promise should contain the applicable reasoning and counterexamples independently. The next decisive evidence would be a fresh reader using the intended client on a real recurring assignment, with a stale quote, equal totals and one inaccessible input.

## 13. External evidence

Checked on 30 December 2026. All numerical examples are synthetic or reconstructed from public test fixtures. The external references support limited methodological or software claims.

1. **S1.** The IMF [Monetary and Financial Statistics Manual and Compilation Guide](https://www.imf.org/-/media/files/data/guides/mfsmcg-final.pdf), chapter 5, table 5.1 and paragraph 8.120, connects opening and closing positions through transactions, valuation and other volume changes. This justifies retaining an unexplained residual after deducting FX. It cannot identify the fictional portfolio's gross advances.
2. **S2.** Microsoft’s [SUMPRODUCT documentation](https://support.microsoft.com/en-us/excel/functions/sumproduct-function) describes the equal-size requirement and treatment of nonnumeric array entries as zero. Section 3 therefore checks the eligible numeric population before applying this function to rates and weights.
3. **S3.** [XlsxWriter formula results](https://xlsxwriter.readthedocs.io/working_with_formulas.html) explains that the writer can supply a cached result and request later recalculation. W2 uses an intentionally stale supplied value. The experiment makes no claim that an interactive Excel session would keep it.
4. **S4.** [openpyxl formula handling](https://openpyxl.readthedocs.io/en/stable/simple_formulae.html) explains why inspecting a stored formula with this reader does not evaluate it. Independent arithmetic was necessary in the workbook comparison.
5. **S5.** The ECB [interest rate data description](https://data.ecb.europa.eu/data/data-categories/2045019/data-information?filterType=basic&filtersReset=false&layerType=DL&pageNum=10&pageSize=10&searchTerm=&selectedAdvTab=&showDatasetModal=false&sort=relevance) specifies volume weighting within instrument categories and distinguishes new business from outstanding amounts. It illustrates the need to identify the weight population. The two-factor allocation is derived in section 6 and is not attributed to the ECB.
6. **S6.** Eurostat's [population glossary](https://ec.europa.eu/eurostat/statistics-explained/index.php?title=Glossary%3APopulation) distinguishes a 1 January count from an annual average based on consecutive January counts. Section 7 uses a separately defined opening-population benchmark. Other publishers and uses may require other denominators.
