# Calculations, integration, reconstruction and forecasting in Stratbox

**RESE-005 · 28 December 2026 · Research · Statistical inference, economic periods, joint evidence, retained calculations and forecast vintages**

**A number in Stratbox should say who supplied it, what was done to it and which conclusions the evidence permits.** In a controlled experiment, a forecast with a January cutoff accepted a correction dated February. It reproduced the resulting 132 exactly, including after reopening and export. Selecting the January publication first gave 110 under the same growth assumption. The core already has a method for making this selection. The tested forecast interface can accept either answer without requiring the selection to match its cutoff.

This study examines the public core at Git commit `10de3f152f6006d5a447f3b1bd696138a5a0dfa9`. It separates implemented behaviour, local experiments, observations from archived publications, independent arithmetic and proposed design. The proposed common model lets a calculation use the smallest sufficient set of evidence, preserves uncertainty through further work and makes an integrated database optional. The model and the acceptance criteria are research recommendations. They do not change the product or establish the historical release dates of archived files.

## Contents

1. **What the results justify** — Decide which guarantees survive a change of arithmetic, route or date.
2. **How a consumer can recognise a result** — Separate reported amounts, derived values, constraints, estimates, assumptions and forecasts.
3. **Which decisions belong to each calculation** — Map the twenty-one domain calculations and the shared density method to their actual responsibilities.
4. **How economic time determines arithmetic** — Choose the right rule for a stock, flow, cumulative total, index, share or growth rate.
5. **How missing observations change a route** — Compare direct annual conversion and conversion through quarters across every monthly availability pattern.
6. **When integration adds evidence** — Follow office density from two records through independent reuse, model derivation and publication.
7. **Which operands determine agricultural credit** — Check a zero coefficient, the principal balance, three currency scopes and eight actual workbooks.
8. **What reaches the four economic books** — Reconcile published cells, calculated national rows, tax registers and the separate macro scenario.
9. **How linked reconstruction changes the meaning of a value** — Follow the SORS inputs, constraints, rounding, selection and admissible downstream operations.
10. **Where reconstruction loses a guarantee** — Distinguish a retained-content failure, numerical tolerances and the checks on reopened tables.
11. **How historical data enter a forecast** — Trace a late correction through revision selection, acceptance, editing, sealing, replay and Excel.
12. **Which information set a consumer can claim** — Define policies for reports, historical analysis, exact replay and evaluation of forecasts.
13. **How to build and reuse an analytical result** — Specify the common decisions, method-specific evidence, failure outcomes and recomputation rules.
14. **How to reproduce and challenge the findings** — Identify the test boundaries, fixtures, alternative explanations and independent checks.
15. **What is ready for consolidation** — Separate durable findings, proposed decisions and questions that still need evidence.
16. **External evidence** — Identify the precise economic and statistical claims supported by independent sources.

## 1. What the results justify

### 1.1 The answer changes with the question

One analyst wants the total amount of new agricultural credit in the third quarter. Another wants the debt outstanding at its close. A third wants to know what could have been forecast about the quarter in July. All three can start from books bearing the same dates. Each needs different evidence.

In the archived example, July, August and September issuances add to RUB 935.267 billion. The corresponding closing debt is RUB 5,545.135 billion. Its reporting date is 1 October. A release carrying either amount may have appeared later. The quarter label answers a question about economic time. It cannot date the arrival of the information. Even the label “agricultural credit” requires explanation. The Bank of Russia publishes industry components. Stratbox chooses the combination used here.

| ID | Finding and status | What a consumer can conclude | Limit |
|---|---|---|---|
| F1 | **Observed.** A validated late history changed the forecast by 22 at a fixed 10% growth assumption. | Exact editions support replay. Historical eligibility needs its own check. | Controlled dates, amounts and validator. No assertion about an actual published forecast. |
| F2 | **Observed.** Explicit publication selection and a closed local history cut each returned the earlier value in the controlled pair. | Use the existing revision mechanism before calculating. | A caller can supply a different selection or cutoff. The two clocks can disagree. |
| F3 | **Observed.** For 1,792 of 4,096 monthly availability patterns the full annual cumulative flow was available while four quarterly increments could not all be formed. | Request the operands required by the question. | Calendar reset, comparable totals, fixed definitions and a closed year. |
| F4 | **Observed.** Office density agreed directly and through an integrated snapshot. A change to one territorial correspondence removed the match on both paths. | One relational check can serve both routes. | The integrated result adds evidence and columns. A calculation label alone cannot define a new formula. |
| F5 | **Observed.** All 3,456 APK amounts in 36 sheets agreed with separate cell arithmetic. In controlled cases a fifth, zero-weight input determined whether a regional amount could be used. | Store the control dependency even though it cancels algebraically. | Agreement checks the chosen definition on the selected books. The definition remains a project choice. |
| F6 | **Observed.** A zero at publication precision and an exact zero survived a controlled table round trip as different claims. A small solved case failed before retention. | The table representation has useful distinctions. End-to-end retention needs further work. | No full-scale SORS solution was certified in this study. |
| F7 | **Observed.** A ratio of 1.5 and a ratio with an undefined value both passed through compatible stock inputs with complete source assessments. | Ratio arithmetic, membership of a subset and the existence of a numerical answer are separate tests. | Method-level input experiment, without a population-inclusion certificate. |
| F8 | **Proposed.** A reusable result should expose a compact answer plus the supporting relation, evidence and limits. | A spreadsheet can remain simple while the same answer remains auditable by a machine. | The minimum evidence depends on the next action. |

### 1.2 Three principles explain most of the differences

**1.2.1 Preserve the source assertion.** When a publisher reports 100, preserve the original token, units, scope, issue, revision and location. A second row can assert a converted amount, an accepted ratio or a reconstructed interval. A consumer should be able to ask whether a publisher actually printed the resulting number. Moving it to `records`, `universe` or `wiki` supplies no answer by itself.

**1.2.2 Decide applicability for a particular operation.** A compatible pair of balances may support a ratio. A share also needs evidence that one population belongs to the other. A monthly change requires a calendar predecessor. A change between two named observations can span a gap. The distinction belongs in the requested operation and in the result. Calling every input “aligned” cannot settle those relationships.

**1.2.3 Carry the conditions that can change the conclusion.** Some dependencies supply numbers. Others decide eligibility, impose constraints, establish that a previous value was superseded, or specify which alternatives were considered. When a control fails, the old arithmetic can remain correct and the old entitlement to use it can expire. When a later correction appears, a frozen forecast can remain reproducible while a retrospective report changes.

### 1.3 Which future model is proportionate

The strongest practical candidate is a common way to request, check and explain a calculation, with specialised implementations for its mathematics. A two-column division should stay cheap. A coupled reconstruction needs a constraint model. A forecast needs authored choices, a fixed information set and evaluation rules. Common evidence lets the three exchange results without forcing a division through a solver or every spreadsheet through a permanent database.

For a new source, the first engineering question is which distinctions it adds. A second stock source can often reuse the existing calendar and arithmetic after proving its perimeter. A new weighted index needs a base, weights and linking rules. A new reconstruction may need a dependency graph that spans a whole publication. Extending an existing mechanism is justified only when these differences remain visible to the next consumer.

## 2. How a consumer can recognise a result

### 2.1 One observation can support several kinds of statement

An observation has a subject, measure, period, unit, perimeter and other dimensions. Multiple assertions can address that same coordinate. A publisher may withdraw a value and give a replacement. A model may estimate the hidden amount underlying an old rounded figure. A forecaster may have entered a different number for that period before the release. All are useful if the question identifies which assertion it needs.

| Code | Kind of statement | Example | Minimum supporting evidence | What it may establish |
|---|---|---|---|---|
| PUB | Publisher assertion | An amount printed in cell R4, a reported zero, a withheld cell | Issuer, issue and edition, coordinate, token, meaning and resolution | What was reported in this edition, including the status of an absent amount |
| REP | Equivalent representation | Millions converted to billions or a period label translated under an approved calendar | Original assertion and a reversible or qualified transformation | The same reported quantity expressed differently, with original precision |
| CAL | Deterministic calculation | Sum of three disjoint flows or a debt share | Exact roles, admissible relationship, formula, scale, support and controls | A function of the selected inputs, at their justified precision |
| INT | Integrated assertion | A mapped fact supported by two agreeing records | Model, rule of correspondence, selected and competing observations, decision | What the named model accepted, with any unresolved restrictions |
| BND | Feasible range | A regional value lies in a half-open interval | Constraints, units, endpoint attainment, assumptions, feasibility and proof status | Bounds under the stated model, possibly without a point |
| IDN | Identified result | Every feasible solution rounds to 100 | BND evidence plus the identification criterion, precision and method | A unique published-scale answer, or a separately established point |
| SEL | Selected solution or estimate | A feasible representative chosen among several possible answers | Alternatives, objective or selection rule, assumptions and remaining range | A reproducible choice. Its value need not be uniquely implied. |
| ASM | Authored assumption | An entered annual growth of 10% | Authoring decision, scenario, unit, period, revision and authority | A premise for a scenario |
| FC | Conditional forecast | Next year's lending of 110 | Frozen history, cutoff policy, assumptions, rules, scenario and decision history | A result conditional on those premises and information |
| GAP | Qualified absence of an answer | Missing February, withheld denominator or incompatible boundary | Requested coordinate, failed condition, available operands and reason | Why a particular answer cannot be given, and what could resolve it |

These codes are analytical shorthand in this study. A single enumeration would be too restrictive. A forecast can depend on an integrated reconstruction of published data. A calculated sum can be exact as a sum of published tokens while the underlying economic total remains uncertain. A reconstruction can be point-identified under an assumption shared by all its inputs. Keep each axis independently queryable.

### 2.2 A compact answer for people and an inspectable basis for machines

A useful display for the quarterly example would read **935.267 billion rubles · calculated · July–September 2026 · Russia**. The first drill-down would show the three monthly amounts, the definition of APK and the reporting dates. A deeper view would show each source cell, the control on the agricultural subcategory, the selected currency scope and the dates used for eligibility. A short label should survive a copy into another table. A linked audit should survive a request to reproduce the result.

| Code | Question an interface should answer | Value in the example or a useful negative answer |
|---|---|---|
| Q1 | What is measured? | New lending under the specified industry definition, all currencies, national row, RUB billions |
| Q2 | Who asserted this level? | The source supplied the industry amounts. The project combined them and summed the months. |
| Q3 | What did the method require? | Three disjoint monthly intervals, four numerical roles per month, the regional child control and an eligible national row |
| Q4 | What is known numerically? | The sum of published-scale inputs. Extra display digits do not increase source precision. |
| Q5 | What could change the result? | A replacement worksheet, failed control, changed measure definition, revised mapping or choice of information set |
| Q6 | Which uses have evidence? | Retrospective reporting on the selected archive. Real-time September availability remains unproven. |
| Q7 | What is missing? | Earlier and later periods required by the wider book. The quarterly cell has its own complete set of operands. |

The minimal display should vary by risk of misunderstanding. A source number and a unit conversion may share a visible label with an accessible scale note. A model-selected representative needs an explicit qualifier next to the number. If an export cannot carry a necessary qualifier, the safe choices are an associated column, a visibly separate block, an attached table or a refusal of that particular export. An unlabelled scalar is inadequate where replacing a bound with a point could change a decision.

### 2.3 Four zeros and two blanks that behave differently

| Code | Stored or visible state | Correct response to a subsequent calculation |
|---|---|---|
| Z1 | Explicit zero units in a counted population | Include the zero when the population, observation rule and completeness are established. |
| Z2 | Zero rounded to a publication step of one million under the SORS convention | Preserve the feasible interval. An underlying positive amount remains possible. |
| Z3 | Zero from a model equality | Retain the equality, assumptions and tolerance. Separately identify whether equality is mathematical or numerical. |
| Z4 | A nonzero value formatted to zero in Excel | Compute from the stored value. A screenshot cannot establish a zero. |
| BL1 | Absent or suppressed amount | Preserve the source status. Completion by a subtotal requires explicit permission and sufficient evidence. |
| BL2 | No defined result, such as division by zero | Preserve the operands and the mathematical reason. Reacquiring identical files cannot fix the denominator. |

A zero numerator divided by a positive confirmed denominator is a valid zero. A zero denominator makes the ratio undefined even with a zero numerator. An interval whose denominator may be zero blocks an unconditional finite ratio. A missing comparison base is a lack of information. An application can show these cases as blank in a compact grid only if it preserves a way to distinguish them.

### 2.4 Evidence can weaken without any arithmetic error

Suppose a monthly table stores 100 with `value_status=derived`. In one case it is a sum of observed units. In another it is the only compatible rounded value for a continuous amount. In a third it is a selected feasible representative. Converting all three to billions is valid. Comparing all three to a hard threshold at exactly 100 has different answers. For a quantity in [99.5, 100.5), the proposition “at least 100” remains undecided. The value 100 is sufficient for a comparison of publication buckets only.

The engineering consequence is that the origin, the numerical statement, the assumptions and the requested use must remain separable after conversion. The calculation that consumes a result may need less evidence than the calculation that originally produced it. It may also need additional evidence that the first calculation never had reason to establish.

## 3. Which decisions belong to each calculation

### 3.1 The public catalogue contains different kinds of commitments

Reading the objects returned by `actions.catalog.domains.load_domains()` gives 21 domain calculations and one neutral calculation. The 21 comprise 15 declared in scientific mode, four with native proof and two explicitly unsupported. The neutral entry adds one scientific calculation. The 22 entries have 44 command bindings. Two reconstruction targets each use twelve bindings. The other twenty targets use one each. Command count therefore measures neither the number of financial models nor coverage of real releases.

| ID | Owner and calculation identifiers | Decision at that boundary | Evidence in this study |
|---|---|---|---|
| C01 | `fns.register_subtotals` | Use an existing reported member when available under the profile. Otherwise require an approved identity and admissible parts. | Executed subtotal, protected values, negative edits and cold reading |
| C02 | `fns.stock_change` | Difference of comparable snapshots. The measure answers a question about net stock change. | Executed scientific profile, compared temporal prerequisites |
| C03 | `fns.stock_share` | Compatible stock ratio with a separate obligation to establish subset membership | Executed profile and denominator controls |
| C04 | `minfin.nwf.liquid_assets` | Bind total and other assets to the same fund, stock date, RUB scale and formula | Inspected domain contract and qualification path |
| C05 | `minfin.nwf.changes` | A one-month calendar lag between stocks | Executed profile checks |
| C06 | `minfin.budget.ratios` | Matched flow coordinates from the same release, compatible scale, unit and budget perimeter | Executed profile checks |
| C07 | `minfin.budget.period_flows` | Recover a period flow from consecutive cumulative amounts on an established basis | Executed fiscal deaccumulation and rejection cases |
| C08 | `minfin.budget.changes` | Compare equal accumulation windows a year apart | Executed profile checks |
| C09 | `rosstat.index_growth` | Interpret a native percent index under its own comparison basis and scale | Executed positive, missing-definition, wrong-unit and wrong-scale cases |
| C10 | `cbr.corporate_lending.debt_apk` and `cbr.corporate_lending.issuance_apk` | Select debt, overdue or issuance, currency scope, controls and APK or LPK expression | Executed controlled cases and independent checks of real APK books |
| C11 | `cbr.forms.f101.model`, `f102`, `f123`, `f135`, `f802` and `f805` under the same prefix and suffix | Bind selected bank fields to the appropriate model and the definition of its inputs | Catalogue and method contract only. No independent certification of these six models. |
| C12 | `cbr.forms.f134.model` and `cbr.forms.f803.model` | Keep published-field access separate from a financial model awaiting qualification | Explicitly unsupported calculation declarations |
| C13 | `cbr.sors` | Recover jointly constrained values and bounds on the corporate portfolio | Executed small solver, interval cases and controlled table inverse |
| C14 | `cbr.sors.crosswalk` | Compute what survives the admitted mapping scenarios under separate assumptions | Selected mapping, closure and solver tests. No broad publisher run. |
| C15 | `regional.stationary_offices_per_100k` | Couple two source domains on a dated reporting perimeter | Executed direct, integrated, derived and product routes |

Frank RG has no calculation entry in this domain census. A recognised table therefore supplies no universal approval for growth, a territorial sum or a share. A consumer can still request arithmetic once it establishes the requisite meaning. The general time-series operations, workbook-specific projections and forecasting rules also exist outside the twenty-one domain entries. Counting the entries as the total number of possible calculations would miss those mechanisms.

### 3.2 A formula has several owners at different points

The standard calculation commands delegate to `core.commands.calculations` and the mechanisms in `shared.data.datasets.calculations`. Targets can specify a relation or bind an entirely different domain method. The generic formula adapter rejects a native `StatisticalTable` that would require domain interpretation. That boundary protects rules such as the cancelled agricultural operand and the register's protected fields.

| Code | Decision | Current illustration | Proposed responsibility |
|---|---|---|---|
| D1 | Which observation exists? | A register profile identifies reported members, a bank parser identifies the worksheet. | Source family and interpretation method |
| D2 | Which attributes are comparable? | Geography, period, grain, measurement unit and source definitions enter the assessment. | Common property checks with family-specific proofs |
| D3 | What relation must hold between these roles? | A same-release budget ratio, a nested industry, two territorial populations | Author of the named calculation, possibly shared between domains |
| D4 | How should the numbers be combined? | Decimal division, a calendar window, a linear expression or a joint feasible model | Reusable arithmetic for equivalent operations, specialised method for specialised mathematics |
| D5 | Can the result be relied on here? | A runtime checks accepted inputs and qualifications. A consumer checks coverage, admissible use and cutoff. | Acceptance service and the named consumer, each within its own scope |
| D6 | Which physical form should survive? | A transient dataset, independent records, a model snapshot, a workbook or a sealed forecast | Requested retention policy and the relevant storage owner |

The distinction is observable in `test_lifecycle_science`. Compatible numerical rows with caller-supplied descriptions can yield a derived dataset whose applicability passes while the accepted occurrence lacks scientific claims. The qualified path starts with an actual, bound validation of the exact operands. Acceptance records who established the claim and with which proof. A successful function call, a content identity and a scientific qualification answer different questions.

### 3.3 Where a general method stops

For the National Wealth Fund, the identity “total assets less other assets” looks like ordinary subtraction. The domain method checks its operand names, an as-of stock, the national fund perimeter, an explicit date, RUB at a scale of one billion and evidence. The method records whether qualified input authority exists. An analyst can subtract two balances with a calculator without establishing that either is a component of this fund.

For a bank form a correct model depends on subject selection, field definitions, the model's actual mapping, applicable dates, omitted inputs and possible bank adjustments. The presence of a typed DBF or a usable CSV settles the physical question. A reviewed model and an accepted result settle additional questions. The unsupported declarations for F134 and F803 are positive evidence of an intentional limit. Treating every registered formula as callable for every source would remove that distinction.

A new consumer should therefore ask for the exact capability it needs. If it only requires a displayed source field, it should avoid unrelated model work. If it requires a financial measure, the same source field alone is insufficient. A route can be adequate for one request and blocked for the other.

## 4. How economic time determines arithmetic

### 4.1 The closing label does not determine the operation

A stock is measured at an instant and a flow over an interval [E1]. The interval over which a percentage compares two quantities adds a further dimension. The same 31 December label can designate a closing balance, December's flow, a cumulative annual flow, a comparison with November, a comparison with the previous December or an average over twelve months.

The calendar mechanisms in `shared.time.aggregation` and `shared.data.period_conversion` operate on one homogeneous, revision-resolved series. The caller must establish the definition, period boundaries, perimeter, units and revision basis. `PeriodConversion` selects a rule and output bounds. `aggregate_period` records the actual operand dates and missing positions. `convert_series` validates the typed series, changes the resulting kind where appropriate and propagates the assessment and lineage.

| Code | Measure and required support | Quarter | Year | One month missing | Meaning of zero |
|---|---|---|---|---|---|
| T1 | Stock or point-in-time rate with dated closing convention | Value at the exact quarter close | Value at the exact year close | Missing interior month need not matter. Missing close prevents this answer. | Observed zero stock or rate at that instant |
| T2 | Additive, disjoint period flows on one basis | Sum the three component months or use a published quarter | Sum twelve months or four complete quarters, or use a published year | Component sum unavailable unless a separate complete basis exists | Valid zero flow. Signed flows can offset. |
| T3 | Cumulative additive flow from a known reset | Subtract the preceding closing cumulative total, with a special first period | Use the closing cumulative total for the whole matching year | Missing interior month can be irrelevant. Missing required boundary blocks that increment. | Total since reset is zero. Individual signed increments may be nonzero. |
| T4 | Index with base, reference interval, construction and weighting | Use a directly matching figure or a documented linking or weighting rule | Use the matching annual figure, a valid full-year comparison or an authorised reconstruction | Missing link blocks that chain. A separate direct comparison can survive. | Base-100 index of zero means a complete relative fall on a positive base. Index 100 means no change. Native missing codes take priority. |
| T5 | Share with an inclusion relation or another explicitly defined ratio | Rebuild from compatible quarterly operands or matched closing stocks | Same logic on annual support | Missing numerator or denominator blocks the affected aggregate unless an independent pair exists | Zero if numerator is zero and denominator is positive. Undefined at zero denominator. |
| T6 | Relative growth with matched current and base levels | Compare like quarters or chain consecutive nonoverlapping growth factors | Compare like annual measures or compound an admissible sequence | Missing intermediate month can spare an endpoint comparison while breaking a chain | Equal nonzero levels give zero growth. A zero base gives no ordinary relative growth. |
| T7 | Weighted average with declared weights and exposure | Sum weighted values and divide by the sum of weights | Recombine using complete exposure totals | Missing positive exposure invalidates the complete average. A genuine zero weight needs a rule. | Positive total exposure can yield an average of zero. Zero total weight gives no mean. |

### 4.2 Stocks and net changes

Let `S(t)` be a stock measured under one stable definition. Closing a quarter requires the end point. Its net change is `S(t1) − S(t0)`. The two dates define the interval for the change. Recording that difference as another stock would make a later “take last” operation wrong. The generic change method marks an absolute stock difference as `net_change` and carries the baseline and its reference.

If opening debt is 1,000, closing debt 1,050 and new credit 300, the change is 50. Repayments, write-offs, exchange-rate revaluation, reclassifications and other adjustments together reconcile the remaining movement. These two balances alone cannot tell the user that only 50 was issued or that exactly 250 was repaid. The same issue arises with two snapshots of registered firms and the number of registrations or exits.

A source date on the first of a month can support a closing convention for the preceding month. The product needs an explicit rule, including how to handle a change of publication calendar. A missing 1 October observation cannot be silently replaced with 1 September for a September close. A separate “last available” display could be useful if it retained the true date and age.

### 4.3 Period flows and cumulative flows

For disjoint flows `10, 0, 20` the quarter is 30. Substituting a missing observation for zero leaves two published operands worth 30 and an unknown quarter. Returning 30 as the quarterly result would turn observed coverage into an assumption. If the publisher also supplies the complete quarter, retain it as an independent assertion. The monthly gap persists.

For cumulative flows `C(t)` with a January reset, the second quarter is `C(June) − C(March)`. Given March 60 and June 150, the result is 90, even if May is absent. A monthly breakdown still needs the relevant adjacent endpoints. When March is restated to 65, the apparent second-quarter value becomes 85 only if June is comparable on the new basis. A later year-to-date edition may also restate June. A difference across incomparable vintages mixes revisions and flows.

The common period converter can request the two quarter boundaries directly. `calculate_flow` instead produces a sequence of period flows under a declared monthly or quarterly cadence. It validates the reset and predecessor chain. A gap can block that request despite an independently answerable quarter. The two algorithms serve different questions. A planner should use the first when the exact quarter is requested and its prerequisites are proven. It should use the second when the required output includes every increment.

The Ministry of Finance illustrates a further boundary. A publication may present January through September. That amount is useful as reported even when no isolated third-quarter figure is known. The economic book preserves the native fiscal interval. A column whose heading ends in September does not authorise a quarter-only calculation. For a budget starting in another month, an unknown reset or lifetime cumulative registrations, the January shortcut has no general justification.

### 4.4 Indices, growth and rates

A native percent index of 105 against the same month of the previous year gives a growth rate of 5% on that basis. `rosstat.index_growth` guards the applicable percent unit and scale. The derived quantity must preserve the comparison base. A ratio of 1.05 under a different convention requires a different transformation. A level already expressed as growth must never have 100 subtracted a second time.

Three consecutive month-on-month percent indices 102, 99 and 103 give a chained change of `1.02 × 0.99 × 1.03 − 1 = 0.040094`, or 4.0094%. Three year-on-year indices over the same months have overlapping comparison spans. Multiplying them has no equivalent interpretation. A quarter against the same quarter a year earlier generally needs the appropriate underlying levels or the publisher's weights. A December-to-December price change and a comparison of annual average price levels can legitimately diverge [E2].

The generic `ratio` period rule preserves a native comparison interval. It does not divide two series or invent coarser-frequency weights. The `year_to_date` rule admits an eligible December full-year index or ratio. A `difference` requires an additive flow basis. The regional workbook tests confirm that a month-on-month index is absent from the annual position while the corresponding full-year year-to-date index is retained.

For generic change, `calendar_lag_months` demands a calendar pairing when declared. Without an explicit lag, consecutive available observations can be paired. A January-to-March change can therefore exist when February is missing. Label it with its actual endpoints. A monthly growth contract would need a one-month lag. In a year-on-year calculation require the matched periods and the same accumulation window where applicable. A leap-day policy needs a named choice when exact dates differ.

### 4.5 Shares, averages and sign policy

If two periods have shares `1/2` and `9/98`, their simple average is approximately 29.59%. The pooled share of compatible disjoint flows is `10/100 = 10%`. Denominator weighting recovers it. That identity fails for repeated snapshots of the same population when the intended measure is a closing share. A regional density likewise requires a weighted ratio of disjoint component counts. An average of territorial ratios changes the estimand.

The stock share profile requires separate evidence for population inclusion. In a local method-level probe, two compatible stock rows with 150 in the numerator and 100 in the denominator gave a ratio of 1.5. With a zero denominator the row held `undefined` while the dataset assessment remained `complete`. The requested inputs were present. There was no quotient. A population-share consumer must separately inspect inclusion, sign and domain constraints. Passing a range test alone cannot prove inclusion even if a number lies between zero and one.

| ID | Controlled levels | Generic percent change | Forecast growth kernel | Implication |
|---|---|---|---|---|
| G1 | 0 to 100 | Undefined, `prior_zero` | `forecast.zero_denominator` | Show the absolute change and the missing relative result separately. |
| G2 | 100 to 0 | −100 in percent | −1 in ratio units | Convert once at the interface. |
| G3 | −100 to 10 | Undefined, `sign_change` | −1.1 in ratio units | A signed crossing needs a measure-specific policy. |
| G4 | −100 to −50 | −50 in percent | −0.5 in ratio units | An improving deficit and a declining positive balance require different descriptions. |
| G5 | 100 to 150 | 50 in percent | 0.5 in ratio units | Equal economic meaning can require different stored scales. |

These are arithmetic probes with controlled inputs. The generic settings explicitly select percent change. The stock change target itself declares absolute change. The forecast probe calls the arithmetic kernel with a named method, outside calendar admission. The experiment establishes the interpretation of the arithmetic branches, without suggesting that a negative loan stock is a valid forecast input.

### 4.6 Equality needs a defined numerical basis

Source units, calculation precision and display rounding answer different questions. For the density calculation the arithmetic profile uses 80 significant decimal digits and half-even rounding. The integrated verifier uses the same order, divide first and multiply by 100,000. Reassociating finite-precision operations can change the last digit. A long decimal is evidence about how division was executed. It says little about the measurement precision of the population.

Compare exact counts and finite source decimals in common units. Compare a ratio on the original numerator and denominator when possible. For estimates compare bounds, endpoint conventions, assumptions and tolerances. An Excel readback checks a representation with its own precision. Where two published aggregates differ, keep their native values and investigate scope, revisions, method and rounding before proposing a correction [E3].

## 5. How missing observations change a route

### 5.1 An exhaustive calendar experiment

For the twelve months of 2020, keep every date label and vary the presence of its value independently. This gives 4,096 patterns. Test the patterns on a closing stock, an additive flow and a flow cumulative since January. For a present month `m` the first two have value `m` and the cumulative input has value `m(m+1)/2`. An absent value is `None`. The input fixture declares a complete assessment, so any change in status comes from the requested conversion path. Section 14 gives the reproduction procedure.

The direct path asks for the annual result. The staged path asks for the four quarters and then the annual result. The staged cumulative path first takes quarterly differences and then sums the resulting flows. The annual direct difference has a January reset, so it only needs December. Each arithmetic result was checked against a separate presence test and an integer expectation.

| ID | Input and operation | Annual number directly | Annual number through quarters | Both numerical answers agree | Direct only | Neither |
|---|---|---:|---:|---:|---:|---:|
| M1 | Closing stock, `end` | 2,048 | 2,048 | 2,048 | 0 | 2,048 |
| M2 | Monthly flow, `sum` | 1 | 1 | 1 | 0 | 4,095 |
| M3 | Cumulative flow, `difference` followed by `sum` on the staged path | 2,048 | 256 | 256 | 1,792 | 2,048 |

No jointly available pair disagreed on its value. Every returned stock was 12 and every returned annual flow 78. None of the three routes produced a staged-only value. These are counts of constructed calendar patterns, with no statistical interpretation as probabilities of real gaps.

### 5.2 Why the four counts are predictable

**5.2.1 Closing stock.** Fix December as present. Eleven arbitrary bits remain, giving `2^11 = 2,048` cases. Both paths can obtain the closing value. All four quarterly closes are present in only `2^8 = 256` cases. In the other 1,792 the staged answer has a number and a partial assessment. The direct answer has a number and a complete assessment for the supplied annual request. The staged result inherited a broader coverage restriction.

**5.2.2 Ordinary flow.** All twelve bits must be present. The quarterly path partitions that same set into four disjoint triples. A missing component breaks both paths. A genuinely reported zero is still a present component.

**5.2.3 Cumulative flow.** Four quarterly increments require March, June, September and December. Their sum cancels the three interior boundaries when all are on one basis. December alone is sufficient for the annual cumulative amount. The 1,792 cases where the direct answer exists alone follow from `2,048 − 256`. The cancellation justifies the annual identity without inventing any missing quarterly pieces.

### 5.3 A number can be complete for the question and partial for its route

The typed converter introduced in `c8b89cad` on 17 December 2026 explicitly separated allowed rules by measure and downgraded the assessment when an output was missing. This provides a concrete explanation for the staged stock case. The intermediate series can be incomplete even when the final calculation has every required operand.

The stock result exposes a genuine design choice. One consumer asks whether a year-end balance is usable. Another asks whether a complete quarterly trail was available. A single status cannot accurately answer both. Clearing the inherited partial status would lose evidence. Applying it indiscriminately could block a well-supported annual answer.

The proposed remedy is to record at least three scopes. The **input scope** records the coverage of the supplied history. The **operand scope** records the exact positions required for the selected answer. The **delivery scope** records the full set the user asked to receive. A consumer requiring the complete quarterly trail can enforce that additional condition explicitly. A consumer needing only the year-end observation can ask for its own support while retaining the wider warning.

For example, consider March present, June absent, September present and December present. The second-quarter cumulative increment lacks June. The third-quarter increment also lacks June. The fourth-quarter increment remains computable. The annual cumulative amount is known. A planner that always requires all four quarters before producing any year would unnecessarily hide useful data. A planner that fills the missing increments with zero would manufacture a false trail.

### 5.4 Conditions for replacing one route with another

| ID | Proposed rewrite | When valid | Counterexample that blocks it |
|---|---|---|---|
| R1 | Replace twelve monthly flows with four quarterly sums | Same partition, definition, revision policy, units and rounding point | Publisher rebalances the official annual figure or revises only the quarterly table. |
| R2 | Replace a chain of closing stocks with the final close | Exact same reporting boundary and question limited to the final stock | User also requested all quarterly closes, or the end date is merely the last available day. |
| R3 | Replace the sum of cumulative increments with the matching final total | Common reset and compatible cumulative basis, with no request for missing increments | A budget boundary changes in July, or the source reports a lifetime total. |
| R4 | Replace averages of rates with a ratio of sums | Denominators are the intended nonnegative weights and the pooled measure is meaningful | Repeated population stocks, overlapping territories or a time-weighted rate with missing exposure |
| R5 | Reuse a derived amount for another product | Equal definition, controls, selected revisions, evidence strength and required precision | Four APK numerical operands without the regional child control |
| R6 | Reuse a current answer for a historical decision | Every dependency was eligible at the requested cutoff under the same policy | A mapping, source revision or selection criterion became available later. |

The low-cost operation is the one that satisfies all requested conclusions with the least additional work. This is a semantic restriction on optimisation. A shorter computation can change the evidence even when its decimal result is identical.

## 6. When integration adds evidence

### 6.1 What the office-density method actually measures

The shared calculation answers a narrow question. How many stationary offices are represented per 100,000 permanent residents in a named reporting perimeter on 1 January? The Bank of Russia supplies office counts. A regional population release supplies a count of persons. Matching their names is only the first step.

The formula is `100000 × stationary offices / residents`. The source office record is territorial. The population record must have the corresponding explicit reporting perimeter. The comparison method verifies the dated mapping for both. It requires a positive population, a reported count at unit scale, suitable stock basis, annual population frequency, exact measure date and evidence of the source token. A January average population would change the denominator's meaning. A nearby bank report date does not automatically pass this relation.

| ID | Component or condition | Consequence |
|---|---|---|
| O1 | Headquarters, branches and additional offices from 1 April 2022 | Three office components for a January 2024 request |
| O2 | Earlier observations additionally require cash desks outside the cash centre, credit and cash offices, and operating offices | Six office components before the classification change |
| O3 | Mobile units, representative offices and an already aggregated published total | Excluded from the stationary component sum |
| O4 | Same source issue cohort for required office components | Mixed releases or duplicated roles cause a gap |
| O5 | Dated correspondence by namespace, source identity and where relevant section or cohort | Ambiguous or unmatched mappings remain attributable |
| O6 | Exact annual population stock on the same perimeter and date | A zero, unknown, incompatible or missing denominator cannot enter this density |
| O7 | Integrated parents | Each accepted fact must still match its source observation, unit, value, time, entity and permitted role. |

For a January-only series the April 2022 change first affects the 1 January 2023 observation. A valid 2022 point and a valid 2023 point do not by themselves establish that the classification change has no effect on a growth comparison.

### 6.2 Follow the same request through three storage choices

In a temporary offline space, a controlled territorial office CSV supplied three counts of 10 for Adygea on 1 January 2024. The synthetic population bulletin yielded 501 residents. This intentionally small population makes the numbers easy to check. It conveys no estimate of the region's actual density. The independent expectation is `3,000,000 / 501 = 1,000,000 / 167 = 5,988.0239520958…`.

| Code | Route and actual entry | What was verified locally | What the next consumer receives |
|---|---|---|---|
| U1 | Pinned office and regional population `records` → `stationary_offices_per_100k` | One matched coordinate, 30 offices, 501 persons and the expected value | Derived row, components, comparison proof, assessment and gaps in memory |
| U2 | Same inputs → `space.build` with output `records` → reopen → table | Stored amount and both counts survived reopening. The direct and replayed table bytes matched. | Independent six-column CSV with managed identity, scope and input evidence |
| U3 | `density_model` → `universe.integrate` → pinned slice → same calculation | Same comparison-scope identity and amount as U1, four fact parents | Source-supported calculation plus model, dictionary, mapping and parent snapshot |
| U4 | `universe.derive` → derived snapshot → table | Stored terms were checked against four distinct parents. Table exposed the same amount. | Model fact and snapshot identifiers in addition to the economic columns |
| U5 | Integration snapshot alone → density table | Refused by the complete-derivation requirement | An accepted source model does not assert a calculated density. |

The change in `19cddc6e` on 23 December 2026 added the direct density record and replay checks while retaining the integrated case. It also checked the selected population member against the qualified release group. This supports a narrower rule than requiring every calculation to materialise a model. A selected member can carry a dependency on its wider release even when the arithmetic reads only that member.

The decisive shared operation is `operation.comparison.prepare`. `sdk.space.comparison` obtains either checked source rows or a full, consistently pinned model selection. `shared.data.datasets.comparison.prepare_comparison` builds the eligible numerator and denominator, terms and gaps. `operation.calculate.ratio` then applies the neutral signature. Computation can end there. Only a separate request materialises records, an integrated derivation or a product.

The direct retained CSV has `period, subject, perimeter, offices, population, value`. The direct product also exposes metric and unit. The model-backed CSV additionally supplies `fact_id` and `snapshot_id`. These different bytes are expected. Comparing common fields, membership, units and source evidence is the right verification for this question. A contract requiring exactly the same file would need a canonical presentation agreed by both routes.

### 6.3 What integration proves and what it leaves open

The model can preserve a many-to-one relationship between observations and facts. Two agreeing source observations can support one fact. A conflicting pair or an unmapped observation needs a separate record of the disagreement. Retaining those candidates lets another user inspect a choice after the source files have changed. The integration tests exercise equal values, conflicts, unmapped inputs, strict admission, immutable revisions and reopening.

The office example also shows the cost of the stronger claim. The integrated path retains a dictionary, a correspondence, a model, input identities, a model snapshot and parent relationships. The derivation checks its result against the retained evidence. A task needing only one qualified ratio may gain no operational benefit from creating them. Other tasks may depend on exactly that retained decision.

A bare slice of accepted rows can overstate coverage. If a rejected office row silently disappears, the apparent complete set of supplied rows is smaller than the requested set. The shared comparison rule works from an explicit expected coordinate list and rejects incomplete integrated selections. The unit tests also exercise equivalence only when the rejected evidence is preserved. A common identifier for the comparison basis is useful because it includes requested and matched coordinates, gaps, controls and term evidence. The route-specific snapshot remains separately inspectable.

### 6.4 A controlled perimeter change

Keep all counts, dates and geographic labels fixed. Copy the correspondence and change only the office link's perimeter to `other`. Register this correspondence as a separate model input for the integrated path. Compare the direct and integrated routes first with the original requested perimeter and then with both perimeters requested.

| ID | Request and intervention | Direct and integrated result | Meaning |
|---|---|---|---|
| P1 | Original correspondence and scope | One value. Matching comparison identities. | Tested equivalence for one qualified scope |
| P2 | Changed office correspondence, original scope | Failed assessment, zero derived rows and all three office categories missing on the requested perimeter | A source count can be present without being usable here. |
| P3 | Changed office correspondence, both scopes | Two gaps. Original side lacks offices, other side lacks population. Same scope identity across both routes for this request. | The missing relationship can be explained without declaring either publication empty. |
| P4 | Reuse the earlier expected basis after the change | Public call stopped with `acceptance.coherent_outputs_missing`. The local comparison guard names `ratio.semantic_mismatch`. | Refusal was observed. The caller-facing reason is less specific than the local guard. |
| P5 | Request the complete table on the changed direct correspondence | `space.complete_density_derivation_required` | A failed comparison cannot be published as a complete density table. |

This intervention tests a declared correspondence, without asserting a real territorial reform. A genuine boundary change can require component-level redistribution, a common historical perimeter or separate segments. Assigning the same new string to both sides cannot prove that the underlying populations coincide.

### 6.5 A formula revision is more than a parameter

Submitting the same verified density dataset with `parameters={"formula_revision": 2}` created a different derived snapshot and content digest. The fact identifier, four parents, method identity and amount remained equal. This is evidence that the extra parameter distinguishes retained builds. It supplies no evidence that the mathematical rule changed.

Five independent alterations to the already derived row tested a stronger question. The integrated derivation rejected a different methodology identity and a different definition identity with `universe.derived_proof_mismatch`. It rejected a tenfold value with `universe.derived_value_mismatch`, an altered perimeter with `universe.derived_coverage_invalid` and a changed denominator with `universe.derived_denominator_invalid`. These interventions probe the verifier using the original parent snapshot.

A real new definition such as “per 10,000 residents” would yield `300,000 / 501 = 598.80239520958…`. It needs a compatible output unit, multiplier, method identity, verifier, catalogue binding and product label. The change to a parameter tested above performs none of this. The derivation verifier reconstructs parent categories and explicitly multiplies by 100,000. The signature declares the same constant. A future generalisation should share an approved definition and separately verify parent selection and numerical consequences against independent examples. Two calls to the same arithmetic function alone cannot detect an incorrect definition.

### 6.6 When to use `universe`

| ID | Need | Smallest defensible route | What would justify more infrastructure |
|---|---|---|---|
| S1 | One local analysis with exact records and a reviewed join | Direct calculation and returned evidence | Durable replay or reuse by several consumers |
| S2 | Several books need the same calculation with a fixed basis | Independent derived records, descriptor and exact input references | Competing sources, revised mappings or a need to query the reconciliation itself |
| S3 | Many sources assert values on shared coordinates | Pinned integrated model with explicit candidates, mapping and resolution | Downstream claims that must retain parent fact identities |
| S4 | Audit a previously accepted reconciliation and its derivation | Preserved model and derived snapshot, receipts and checked evidence | Long-lived history and independent reconstruction requirements |
| S5 | Forecast from an approved dataset | Freeze a time-qualified selection and its normalised values | Model history helps only when it can answer the chosen vintage question. |
| S6 | Restore mutually constrained quantities | Run the domain solver on a complete, admitted input set | Persist an integrated answer only if it preserves joint proof, assumptions and unresolved alternatives. |

For routine offline files, notebook sessions and ordinary workbook production, the evidence supports direct records and optional retained calculations as a practical default. Materialise `universe` when consumers need a durable reconciliation, stable fact identities or a shared model history. The density route proves feasibility for a specific model. It does not imply a general importer for SORS, every statistical table or every forecast. Whether a database improves latency or cost at a particular scale remains a measurement question.

## 7. Which operands determine agricultural credit

### 7.1 The project chooses the measure

The Bank of Russia distinguishes new credit, debt including overdue balances, activity groupings and geographical publications [E4]. The project defines the agricultural and forestry combinations evaluated here. The definitions are explicit in `domains.cbr.common.industry_formulas`. Calling the output a Bank of Russia figure without the calculation qualifier would confuse the source of the operands with the author of the aggregate.

| Code | Source role in the examined layouts | Column | APK coefficient | LPK coefficient |
|---|---|---|---:|---:|
| A | Agriculture, hunting and related services | S | 0 in regional control | −1 |
| H | Agriculture, hunting and forestry combined | R | 1 | 1 |
| F | Food, beverages and tobacco manufacturing | F | 1 | 0 |
| M | Machinery for agriculture and forestry | N | 1 | 0 |
| W | Wood processing and wood products | G | 1 | 1 |

Under this definition `LPK = W + H − A`. Replacing the forestry part of `F + M + A + LPK` gives `APK = F + M + W + H`. The child A cancels. Adding it again would double count agriculture. The regional result still requires `0 ≤ A ≤ H`. That control establishes the intended decomposition even when the shortened expression can be evaluated on four amounts.

This is the clearest counterexample to identifying dependencies by parsing a formula. A simplified expression can remove the very input needed to establish that the simplification is economically legitimate. There are also controls whose numerical contribution is indirect. For an overdue amount, the corresponding principal controls constrain each component and the resulting aggregate. For a currency total, a residual can trigger a warning while preserving what the publisher reported.

### 7.2 Nine independently qualified calculations per pair of issues

The debt workbook has six roles, debt and overdue debt in each of rubles, the source's foreign-currency and precious-metals scope, and total. The issuance workbook has the same three currency roles for new loans. The nine outputs can be requested independently. They do not form nine disjoint components of a larger sum. Overdue is part of debt. A currency total overlaps its currency components. New lending belongs to a different measurement kind.

The method in `domains.cbr.calculations.industry.records` binds series, issue, sheet, source identity, geography, measure, period, perimeter, unit, scale and expression. It validates the native table and the source controls before deriving a table. The debt and overdue metrics are stocks on the reporting date. Issuance spans the previous calendar month. The reviewed records use RUB at a scale of one million and the corporate total perimeter. Currency scope is an independent dimension. A foreign-currency category can be expressed in a ruble reporting unit.

A reported operand must be nonnegative and carry suitable evidence. A missing, disputed, withheld or unavailable component produces a local finding. A child above its parent blocks the corresponding regional aggregate. A principal failure blocks dependent overdue claims. In the reviewed residual branch the method recomputes total less the two reported currency parts and records a warning for an absolute residual above one reporting unit. This is a coded control threshold. It supplies no general rule about the source's true rounding process.

### 7.3 Change only the cancelled operand

On each of the nine sheet roles, the controlled native fixture has two subjects. For the first subject fix `H=100, F=30, M=10, W=20` and vary A. For the second keep `A=70`. Calculate both APK and LPK, in both arithmetic and regional modes. Call the independent table verifier on each result. The 180 combinations are `9 × 5 × 2 × 2`.

| ID | A for the first subject | Arithmetic APK, four operands | Regional APK, five operands | LPK in either mode, three operands | Interpretation |
|---|---:|---:|---|---|---|
| A1 | 0 | 160 | 160 | 120 | Zero is a reported component. |
| A2 | 70 | 160 | 160 | 50 | Valid nested contribution |
| A3 | 100 | 160 | 160 | 20 | The forestry remainder is zero. |
| A4 | 101 | 160 | Disputed | Disputed | The child exceeds its parent. |
| A5 | Absent | 160 | Missing | Missing | A regional control and an LPK operand are unavailable. |

The result types matter. In A4 and A5 a four-term 160 still has a legitimate arithmetic meaning. The arithmetic result lacks regional eligibility. The controlled tests preserve the other subject when the first becomes unusable. A product cannot promote the surviving arithmetic number merely because it matches an earlier published table. The evidence needed for that product has changed.

### 7.4 Independent readback of eight archived Bank of Russia books

The experiment used four pairs with reporting dates 1 August, 1 September, 1 October and 1 November 2026. For each file the domain reader `from_publication` read the source, constructed native tables and passed each to `derive` and `verify`. A second calculation used openpyxl in value mode on the physical sheets. It read positions 4 through 99, took F, G, N, R and S, added the first four, checked S against R and compared with the ordered result. This checks the arithmetic against the source cells. The association of a native role to its physical sheet came from the table metadata. The independent computation did not validate every geographical label or establish an alternative industry definition.

| ID | Reporting date | Debt total | Overdue total | New credit for the previous month | Debt / issuance file SHA-256 prefixes |
|---|---|---:|---:|---:|---|
| B1 | 1 August | 5,463,569 | 193,053 | 309,305 | `0d9a805211a54416` / `56a4a25d86f877f7` |
| B2 | 1 September | 5,502,559 | 196,845 | 275,300 | `ddf0fb70074502ae` / `44a43106b236d8a0` |
| B3 | 1 October | 5,545,135 | 197,506 | 350,662 | `5778032be444fb53` / `1b593b807f7b2f07` |
| B4 | 1 November | 5,549,246 | 199,580 | 339,320 | `5d3846c630ca9098` / `19b651bc14f2df3a` |

All amounts in this table are national APK calculations in **millions of rubles**. Across the four pairs, 24 debt and overdue sheets and 12 issuance sheets yielded 3,456 positions. All 3,456 agreed with the independent arithmetic and nesting test. The 96 positions per sheet include multiple geographical levels. They are unsuitable for an indiscriminate sum. The national amount comes from row 4.

A first comparison accepting only native numeric cell objects could check 1,629 positions. Exactly 1,827 positions included the literal text `"0"` among the five fields. Accepting that specific token as zero covered all remaining positions. No blank, dash, suppressed value or arbitrary string was converted to zero. This is a material test of the source reader. A seemingly cautious “numeric cells only” policy would lose over half the usable positions in this sample.

### 7.5 A worked national example with a second calculation

For 1 October the national debt sheet supplies F4 = 2,233,200, G4 = 148,518, N4 = 10,443, R4 = 3,152,974 and S4 = 3,113,365. The forestry remainder is 39,609. LPK is 188,127. The long form gives `2,233,200 + 10,443 + 3,113,365 + 188,127 = 5,545,135`. The short form gives `2,233,200 + 148,518 + 10,443 + 3,152,974 = 5,545,135`. Both use the same definition and exhibit the control on S4.

The analogous overdue amount is 197,506. Given matching scope and principal controls, an analyst can compute an overdue share of approximately `197506 / 5545135 × 100 = 3.56179%`. This last number is an independent illustrative calculation. The archive comparison does not imply a separately published APK share. Dividing by the quarter's issuances would instead relate a stock to a period flow and could not be labelled an overdue share of outstanding credit.

A revision only to S4, still within the parent, can change LPK and the regional proof of APK while leaving the shortened APK amount unchanged. A change to R4 can change both. A new interpretation of the currency scope can change applicability without changing any of the five cells. These distinctions determine the minimal safe recomputation.

## 8. What reaches the four economic books

### 8.1 Follow one quarter across two independent routes

For the September 2026 horizon the raw-workbook check used the flows in B1–B3. The independent monthly sum is `309305 + 275300 + 350662 = 935267` million rubles. The closing debt and overdue amounts come entirely from B3. The same result was returned by the typed quarter conversion after assigning the three preceding-month labels. B4 belongs to October and cannot enter the September quarter.

The second path started independently from six retained industry CSV files covering the same three reporting dates, plus a 10 September SME register and a 1 October legal register. The archive dates used for availability were assigned to 27 December 2026, with a 28 December cutoff. They simulate a retrospective report. They provide no proof of the information available on 30 September.

`sdk.economic_marts.pin_records` fixed the eight inputs. `build_marts` ran the regional stage once and used its evidence for the national stage. A second call requested the macro scenario alone. The comparison reopened all three macro data tabs and compared complete cell-value grids and decoded macro audits. Both comparisons returned equality. This was a local build with selected records. No external publication took place.

| Code | Macro row in the combined and standalone runs | September | Third quarter | Annual position closing in 2025 |
|---|---|---:|---:|---|
| W1 | `credit.apk.debt.total`, RUB billions | 5,545.135 | 5,545.135 | Blank |
| W2 | `credit.apk.overdue.total`, RUB billions | 197.506 | 197.506 | Blank |
| W3 | `credit.apk.issued.total`, RUB billions | 350.662 | 935.267 | Blank |
| W4 | `fns.1yur.all.not_ceased`, count | 3,058,737 | 3,058,737 | Blank |

The monthly and quarterly sheets ended on 30 September. The annual sheet's last closed year was 2025. Extending an annual amount into 2026 before its close would have changed the question. The macro layout had 12 rows. Both product results were incomplete. The regional audit counted 6,114 values, including 120 supplementary values, and 5,994 satisfied required positions out of 931,113. No input was rejected. This is an intentionally narrow sample of a broad reporting template. A valid quarterly amount can coexist with a severely incomplete edition.

### 8.2 Remove the middle issue and compute again

Remove only the two 1 September industry files from the manifest, preserving the September horizon, the remaining records and the cutoff. The missing release supplies August issuance and an interior debt snapshot. The final quarter-end evidence remains present.

| ID | Readback after the removal | Consequence |
|---|---|---|
| H1 | September issuance still 350.662 | A separate month remains usable. |
| H2 | Third-quarter issuance blank | August is indispensable. The visible July and September amounts alone would sum to 659.967, an incomplete total. |
| H3 | Third-quarter debt still 5,545.135 and overdue still 197.506 | Neither closing stock requires the interior observation. |
| H4 | Legal-register closing count still 3,058,737 | The unrelated register remains usable. |
| H5 | Regional quarterly positions with values fell from 2,193 to 1,905 | A decrease of 288, consistent with three issuance roles across 96 positions. The count alone cannot identify each dropped position. |

This experiment tests the same distinction as the exhaustive masks through actual record selection, the calendar, the regional projection, the national projection and an XLSX reader. The raw workbook and archive CSV routes share the project's economic definition. They provide stronger evidence together than two invocations of a single exporter, while still leaving the definition itself open to review.

### 8.3 Which stage owns the country result

The industry provider binds the expression. `regional_mart.periods.inputs.finance_industry.extract_industry` maps the reporting date onto the product month and retains the source date. `regional_mart.periods.derived` computes coarser-frequency positions from the revision-resolved monthly evidence. `economic_marts.country.project` verifies membership against the selected records and projects the country row with its period and output units. It admits series with a usable national value on the displayed axes and records why others are excluded.

This division of work explains why a national observation must be preserved through regional preparation. Summing the available regions would require a distinct, exhaustive, disjoint, dated partition of the country. The same problem arises when an autonomous territory appears separately and within a parent. The country can also have unallocated amounts and independent rounding. Treat a computed country sum as a different assertion with explicit reconciliation to any published country row.

Controlled country tests preserved a monthly flow of zero alongside quarterly and annual values of 0.024 and 0.132. A regional-only series was excluded. Changes to the method, interval start, origin, input list, content membership, duplicated row, missing ledger evidence and a mismatched regional snapshot were rejected in the tested cases. The controls establish consistency of the chosen inputs. Whether a wholly absent series was expected requires an independent product definition.

A national statistical release can itself provide monthly and quarterly values. In the separate national readback fixture the monthly retail amounts `4912.1 + 4844.4 + 5591.4` total 15,347.9, while the later reported quarter is 15,347.8 and the earlier quarter is 15,347.7. The test verifies a supersession. The 0.1 difference between the monthly sum and later direct quarter is a reconciliation question. Keeping the two bases separate makes the difference explainable without silently overwriting one of them.

### 8.4 The register shows why a reported total takes precedence

In the 10 September SME archive, Tula row 72 contains 13,206 micro, 1,598 small and 163 medium legal entities. Reading this table through the R4 profile and calling `subtotal(table, "M02")` returned a derived total of **14,967**, with references to M04, M05 and M06. The derived table had 89 rows. The national legal-register figure in W4 came directly from row 2 of the 1 October file. Its Tula row 19 contains 22,320 legal entities under the register's own definition.

A tempting calculation would be `14967 / 22320`. The two dates can be aligned for the September display. That alignment does not prove that the two registers describe a nested population under the same status, legal-unit and territorial rules. The ratio should stay a comparison of specified register counts until a separate inclusion argument exists. It should not be presented as the fraction of all active legal entities that are SMEs on a single observation date.

The executed register controls distinguish R4, where an approved subtotal can be constructed, from R5, where the corresponding published amount is retained as native. A protected or blank reported total cannot be silently replaced by the sum of components. A genuine component zero remains available. A derived subtotal reopened after a fresh offline session, and altering the parent count or method was rejected by the group contract.

### 8.5 Physical feasibility is independent of economic validity

The eight selected CSV files totalled 74,448,753 bytes. The uncompressed plan stopped with `admission.plan_bytes`. Using the existing `compress=True` option on the same records reduced the sum of input bodies to 2,188,143 bytes before plan metadata, about 34 times smaller. The calendar and values above were obtained from the compressed route. The snapshot verifier checks the original uncompressed contents. This comparison measures input body sizes. The effects on peak memory and latency remain unmeasured.

A planner can safely choose compression or reuse a verified regional result when the evidence survives. Omitting a large file simply to fit an execution budget changes the request. If the smaller route drops a required month, the consequence must appear in coverage and in the affected period result.

## 9. How linked reconstruction changes the meaning of a value

### 9.1 The object of inference is a set of feasible solutions

For density, each required role contributes a count. For APK, the value follows a linear expression with additional controls. For SORS, regional amounts by economic activity are only partly observed. Multiple assignments may satisfy the published aggregates. A solution is a joint assignment of amounts to all relevant variables. A single cell is a projection of that solution set.

Let `F` denote all assignments compatible with the admitted data, hard constraints and explicitly named assumptions. For a requested quantity `g(x)`, ask whether `F` is feasible, what values `g` can take on it and whether the possible values imply a unique published number. Finding one feasible assignment settles only existence. A minimum and maximum can bound a quantity without identifying it. Rounding can identify a published value even while exact amounts remain unresolved.

The distinction affects the unit of reuse. An independently derived subtotal can be checked against its parent rows. A linked result may depend on constraints involving other regions, other portfolio populations and other activity classes. Persist the joint model reference and the certified scope with the cell. A flat file of solved points alone cannot answer a new question about their joint range.

### 9.2 The ten required source roles and the optional check

The input declaration in `domains.cbr.calculations.sors.inputs.dependencies` binds ten required roles. It also declares an optional regional history. The roles have different authority even when their reported amounts happen to agree. The manifest binds report date, publication step, role, material identity, size and input method. A missing optional role is recorded explicitly.

| ID | Publisher role | Constraint or comparison it can support |
|---|---|---|
| I1 | `01_05_A` regional traditional activities | Geographic totals and legacy activity information |
| I2 | `01_02_A` national traditional activities | National portfolio total and the traditional classification |
| I3 | `01_02_C` national OKVED2 | National activity structure under the target classification |
| I4 | `01_03_C` federal district OKVED2 | District activity constraints that link regions |
| I5 | `01_11` national SME totals | National limit and reconciliation for the SME population |
| I6 | `01_11_F` national SME activities | SME activity constraints |
| I7 | `01_11_I` national individual entrepreneur activities | Activity constraints for the nested entrepreneur population |
| I8 | `01_12_A` district SME activities | Nested district and activity relationships |
| I9 | `01_13_F` regional SME totals | Regional constraints on the SME component |
| I10 | `01_13_I` regional individual entrepreneur totals | Regional constraints on the entrepreneur component |
| I11 | `01_05_D` regional history, optional | Additional validation and historical context |

The principal population is `CORPORATE_TOTAL`. The model also uses `SME` and `SME_IE`, with the nested ordering `SME_IE ≤ SME ≤ CORPORATE_TOTAL` under corresponding definitions. Adding the three populations would double count. The model distinguishes overdue and performing amounts, rubles and the other source currency scope, regional and district aggregates, and published activity groups. The six target tables cover debt and overdue amounts, each for rubles, the source foreign scope and total.

The mandatory input vector is stricter than six independently present output files. In the retained form each parent identity includes its role, including when two roles have equal material contents. A single changed input can affect a large connected part of the solution. A rule that invalidates only the row carrying an edited cell reference is generally insufficient.

### 9.3 The sequence of evidence decisions

| ID | Stage in the implemented method | Question answered | What remains unresolved |
|---|---|---|---|
| J1 | Model inputs | Are the required source roles and contexts present and coherent? | Existence of a joint solution |
| J2 | Constraint construction | Which variables, equalities, inequalities and publication partitions describe the question? | How tightly they bind particular amounts |
| J3 | Bound propagation, inheritance and reconciliation | What can be established by the current relationships, and has deterministic propagation stopped changing the state? | Global feasibility and possible tighter extrema |
| J4 | Compile and test feasibility | Does the exact compiled state admit a joint solution? | Uniqueness, tighter ranges and the role of preferences |
| J5 | Optimise bounds and reconcile | Which new claims follow from the strict problem, a rounding objective or a specified selection? | Validity of the resulting changed state until rechecked |
| J6 | Certify values | Does the terminal state have matching feasibility and evidence? | Whether the derived representation preserves the full claim |
| J7 | Assemble and retain | Can the public rows, source vector, rules and numerical proof be read consistently later? | Permission to use the result for a different question |

`stages` and the calculation bindings make the state changes material. The inner loop propagates, inherits and reconciles until a fixed point. The outer loop compiles the corresponding problem, checks feasibility and evaluates the next bound or selection phase. New facts require a fresh consistent state. A solver stopping early, a stale feasibility check or a missing solver cannot be silently interpreted as an identified result.

### 9.4 Identification under successively stronger assumptions

| Tier | Premise used by the method | Admissible description |
|---|---|---|
| 0 | Strict publication constraints and the latent economic model | Implied by these constraints at the stated precision |
| 1 | Source-preserving published-value inheritance | Inherited under a named publication relationship |
| 2 | Restriction to a globally rounding-optimal solution set | Identified conditional on that objective and its attained optimum |
| 3 | Explicit rounding preference | Dependent on the preference and its permitted degradation |
| 4 | Controlled joint selection | One jointly feasible selected answer |

A larger tier number records additional dependence on assumptions. A separate evidence-strength ordering can choose between different proofs of the same reported amount. Those two orderings answer different questions. A fourth-tier choice propagated through an exact equality still depends on the choice. Conversely, an independent strict proof of the same value can support a stronger claim if its entire basis is available.

The mapping calculation adds another dimension. A traditional activity can have several admissible allocations into OKVED2 classes. The crosswalk considers named scenarios. For each scenario retain feasibility, range and the mapping evidence. A proven infeasible scenario can be excluded for its stated reason. An unresolved, interrupted or unavailable scenario prevents a complete claim across all scenarios. If two viable alternatives both produce the same rounded number, an invariant published-scale answer may exist even though the hidden allocations differ. A single preferred mapping remains a conditional result.

### 9.5 Preserve the published amount and the hidden amount separately

With the default nonnegative rounding model and a step of one million rubles, a published amount `p` corresponds to the interval `[max(0,p−0.5), p+0.5)` in millions. The lower bound is attained and the upper bound is excluded under that policy. This is a model assumption to be checked for a publisher and issue. It does not follow from the number of decimal places displayed in a spreadsheet.

| ID | Feasible interval, in millions | Implication for the zero claim | Permitted numerical statement |
|---|---|---|---|
| Z5 | [0, 0] | Only zero is feasible. | Exact zero subject to the proven model |
| Z6 | [0, 0.5) | Every compatible amount rounds to zero. A positive amount remains possible. | Zero at publication precision |
| Z7 | [0, 0.5] | The upper endpoint can round to one. | No single publication bucket |
| Z8 | [99.5, 100.5) | Zero is excluded, exact 100 remains unproven. | Published-scale 100 |
| Z9 | [0, +∞) | Zero is possible and a finite upper limit is absent. | Unresolved amount with a nonnegative lower bound |

The table protocol preserves published and exact values, bounds, attainment and unbounded flags, method and tier, feasibility, source observations, supporting relations, fact and proof identities. A field such as `publication_status=EXACT` concerns a published-scale claim in this protocol. A latent point requires further evidence. Likewise `is_estimate=False` in the primary records contract cannot by itself tell the reader which tier established the accepted result.

### 9.6 How to use uncertain quantities in another calculation

**9.6.1 Independent interval example.** Suppose two nonnegative reported amounts both round to zero under the same one-million convention. Without a linking constraint each can lie in [0, 0.5). Their latent sum lies in [0, 1). The sum of the printed numbers is exactly zero. The sum of the hidden amounts can round to zero or one. An output labelled “sum of published values” and a reconstruction of the underlying total are different products.

**9.6.2 Linked example.** Let `x + y = 10`, `4 ≤ x ≤ 6` and `4 ≤ y ≤ 6`. The marginal intervals alone suggest a sum from 8 to 12. The joint sum is exactly 10. The two endpoints `x=6` and `y=6` cannot occur together. A revised total of 11 changes both marginal lower bounds to 5. A row-based dependency index that follows only direct source cells will miss this propagation.

**9.6.3 Ratio example.** Let overdue credit be between 0 and 4 and principal between 2 and 5, with the additional condition that overdue cannot exceed principal. Dividing a numerator maximum by a denominator minimum would give 2. The joint model caps the ratio at 1. If zero principal is feasible, even the existence of an unconditional ratio needs a decision. A policy limited to positive principal must identify that restricted population.

**9.6.4 Temporal example.** Two hidden balances each reported as 100 can imply a change strictly between −1 and 1 under independent half-open intervals. Zero change in the printed balances is an exact calculation on the tokens. A joint reconciliation can narrow that range. A shared revision rule can change both endpoints. A threshold test requires evidence about the range on the appropriate model.

A general consumer may safely produce conservative outer bounds when it preserves the qualifications and denominator conditions. It should request fresh joint extrema when a decision turns on a tighter bound or endpoint attainability. Direct monotone arithmetic is appropriate when independence or another sufficient relationship is established. Claims of sharpness require proof that the relevant extremes can be attained together.

## 10. Where reconstruction loses a guarantee

### 10.1 A solved example and a failing retention boundary

The executed small model has one region and one activity class. It enters the model stages with a prepared input fixture. It is useful for isolating evidence handling without a national optimisation. The test relaxes the full publisher-layout validation. The separate diagnostic called the projector without that relaxation and reached the same earlier content guard.

| ID | Selected output of the small model | Accepted value | Bounds in millions | Interpretation |
|---|---|---:|---|---|
| L1 | Ruble debt | 100 | [99.5, 100.5) | Identified publication bucket, no exact point |
| L2 | Other currency debt | Absent | [0, +∞) | Unresolved |
| L3 | Total debt | Absent | [99.5, +∞) | A known component supplies a lower bound. |
| L4 | Ruble overdue | Absent | [0, 100.5) | The principal constrains the upper end. |
| L5 | Other currency overdue | Absent | [0, +∞) | Unresolved |
| L6 | Total overdue | Absent | [0, +∞) | Unresolved |

The input context passed `validate_bundle_context`. The final result passed its own `validate_content`. The bundle attached to that result failed `validate_bundle_context` with `sors.content_identity_mismatch`. Comparing every grid and its metadata isolated one changed grid, `observation_bindings_grid`, from 0 × 0 to 10 × 4. The bundle metadata agreed. No retained answer was created by the diagnostic.

The mechanism is traceable. `constraints_build` builds quantities, then `attach_observation_bindings` replaces the bundle's binding grid. The input evidence still describes the earlier contents. `identity.retained_fingerprint` includes all the grids. The result has its own seal, with a reference to the source context. `records.project` checks the outer result and the nested source context separately. The second check rejects the mismatch. The outer seal cannot make a changed nested object equal to the original input.

This is a demonstrated failure of the small calculation-to-records route. The changed grid and its stale context explain this failure. A full-size source might arrive with different bindings. The experiment does not show that every publisher run fails. It also leaves later gates untested, including full shape, reference qualification and the complete operational return route.

### 10.2 Two viable repairs to investigate

| ID | Candidate | Advantages | Verification needed |
|---|---|---|---|
| L7 | Keep the admitted source bundle immutable. Store computed observation bindings on the model graph and reference them from the result. | Source identity remains stable. One can tell what was received and what was inferred. | Show that every result and replay needing bindings can resolve the graph evidence after a cold restart. |
| L8 | Construct a distinct enriched input with its own evidence and an explicit parent link to the admitted bundle. | Appropriate if the enriched bundle is independently useful outside the graph. | Check both identities, all dependent model identifiers and the exact transformation on replay. |

The first is the smaller candidate because the graph already has the binding table. Excluding the grid from every identity check would conceal changes that can alter the proof. Replacing evidence after the fact without distinguishing which object it describes can also make two different inputs appear interchangeable.

For either candidate, start with the unchanged small fixture. Verify both original and derived contexts, preserve ten roles and the distinction between the 100 and five unavailable cells, write all six tables atomically, reopen in a fresh process and verify the same numerical claims and supports. Then change one binding while holding the marginal published value fixed. Reuse should be rejected or a separate verified derivation should be created. Repeat on complete, reviewed publisher inputs before extending the claim.

### 10.3 Three numerical meanings meet at a tolerance boundary

A separate experiment used `strict.certification.certify_interval` with step 1 and point tolerance `10^-6`, also the value observed in the fixture configuration. It then supplied the same interval to `SorsPublicationLedger.promote_interval_facts` as a single atomic component at tier zero. These are isolated numerical and ledger tests. They do not establish that the full economic model reaches each artificial interval.

| ID | Supplied bounds | Certification result | Promoted ledger amount under `published_value` | Question for the contract |
|---|---|---|---|---|
| N1 | [0, 0] | Point 0, bucket 0, exact-zero flag true | 0 | Meanings coincide. |
| N2 | [0, 0.5) | Published bucket 0, no point | 0 with bounded latent status | Correct distinction between printed zero and hidden amount |
| N3 | [0, 0.5] | Bounded, no bucket | No promotion | The single endpoint changes the answer. |
| N4 | [0, 0.0000008] | Midpoint 0.0000004, bucket 0, exact-zero flag true | 0.0000004 | Numerical proximity and exact equality disagree. |
| N5 | [0.25, 0.25] | Point 0.25, bucket 0 | 0.25 | This branch stores the point under a field named for publication. |
| N6 | [0.4999997, 0.5000003] | Midpoint 0.5, bucket 1 | 0.5 | Admissible amounts on opposite sides of the rounding threshold yield two buckets. |

The point branch checks width and attained endpoints before examining whether the interval fits one bucket. It computes the midpoint and tests proximity to zero. The ledger promotes `certification.value`, which on that branch is the point. The primary result grid takes the ledger's published field and tests exact equality for the zero flags. The retained-row check also uses equality to zero. Thus “close enough for numerical convergence”, “known to round to zero” and “equal to zero” need explicit, separate predicates.

Two interpretations are plausible. The ledger may intentionally store the best available amount under a historically broad field name, or it may be expected to store the rounded token. A downstream reader of `published_value` cannot distinguish them by name. A decisive test uses a strictly identified fractional point and independently checks the requested display bucket, latent value, feedback into the next propagation pass, final row, stored representation and reopened row. The business decision is which quantity each field promises. The numerical requirement is that a solver tolerance alone cannot prove a bucket shared by all feasible amounts.

### 10.4 What the offline validator can and cannot prove

A different probe used the controlled `debt.rub` table with published zero, an unknown exact value and interval [0, 0.5). Each variant was created independently, with the ordinary row evidence recalculated for its contents. This tests the semantic checks on coherent fixture data. It does not test tampering with a stored receipt or a real publication.

| ID | Single intervention on the known row | `validate_records` result | Stronger analytical requirement |
|---|---|---|---|
| V1 | Change the lower bound to 0.51 while the upper remains 0.5 | Rejected | Keep the order check. |
| V2 | Change the interval to [0.6, 0.7) and retain bucket zero | Accepted | For an asserted rounded zero, prove compatibility of the interval and bucket. |
| V3 | Set both value fields to 1, set the published-zero flag false, keep [0, 0.5) | Accepted | Check that the selected bucket can occur under the declared rounding convention. |
| V4 | Change the upper bound to zero while keeping it open, producing [0, 0) | Accepted | Reject empty intervals including equal endpoints with either end open. |
| V5 | Include the upper endpoint 0.5 while retaining the bucket-zero assertion | Accepted | Require a separate selection or stronger joint proof before asserting unique identification. |

The inverse checks many structural conditions and successfully rejects several existing negative cases. These additional controls show the difference between preserving a record and independently establishing the economic truth of every field. The positive round trip of six fixture tables, the failure in Section 10.1 and these row-level results concern three different boundaries. None cancels the others.

A compact improvement would separate tests that require only the row, such as a nonempty interval, from tests requiring the rounding profile, such as a unique bucket, and tests requiring the joint model, such as simultaneous attainment. Reopening for inspection need not run an expensive optimisation. A new analytical use that depends on a stronger result can request the additional proof.

## 11. How historical data enter a forecast

### 11.1 The denominator for a forecast is an information set

Consider an annual corporate lending balance for 2025, first reported as 100 on 8 January 2026 and corrected to 120 on 20 February. The forecaster's cutoff is 15 January 2026. A second annual retail balance remains 50. Both growth assumptions are 10%. The economic periods of the original and the correction are identical. Only one release could have been used in January. This is a controlled example with explicit dates, independent of the dates of the archived bank workbooks.

The experiment used two different approaches. One passed both typed revisions through the standard history command before the forecast. Another supplied individual, numerically validated datasets with an availability field, without requiring the history selector. Both routes used actual accepted references and the public forecasting workspace. This distinguishes a missing date on an input from the absence of a cross-check at a consumer.

### 11.2 Five history choices, one cutoff, two answers

Both annual datasets used one issue, source and pair of metric coordinates. Their `PublicationRevision` values had distinct occurrences and `RevisionChronology` objects. The early occurrence had order 1 and local sequence 5. The late one had order 2 and local sequence 15 in the same example stream and generation. The sequence numbers are controlled evidence of local ordering. They stand for no calendar conversion.

For each policy, `resolve_revisions` was first inspected directly. `StrategyBox.invoke("command.observations.resolve_revisions", ...)` then produced an accepted dataset. The forecast used this specific accepted occurrence. Each run created a separate local workspace. The same annual lending preset, base scenario, historical selections, forecast cutoff and edits were used.

| ID | History choice and selection boundary | Selected corporate fact | Forecast for 2026 | Read back after sealing and export | Defensible interpretation |
|---|---|---:|---:|---|---|
| K1 | `as_published_at`, 15 January | 100 | 110 | 110 | Appropriate to the stipulated public cutoff and candidate set |
| K2 | `as_known_at`, closed stream at sequence 10 | 100 | 110 | 110 | Appropriate to that local cut. Its association to 15 January would need independent evidence. |
| K3 | `latest_qualified` | 120 | 132 | 132 | Latest supplied history, suitable for a revised baseline |
| K4 | `as_published_at`, 25 February | 120 | 132 | 132 | A valid February selection used under a January forecast label |
| K5 | `pinned_exact`, late revision identity | 120 | 132 | 132 | Accurate replay of an explicitly chosen revision, unsuitable for the January public-information claim |

All five commands succeeded. All five forecasts could be sealed. Each workbook's Basis sheet displayed a fact cutoff of **15 January 2026**. Each retained its own accepted reference. The amount difference is independently explained by `(120 − 100) × 1.10 = 22`. The retail control is unaffected by the change of corporate input. Equal values under K1 and K2 still came from different selection decisions.

K4 supplies the strongest counterexample. Both dates were explicitly supplied to real methods, and both were internally valid. The selection was chronologically sound for February. The forecast admitted it under January. This rules out the narrow explanation that a failure occurs solely because an ad hoc input omitted a publication date. It also demonstrates why a policy name alone is insufficient. The selected cutoff must travel with the exact accepted result and be checked against the requested use.

### 11.3 A second path with explicit row availability

The independent validation route used the numeric-schema domain fixture in `test_lifecycle_science`. It checks bank subject, reported status, finite nonnegative RUB amounts and the source. It makes no claim about the time at which a value became public. Starting with the fixture's complete assessment, the experiment assigned annual dates and separate metric names. It invoked `command.observations.validate` with the positive validator and loaded the result from `box.evidence`. Each successful case had one qualification claim.

| ID | Corporate amount | Row `available_on` | Seal and exported forecast | Consequence |
|---|---:|---|---:|---|
| K6 | 100 | 8 January | 110 | Early release |
| K7 | 120 | 20 February | 132 | Late release accepted |
| K8 | 120 | Field absent | 132 | Unknown availability accepted |
| K9 | 120 | 15 January | 132 | Same-day input accepted |
| K10 | 100 | 20 February | 110 | A late release can be numerically indistinguishable from an early one. |

For a negative control, selecting the year ending on 31 December 2025 with a cutoff of 30 December 2025 raised `forecast.facts_invalid`. Omitting the metric filter on the two matching rows raised `forecast.facts_ambiguous`. An initial dataset without the complete fixture assessment was rejected at validation authority, before forecast loading. These checks are real. They prove different properties from the desired historical eligibility test.

A further control selected `indicator_id="corporate"` and `where={"metric":"retail"}`. The loader returned 50 under the corporate indicator. This can be legitimate when an external source uses different local codes. The current binding is a caller choice. A reusable forecast template should therefore store a checked mapping from source metric, dimensions, unit and measurement kind to the forecast indicator. A unique match is necessary, but it cannot interpret the user's intent.

### 11.4 Where each guarantee is established

| ID | Implementation boundary | What it establishes in the examined code | What would still be needed for historical use |
|---|---|---|---|
| K11 | `shared.data.history.revisions.resolve_revisions` | Selects candidates by explicit occurrence, order, local knowledge or publication time. Retains alternatives and policy identity. | Require the correct policy, time, coverage and scope for this forecast. |
| K12 | `core.storage.evidence.acceptance_reads.value` | Restores an exact accepted payload under a byte limit and verifies its value identity. | An acceptance event and publisher availability are distinct. The reader receives no forecast cutoff. |
| K13 | `forecasting.facts.load_facts` and `_historical` | Checks period end, exact dataset, calendar match, filters, uniqueness, admissible status, unit, finite amount and positive scale. Normalises to base scale and records row identity. | Source revision availability, history selection boundary, source-to-indicator meaning, admissible inference and unresolved constraints |
| K14 | `ForecastFacts` and `ForecastDocument` | Check uniqueness, compatible indicator and unit, and historical cells protected against edits through the cutoff. | An attestation linking the selected dataset and each observation to a time policy |
| K15 | `forecasting.evaluate` and `rules` | Project historical facts into each scenario. Evaluate dependencies with calendar, unit, rule, authority and numerical checks. | A possible shared history bias affects every scenario. Scenario agreement cannot identify it. |
| K16 | `ForecastWorkspace.seal_revision` and local repository | Require the current draft and no blocking findings. Persist the authored document and normalised facts. | Require the promised historical-use checks as explicit findings when applicable. |
| K17 | `forecasting.export.render_xlsx` | Re-evaluates, includes the revision and rules, fact cutoff, stream, accepted use and value identity, calculation trace and checks. | Human-readable history policy, source release evidence, uncertainty and any deliberate retrospective exception |

The tested public interface leaves selection responsibility with the producer and caller. A correctly prepared producer can supply K1. The workspace itself did not require K1 or an equivalent proof. The narrow fact-loader contract, focused on reproducibility and period closure, can be internally satisfied. A stronger promise such as “only information available on the forecast date” is unproven for this path. This is a demonstrated gap between two possible guarantees, without a claim that every external caller has selected the wrong data.

### 11.5 The origin of a historical value can disappear from the visible forecast

A separate run used the fixture's generic observation validation route and the same two annual amounts. This route established no scientific qualification claims. The controlled datasets varied only the source status. They were ordinary `SourceDataset` instances. No native SORS result was submitted directly.

| ID | Source status | Historical value admitted | Projected corporate level | What survived |
|---|---|---:|---:|---|
| K18 | `reported` | 100 | 110 | Distinct accepted reference and row fingerprint |
| K19 | `derived` | 100 | 110 | Distinct accepted reference and row fingerprint |
| K20 | `reconstructed` | 100 | 110 | Distinct accepted reference and row fingerprint |
| K21 | `unavailable` with a numerical field | Refused | None | `forecast.facts_invalid` |

The normalised `HistoricalValue` holds indicator, period, amount, unit and an observation identity. It has no separate field for these original statuses, numerical bounds, assumption tier or release eligibility. The evaluator assigns a common `fact` origin. A retained reference may let a caller inspect the original dataset later, provided the evidence remains available. The sealed scalar by itself cannot tell an offline reader whether it represents an observed amount or a selected reconstruction.

This boundary matters for any future adapter from derived records or `universe`. The loader explicitly requires a `SourceDataset`. Converting a `DerivedDataset` or a statistical table to that carrier solely to satisfy the type check could erase the very distinction the user needs. An adapter should prove what it preserved, including joint restrictions. A scenario that deliberately uses an estimate should disclose that dependency even when every downstream formula is deterministic.

### 11.6 Forecast authoring has its own authority decisions

The lending preset can derive a level from entered growth and the prior balance, or calculate growth from levels. The close rule can link the annual corporate balance to the last quarter and then December. The forecast checks exact time tiling for flows and compounds, validates weights and their periods, checks ratio units and requires an explicit conversion unit for a foreign-currency component. These are operations on a scenario with declared inputs.

An executed forecast case entered 100 for the year and 105 for December. The evaluation preserved both values and blocked sealing under the comparison rule. Selecting the derived authority yielded 105, retained 100 as the alternative and kept the difference. Other cases checked a zero total weight, missing periods, a wrong exchange-rate unit and a cycle. Four consecutive 10% growth assumptions gave 46.41% annual growth. These checks support authored calculation integrity.

Two consistent forecasts can therefore differ because their authors chose different assumptions, histories, rules or authorities. A useful explanation of the difference should attribute the change to one of these causes. In the 110 versus 132 experiment the only economic change was the historical level. Calling the difference more optimistic growth would be wrong.

### 11.7 Which guarantee the original forecast test established

The distinction between replay and eligibility has direct evidence in the change history. The revision policy in `91c0a988` on 1 December 2026 already separated public cutoffs and local knowledge. The forecast loader in `2d1edb0f` on 11 December took an accepted reference and checked the end of the selected period. The accompanying `test_accepted_dataset_to_two_scenarios_and_reproducible_revision` accepted the 2026 annual amount on 31 December and rejected it on 30 December. Its two input rows carried no release chronology. That test establishes a real economic boundary and offers no observation of a late release.

The economic workbook snapshot in `9be80a54` on 23 December explicitly read each supplied availability date and compared it with the requested information date. These changes establish separate scopes for the checks. They rule out the explanation that the project simply lacked any way to express a historical cutoff when the forecast was built. They do not establish an author's intent to delegate the selection, or a prior promise to enforce public availability inside forecasting. A strict historical forecast is a proposed user guarantee. K4 proves why it would need an additional check.

## 12. Which information set a consumer can claim

### 12.1 Five dates and one local position

| ID | Coordinate | Relevant question |
|---|---|---|
| T8 | Observation date or interval | What economic period does the value describe? |
| T9 | Source issue or reporting date | To which publication issue does this observation belong? |
| T10 | Availability of this exact revision | When was the content accessible under the claimed public or other authorised information policy? |
| T11 | Observation or acquisition time | When did this installation actually retrieve or observe that content? |
| T12 | Decision cutoff | Which information could the requested decision use? |
| T13 | Canonical evidence position | Which accepted events in a particular stream and generation belong to the closed local history? |

A workbook updated at the same address can carry old economic dates and a very recent correction. A file acquired in March might prove what was printed in February if an authoritative archive establishes that date. Its retrieval in March alone cannot prove access in February. A public release on 8 January acquired locally on 20 January belongs to a 15 January public-information reconstruction and falls outside an actual local decision made on the 15th. The clocks can legitimately disagree [E5, E6].

A day-only date also lacks intraday precision. The tested history resolver refuses a day-only publication on the cutoff day for an intraday decision before the end of that day. A timezone and timestamp policy is therefore part of the promised precision. A date printed on a table is not an intraday availability receipt.

### 12.2 What the existing selectors can do

**12.2.1 Public publication time.** `as_published_at` requires chronology and a publication cutoff, filters eligible occurrences, then ranks eligible candidates by publication time unless an explicit ordering applies. Missing publication time is an error. Tied competing revisions can be ambiguous. A documented source-specific order can resolve otherwise indistinguishable timestamps. A rank alone cannot substitute for proof of availability.

**12.2.2 Local knowledge.** `as_known_at` checks the canonical stream and generation and tests the known sequence against the requested cut. The policy requires a closed knowledge history with a zero retained floor. A foreign stream or truncated history cannot establish this claim. Selecting the highest eligible revision and selecting the last file retrieved are different operations.

**12.2.3 Exact and latest.** `pinned_exact` binds an occurrence. `latest_qualified` ranks eligible chronology under its rules. Neither automatically establishes what was public on a past date. Equal numerical releases remain separate candidates. Under a qualified whole-issue rule a replacement issue that omits an old field can leave a gap. Per-coordinate selection may retain the older field. The controlled history tests demonstrate both outcomes. The publisher's replacement semantics decide which one applies.

**12.2.4 Economic books.** `pin_records` accepts explicit availability for selected members. `economic_marts.snapshot.validate` checks closed observation months, membership, content and the relation between issue, declared availability and `as_of`. Rolling issues have no ordinary historical issue floor. `pin_space_records` additionally compares retained `known_at` metadata where present. These gates check supplied evidence and timing relationships. The truth of a caller-declared publication date still needs support.

A controlled national CSV for the July 2026 issue and a March observation horizon was pinned at 15 July. Availability on 8 or 15 July was accepted. A date of 30 June or 16 July was refused. Omitting `available_on` produced a missing-key error. The tested forecast loader admitted an absent row date. These are materially different entry conditions. The workbook gate also rejects the entire supplied manifest if it contains an inadmissible release. A historical selector can instead build an eligible view from a larger set of candidates.

### 12.3 Recommended purpose-specific policies

| ID | Request | Evidence required before accepting the result | A later correction |
|---|---|---|---|
| V6 | Retrospective report | Selected revisions, closed economic horizon, declared information date and product controls | Rebuild affected periods under the new selection. Keep the prior edition identifiable. |
| V7 | Public information as of a historical instant | Exact release chronology, precision, known revision scope and adequate coverage of the candidate set | Exclude later releases. Refine the reconstruction if better evidence about earlier availability emerges. |
| V8 | What this system actually knew | Closed local history and its recorded relation to the decision time | A later acquisition stays outside that historical cut even if its economic observation is old. |
| V9 | Replay a sealed forecast | Exact frozen history, amounts, assumptions, authorities, rules and arithmetic | Preserve the original. A different baseline creates another revision. |
| V10 | Restate a forecast on revised history | Deliberate new selection with the same assumptions, a distinct revision and a visible retrospective label | Attribute the difference to history separately from changed assumptions. |
| V11 | Evaluate a forecast | Immutable prediction and a separately declared outcome vintage and loss measure | Report first-release and revised-outcome scores separately where both matter. |

Consider a forecast of 110 followed by a first outcome of 115 and a revised outcome of 125. Signed error defined as forecast less outcome is −5 against the first release and −15 against the revision. The prediction is unchanged. Replacing the forecast's historical basis with later data would also change the prediction and confound two effects. For a retrospective model comparison, reconstruct each origin's available predictors first, keep the target vintage explicit and repeat the exercise at each origin [E6].

### 12.4 A minimal link between history and forecasting

The proposed history decision should bind the request's purpose, observation horizon, information cutoff and precision, accepted dataset and selected row identities, source revision identities, selection policy and its actual boundary, source or local availability evidence, coverage and unresolved alternatives. A reference to a retained decision can keep the document compact. The human-facing policy, essential dates and limitations should survive an offline export.

At loading, compare the evidence to the requested purpose. A decision made on 25 February cannot certify a January information set simply because the chosen observation belongs to December. An earlier selection may also be insufficient if the promise is the **latest** eligible release by 15 January. Proving that an occurrence was available by then is weaker than proving that no eligible replacement was omitted. A complete candidate set or an appropriate source assertion is necessary for the stronger promise.

At sealing, verify the frozen selection, each metric mapping, unresolved evidence and any deliberate exception. At reopening, read the same selection and preserve the original decision. At refresh, make a distinct proposal showing old and new historical inputs and their effects on the forecast. A consumer requesting a simple manual scenario can use explicitly labelled assumptions without pretending to have a historical information proof.

Apply the same reasoning to reference editions, reclassifications, model choices and fitted parameters. A historical simulation using today's territorial mapping is a legitimate retrospective restatement if labelled accordingly. It is not automatically a reconstruction of what could have been decided then. For training or calibration, each fitted transformation must depend only on admissible observations and assumptions at that origin. This is a proposed extension of the evidence rule, outside the tested authoring workspace.

## 13. How to build and reuse an analytical result

### 13.1 A common contract with specialised evidence

The candidate model has three objects in logical terms. The **request** states the desired assertion and its intended use. The **method** specifies how to decide whether the available evidence is sufficient and how to derive the answer. The **result** carries a value, a qualified range or a reason for absence together with enough support for the consumer's decision. Existing objects can supply these roles. The proposal does not require a second catalogue or one universal row schema.

| ID | Contract element | Minimum content when relevant | Existing point of reuse |
|---|---|---|---|
| A11 | Requested quantity | Indicator, measurement kind, unit, scale, dimensions, perimeter, time support and precision | Series coordinates, source definitions and indicator bindings |
| A12 | Intended use | Native display, arithmetic, named regional or national output, historical analysis, forecast or evaluation | Record eligibility, product scope and forecast document |
| A13 | Selection | Candidate coverage, occurrence identities, revision scope, history purpose, cut and precision | History membership, revision decisions, accepted references and snapshot manifests |
| A14 | Operand roles | Values, weights, controls, baselines, membership proof, constraints and assumptions | Existing source uses, statistical operands, ratio signature, forecast rules and source vectors |
| A15 | Relationship | Required equalities and permitted differences, inclusion, disjointness, time alignment, mapping, reset, precedence | Domain applicability and common comparison checks |
| A16 | Arithmetic or inference | Rule and parameters, units, rounding and tolerance, model or objective and stopping criteria | Typed conversion, formula profile, domain calculation, solver and forecast evaluator |
| A17 | Numerical statement | Value kind, point or interval, endpoints, publication precision, status, alternatives and assumptions | Source token, derived row, SORS proof or authored cell |
| A18 | Coverage and restrictions | Expected, present, matched, missing, rejected, contested and out-of-scope coordinates by purpose | Assessments, gaps, controls, findings and explicit expected scope |
| A19 | Reproduction evidence | Selected parents, rule and reference identities, graph or revision reference, selectors and decision witnesses | Managed records, model derivation, accepted occurrence and sealed revision |
| A20 | Presentation and delivery | Display unit, rounding, explanation link, export limitations and receipt | Product evidence, workbook audit and export receipt |

Every scalar need not physically carry the full table. For a million comparable rows the method, edition, scale and mapping may live once on the group. Individual rows can identify their coordinates and exceptions. A solver proof can stay with a shared certified state. A forecast can retain one history decision plus per-indicator mappings. The necessary test is whether the information remains recoverable at the promised boundary after a cold read.

### 13.2 Six decisions in execution order

1. **Fix the question.** State whether the requester wants a published amount, an analyst-defined transformation, an identified range, a feasible representative or an authored scenario. Specify what a complete answer would contain.
2. **Resolve eligible evidence.** Select editions and reference data for the requested purpose. Distinguish an unavailable issue, a missing member of an otherwise available issue and an unresolved revision choice.
3. **Prove the relationship.** Resolve required roles and their actual coordinates. Check missing controls, disjointness, units, time support and the conditions specific to the calculation. Retain the reasons for rejected matches.
4. **Compute only the supported answer.** Use the exact calendar window, a typed formula or the specialised joint method. Permit partial output only within the agreed unit of independence. A linked model may require failure of the full requested scope.
5. **Qualify the result.** Record numerical meaning, uncertainty, assumptions, coverage, alternatives and limits on reuse. A derived output needs its own definition and time support, even if it inherits a source label.
6. **Materialise as requested.** Return the result, persist derived records, admit an integrated derivation or render a product. Check that the selected representation can preserve the promised evidence. Verify any requested delivery separately.

A direct call can perform all six decisions in memory. A saved result can start a later calculation at the second decision when its basis is recoverable. A repeated call should be able to explain why an older result remains sufficient, which evidence was refreshed and whether the answer changed.

### 13.3 A concrete handoff for a new derived series

Suppose a new workbook requests the **change in the overdue share of agricultural credit, in percentage points, from August to September**. This question exercises two stocks per date, a derived ratio, a transformation of a rate and presentation.

| ID | Required decision | Candidate implementation and check |
|---|---|---|
| X1 | Name the statistic | Define each share as national total-scope overdue APK divided by corresponding total-scope APK debt. The final change is September share less August share in percentage points. |
| X2 | Select the two closes | Use the 1 September and 1 October reporting dates and retain their actual issues. Prove that each selected edition belongs to the requested history. |
| X3 | Obtain both roles at each close | Reuse qualified debt and overdue APK tables or recalculate from their material. Require the child and principal controls, same edition within the pair and one currency scope. |
| X4 | Qualify division | Require positive principal and nested amounts. A missing principal, new perimeter, disputed overdue amount or incompatible revision blocks the dependent share. |
| X5 | Compute and compare | Evaluate `100 × (197506/5545135 − 196845/5502559)`. Preserve both fractions. Round only for display. |
| X6 | Retain and present | Save the share series separately if reused. The workbook owns labels and decimals. A weekly client can reuse the same result only for these exact monthly closes. |
| X7 | Test independence | Hand-calculate from the four selected amounts. Reverse the order, replace a denominator by zero, remove the child control, change one release and change only the formatting. |

The share fell from 3.57734% to 3.56179%, a decline of 0.01555 percentage points, even as the overdue amount rose by RUB 661 million. A rise in nominal overdue amounts and a fall in the overdue share are compatible when principal grows faster. A relative percent change of the share would answer another question. An average of regional shares would have a different denominator. This example is a proposed extension, separate from the pre-existing book content and the checks of APK itself.

The smallest change would introduce a reviewed relation over the two established roles and a rate-difference rule with an explicit unit. Test the method before adding a product row. Add a public action only if an existing operation cannot express the accepted input, output or evidence. No new publisher parser or permanent database is justified by this request.

### 13.4 Limit recomputation to the evidence that can change

A safe dependency graph includes controls, candidate sets and negative evidence. Following only value operands misses revisions that replace an entire issue, withdrawn information, classifications, newly available alternatives and the control whose coefficient is zero.

| ID | Change | Minimum affected decision | What can remain useful |
|---|---|---|---|
| Y1 | One ordinary monthly flow changes | The affected period, containing quarter and year, and dependent comparisons | Other disjoint intervals on the same basis |
| Y2 | A cumulative endpoint changes | Its increment and the next one sharing it, relevant comparisons and any containing total actually using the endpoint | A separately established full-year closing total, subject to revision scope |
| Y3 | An interior monthly stock changes | The monthly point and changes or averages that read it | A different closing date if its edition and method are independent |
| Y4 | The APK child changes inside its parent | Check nesting, affected proof and LPK. Re-evaluate regional eligibility. | The shortened arithmetic result if its four terms remain admissible |
| Y5 | A boundary or geography reference changes | Re-resolve affected links, rejected candidates, joint perimeter and downstream comparisons | Source tokens in their native geography |
| Y6 | A formula, multiplier or rounding rule changes | New definition or execution profile, affected results, dependent proofs and presentation | Earlier outputs as statements under the earlier rule |
| Y7 | A joint SORS source or constraint changes | Re-establish feasibility, bounds, objective and dependent claims on the affected graph | Independent components only if separability and objective independence are proven |
| Y8 | A release appears after a sealed forecast | Re-evaluate a live report or create an explicit restatement | Exact historical replay of the sealed prediction |
| Y9 | Earlier availability evidence is corrected | Reassess eligibility for affected historical decisions even when the amount is unchanged | Arithmetic under the previous selected inputs, with the old historical claim flagged for review |
| Y10 | Only display precision or layout changes | Regenerate representation and readback checks | Eligible calculations, unrounded amounts and their source basis |

For SORS, graph connectivity by shared variables is only a starting point. A common objective budget, a globally chosen optimum or a cross-scenario selection can couple otherwise disconnected components. Before permitting local recertification, demonstrate that each feasible set and every objective restriction factorises over the proposed partition. Until that is established, preserve the full-model boundary.

A storage index can avoid rewriting equal amounts while recording changed evidence. The inverse also matters. If a single source date changes without a value change, recheck all time-sensitive consumers. Equal content is sufficient for some technical reuse and inadequate for historical eligibility.

### 13.5 How much work each route should perform

For a single quarter from a series already in memory, a closing rule needs one qualified endpoint, a sum needs three monthly amounts, and a cumulative difference needs one or two cumulative boundaries. A complete publishing task may independently require a wider assessment. Share the parsing, revision selection and comparison work across consumers with equal requirements. A consumer asking for a stricter history or stronger controls needs its own decision.

The eight-file run demonstrates a concrete benefit from reducing the size of the submitted plan. The four-book run demonstrates that the regional calculation can feed the national stage. Neither is a throughput comparison of persistent databases with flat files. A useful performance trial would hold the source set, selection, acceptance tests and requested outputs fixed, then measure cold and repeated direct computation, retained replay and integrated reads. Include first-time model construction and storage writes, separate rejected and accepted reads, and record bytes, peak working memory, elapsed time and number of consumers.

For a proposed cache, let `B` be the one-time incremental cost of building and verifying it, `D` the cost of one equivalent direct answer, `R` the cost of reopening and verifying the cached answer and `U` the maintenance cost over the comparison window. The cached route saves work only when `n(D − R) > B + U` on the same cost measure. If the integrated route also supplies a reconciliation that the direct route cannot provide, compare only after making the scope equivalent. Durability can be valuable independently of speed.

### 13.6 Decisions on partial answers

| ID | State | Default response for a numerical consumer | Recovery |
|---|---|---|---|
| D7 | Adequately supported answer | Return the value at its supported precision with the basis. | Reuse under equal or weaker compatible requirements. |
| D8 | Complete answer for one cell, wider coverage partial | Return the answer and the wider gap if partial use is allowed. | Request missing coverage separately. |
| D9 | Missing or protected input | Leave the affected answer absent and preserve the source reason. | Obtain admissible evidence or change the requested scope explicitly. |
| D10 | Undefined arithmetic | Keep the operands and the mathematical reason. | Choose a different meaningful statistic if required. |
| D11 | Conflicting candidates or unsupported perimeter | Keep alternatives, block the disputed calculation and expose the conflict. | Supply a dated correspondence or authorised selection. |
| D12 | Bounded or selected result | Return the permitted interval or conditional choice. | Request additional constraints or a stronger independent proof. |
| D13 | Infeasible or interrupted joint calculation | Separate proven inconsistency from incomplete computation. | Review source compatibility or resume from a verified state. |
| D14 | Missing historical eligibility | Block a strict historical claim. Permit a clearly labelled scenario or restatement when requested. | Supply chronology and the correct selection decision. |
| D15 | Unverifiable retained result | Keep the previously accepted evidence isolated from the failed attempt. | Recompute or reopen from the last verified basis. |

The decision about whether partial output can be delivered belongs to the requester and the product contract. A failed workbook release should not erase a valid research calculation. A successful export should never convert a conditional calculation into an unconditional source observation.

## 14. How to reproduce and challenge the findings

### 14.1 Revision, environment and test accounting

The tested checkout is identified in the introduction. Its `src`, `tests` and `docs` trees have no Git differences from the common baseline `ba5fe9512f6d78f48f1302aa0f62aec7d4f9cb1c`. The runs used a local Linux environment, CPython 3.12.16, pytest 9.2.0, NumPy 2.3.5, pandas 2.2.3, SciPy 1.17.0, highspy 1.16.1, openpyxl 3.1.5 and XlsxWriter 3.3.5. The checks exercised selected user paths and numerical methods. No production service or remote delivery was exercised.

| ID | Executed selection | Passed | Failed | Skipped |
|---|---|---:|---:|---:|
| E11 | Forecasts, reconstruction, integration, time conversion, economic books and native APK | 194 | 1 | 5 |
| E12 | Scoped qualification, industry records, product projections and tax-register routes | 97 | 1 | 0 |
| E13 | Historical revision selection | 6 | 0 | 0 |
| E14 | Calculation outputs, required reliance, relation checks, register calculations and office comparison | 51 | 0 | 0 |
| E15 | **Total selected cases** | **348** | **2** | **5** |

The first failure was `test_solver_output_becomes_derived_records_with_complete_source_vector` at `sors.content_identity_mismatch`, investigated in Section 10. The second was `test_separate_and_joined_execution_have_identical_facts_and_less_work`. The request constructor raised `goals.read_outside_policy` before the FNS comparison could measure equivalent work. No reduction in extractions is claimed for that experiment. The separate five-goal run, reuse without original files or HTTP, and isolation of a rejected legal-register input passed.

The five skips are one opt-in July multi-scope restoration case, two real June and July model snapshots and two worksheet parity cases. The eight bank books in Section 7 do not supply all ten source roles for those tests. The selected tests also emitted a pytest deprecation warning from an installed test plugin. Two preliminary collection attempts for E12 exposed module-name collisions and a local test-helper import. The invocation below resolved both without modifying the code. Only collected and executed selections are counted.

Run from the repository root in Bash with the applicable scientific and test dependencies installed. These four selections have distinct test files.

```bash
export PYTHONPATH="$PWD/src:$PWD"

python -m pytest -q -ra \
  tests/{forecasting,cbr_sors_restoration,domains_target/sors,integration/cbr_sors_restoration} \
  tests/integration/space/test_universe*.py \
  tests/integration/standard_routes/test_{period_conversion,economic_marts}.py \
  tests/unit/{shared/test_periods,macrobanks/test_apk_native_qualification}.py

PYTHONPATH="$PYTHONPATH:$PWD/tests/unit/macrobanks" \
python -m pytest -q -ra --import-mode=importlib \
  tests/integration/standard_routes/test_{lifecycle_science,industry_records_wiki,country_projection,regional_derived,regional_finance}.py \
  tests/unit/macrobanks/test_{industry_derived_records,industry_selection_contract,industry_source_uses}.py \
  tests/integration/space/fns/test_{regional_parity,goal_matrix}.py \
  tests/domains_target/fns/test_harmonisation.py

python -m pytest -q tests/core_target/test_temporal_revision_selection.py

python -m pytest -q -ra \
  tests/integration/standard_routes/test_{required_qualification_reliance,calculation_quantity_outputs}.py \
  tests/domains_target/test_scientific_calculation_profiles.py \
  tests/integration/space/fns/test_calculated_records.py \
  tests/unit/shared/qualifications/test_office_comparison.py
```

### 14.2 Minimal experiment for the historical forecast

Run the following Python with the same import path. It creates two controlled histories, changes only the upstream selection boundary and checks both sealed workbooks. The assertion of 132 documents the behaviour under examination. It is not the expected answer for a strict January information set.

```python
from datetime import date
from decimal import Decimal
from pathlib import Path
from tempfile import TemporaryDirectory

from openpyxl import load_workbook
from stratbox.sdk import StrategyBox
from stratbox.sdk.forecasting import (
    CellEdit, CellKey, FactSelection, ForecastPatch, ForecastScenario,
    ForecastWorkspace, lending_forecast, parse_period,
)
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.cuts import KnowledgeCut
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.history import (
    PublicationRevision, RevisionChronology, RevisionPolicy,
    bind_publication_revision,
)


def revision(name, level, published, sequence, order):
    rows = tuple(
        dict(metric=metric, period="2025", unit="RUB",
             value=Decimal(amount), value_status="reported")
        for metric, amount in (("corporate", level), ("retail", 50))
    )
    data = SourceDataset("fixture.lending", rows, issue_id="2025",
                         assessment=Assessment("complete"))
    evidence = RevisionChronology(
        "rule", "release." + name, published, None,
        KnowledgeCut("stream", sequence, 0), order,
    )
    return bind_publication_revision(data, PublicationRevision(
        data.source_id, data.issue_id, name, occurrence_id=name,
        chronology=evidence,
    ))


inputs = (revision("early", 100, date(2026, 1, 8), 5, 1),
          revision("late", 120, date(2026, 2, 20), 15, 2))
cutoff = date(2026, 1, 15)
names = ("corporate", "retail")
picks = tuple(FactSelection(n, parse_period("2025"), "RUB", {"metric": n})
              for n in names)


def key(name):
    return CellKey(name, "base", parse_period("2026"))


with TemporaryDirectory() as work, StrategyBox() as box:
    for as_of, expected in ((cutoff, 110), (date(2026, 2, 25), 132)):
        policy = RevisionPolicy(mode="as_published_at", publication_cutoff=as_of)
        with box.invoke("command.observations.resolve_revisions",
                        inputs={"datasets": inputs, "policy": policy}) as result:
            result.require()
            ref = result.accepted_use("dataset")
            facts = ForecastWorkspace.load_facts(
                box.evidence, ref, cutoff=cutoff, selections=picks,
            )
        path = Path(work) / f"{as_of}.db"
        ws = ForecastWorkspace(path)
        ws.create(lending_forecast(
            "loan", "Loan", first_year=2026, last_year=2026,
            scenarios=(ForecastScenario("base", "Base"),),
            facts=facts, entered_growth=frozenset(names),
        ))
        edits = tuple(CellEdit(key(n + "_growth"), Decimal("0.10")) for n in names)
        ws.apply_patch("loan", ForecastPatch(0, edits))
        rev = ws.seal_revision("loan", expected_version=1)
        reopened = ForecastWorkspace(path)
        values = reopened.evaluate_revision(rev.id).cells
        assert values[key("corporate")].value == expected
        assert values[key("retail")].value == 55
        file = path.with_suffix(".xlsx")
        reopened.export(rev.id, file)
        book = load_workbook(file, data_only=True)
        try:
            assert dict(book["Basis"].values)["Fact cutoff"] == cutoff.isoformat()
            row = next(r for r in book["Forecast"].values if "Corporate lending" in r)
            assert expected in row
            print(as_of, cutoff, expected)
        finally:
            book.close()
```

To extend the experiment, substitute each policy in K2, K3 and K5. For K5 use the identity of the late member's revision. For K6–K10 use the positive validator described in Section 11.3 on the two rows of the complete `source()` fixture. Keep that fixture's source, bank subject, assertion status and unit. Change the periods to `2025`, frequency to `annual`, metrics and values to the two lending rows and availability to the indicated case. For K18–K21 use the generic validation target of the same fixture domain and vary the status on both rows. These are separate experiments. The compact example above needs no test fixture.

### 14.3 Independent calendar oracle

The economic expectation is a bit test, independent of the converter's date enumeration. Bit zero denotes January. The quarterly closing mask has bits 2, 5, 8 and 11 set. The test deliberately supplies every timestamp with an explicitly present or absent value.

```python
from collections import Counter

from stratbox.shared.data.period_conversion import PeriodConversion, convert_series
from tests.integration.standard_routes.test_period_conversion import monthly

for kind, rule, second in (
    ("stock", "end", "end"),
    ("flow", "sum", "sum"),
    ("flow_ytd", "difference", "sum"),
):
    counts = Counter()
    for mask in range(4096):
        base = [m * (m + 1) // 2 if kind == "flow_ytd" else m
                for m in range(1, 13)]
        data = monthly([v if mask & (1 << i) else None
                        for i, v in enumerate(base)], kind)
        direct, _ = convert_series(data, PeriodConversion("annual", rule))
        parts, _ = convert_series(data, PeriodConversion("quarterly", rule))
        staged, _ = convert_series(parts, PeriodConversion("annual", second))
        a, b = direct.values[0], staged.values[0]
        annual = mask == 4095 if kind == "flow" else bool(mask & 2048)
        chain = (mask & 2340) == 2340 if kind == "flow_ytd" else annual
        amount = 12 if kind == "stock" else 78
        assert a == (amount if annual else None)
        assert b == (amount if chain else None)
        counts[annual, chain, direct.assessment.status, staged.assessment.status] += 1
    print(kind, counts)
```

### 14.4 Reproduce the record and model interventions

Use the fixtures from the tested revision in disposable directories. Run each variation from an unchanged baseline. In particular, a second change applied to a previously invalid row would make the cause of the next rejection ambiguous.

| ID | Starting point | Intervention and independent check |
|---|---|---|
| RP1 | `tests.domains_target.test_scientific_calculation_profiles.row` and the effective FNS settings in `load_domains()` | Build complete source datasets. For `fns.stock_change` put the two values on 31 January and 31 March 2024 under one metric, using percent mode. For `fns.stock_share` use the second value as numerator and the first as denominator on 31 January. Compare divisions to the fractions by hand. Separately call `forecasting.rules.calculate` with method `growth_yoy` and the two decimals in time order. This last call isolates the arithmetic. |
| RP2 | `test_qualified_regional_density_both_routes_and_immutable_derivations` in `test_universe_transitions` | Use 10 offices for each of three categories and 501 residents on 1 January 2024. Evaluate U1–U5. Retrieve `u.edition(settings["mappings"][0])` from the density model. Copy the entities, setting the perimeter only for `cbr.published_territory` to `other`. Supply this new correspondence to both the direct call and a new model integration. Try the old coordinate, then that coordinate plus its copy with the new perimeter. Compare gaps, scope identities and parent terms before comparing numbers. |
| RP3 | Original density dataset and primary integration snapshot from RP2 | Repeat `u.derive` with `parameters={"formula_revision": 2}`. Inspect the resulting slice. Separately change one of `methodology_identity`, `definition_identity` or `perimeter` to `other`, multiply the result by ten or set `denominator_value` to 222. Submit each altered dataset against the unchanged primary snapshot. A successful alternative scale would require the new formula described in Section 6.5. |
| RP4 | `tests/unit/macrobanks/test_industry_derived_records.py`, function `native` | Iterate each series and sheet in `SHEETS`, then `child` in `(0, 70, 100, 101, None)`. For each table run `derive(source, member, use=use)` for both `apk` and `lpk` and both `arithmetic` and `regional`. Call `verify`. Compare with the first-subject values in A1–A5 and inspect the second subject separately. |
| RP5 | `tests/cbr_sors_restoration/test_derived_records.py` and the adjacent support modules | Set `cfg = SorsRunConfig("2026-06-01")` and `b = small_complete_bundle()`. Pass `stages.SorsModelInputs(b, cfg, _identities(b, cfg))` and `cfg` to `execute_model_methods`. Compare `validate_bundle_context(b)`, `validate_content(result)` and `validate_bundle_context(result.source_bundle)`. Compare each table returned by `grid_tables` using frame equality, and compare `grid_metadata` separately. Run the unmodified projection test for the decisive retention check. |
| RP6 | `certify_interval` and a fresh `SorsPublicationLedger` for each row in Section 10.3 | Use the default rounding policy, point tolerance `1e-6`, the stated endpoint flags and one `ATOMIC_COMPONENT`. Call `promote_interval_facts` at restoration pass zero. Compare the certified point, the bucket and the ledger fields separately. An independent discontinuity test asks whether the interval reaches both sides of 0.5. |
| RP7 | `_tables()["debt.rub"]` in the same records fixture | Replace only the first row as in Section 10.4. Remove `evidence_ref`, compute `fingerprint((table.edition, row))` over the remaining fields and reattach it. Keep the second row unchanged. Call `records.validate_records` for `debt_rub`. This isolates internal consistency checks under newly supplied evidence. It does not simulate alteration of a sealed file. |

### 14.5 Reproduce the archive comparison

The raw workbooks and CSV records were distinct archived materials from Tabularium. The following locators identify the selected content by role, issue and leading hexadecimal digits of SHA-256. A prefix helps locate a sample. A production run should retain the full digest and its independently established source identity. No date of public availability was inferred from the archive.

**14.5.1 Physical sheets.** For B1–B4 use the publication's original filename and the reporting date in ISO format. Call `from_publication(series, issue, filename, payload, lambda: None)` in `domains.cbr.methods.records.industry`. Use its `DEBT` and `ISSUANCE` series. Run `verify(derive(table, "apk"))` on each returned table. For the independent readback use `table.semantics["sheet"]` to locate the worksheet and the cell rules in Section 7.4. Preserve physical order and check the number of positions before comparing the values. A later revision of a publication requires a new comparison.

| ID | Input to the combined and standalone builds | Issue dates in 2026 | CSV digest prefixes in date order |
|---|---|---|---|
| RP8 | `cbr.corporate_lending.debt_0105a` | 1 August, 1 September, 1 October | `85a4c75404250e`, `09d61c21363f21`, `f118c16e4a1705` |
| RP9 | `cbr.corporate_lending.issuance_0104a` | 1 August, 1 September, 1 October | `689240abe61b0c`, `2996374a358b47`, `23fa239750df06` |
| RP10 | `fns.1yur` | 1 October | `223aedc2ae4690` |
| RP11 | `fns.sme` | 10 September | `60a62ed7545dc8` |

**14.5.2 Complete input selection.** Use one manifest entry per CSV with its relative `path`, the indicated `target` and ISO `issue`, and a synthetic `available_on="2026-12-27"`. Use `source-observations.v1` for RP8–RP9 and `regional-archive.v1` for RP10–RP11. Run the following calls with the manifest and a local records root. The narrow selection is complete for this experiment. It covers only a fraction of the full product.

```python
from stratbox.sdk.economic_marts import build_marts, pin_records

pin = pin_records(root, entries, through="2026-09", as_of="2026-12-28",
                  compress=True)
combined = build_marts(pin)
standalone = build_marts(pin, scenario="macro")
```

Read the decoded `audit` of each macro result. Use its `layout` keys and row numbers to locate W1–W4. Open the workbook bytes with `data_only=True`. Compare the three data sheets in order, preserving blank cells, and compare the complete decoded audits. Match the last date in row 6 to the intended close before reading any amount. In the regional audit check both the value count and the required coverage. To reproduce H1–H5, exclude exactly the two entries with `issue="2026-09-01"` and rebuild from the resulting manifest.

**14.5.3 Independence of the checks.** The date masks and the hand-calculated stock, flow and ratio examples give expectations outside the tested routines. Reading physical cells checks the archive calculation against a separate implementation of the arithmetic. Comparing two macro routes checks orchestration and reuse. Both consume a common regional method, so agreement alone cannot establish that the method is right. The controlled forecast is stronger evidence of a boundary problem because it varies the admissible history, keeps the displayed cutoff fixed and inspects a consumer outside the forecast store. It gives no estimate of the prevalence of that problem in actual forecasts.

## 15. What is ready for consolidation

### 15.1 Findings worth preserving

**15.1.1 Ask what the number asserts.** A reported amount is a statement by a publisher at a stated precision. A calculation can combine those statements under an authored definition. A reconstruction can establish an interval, one printable bucket or a conditional point. A forecast adds an information date and an authored scenario. The same value can occur in every category. A downstream formula inherits the conditions on its inputs even when its own arithmetic is exact.

**15.1.2 Preserve the economically necessary operands.** The September stock survives the loss of August. The third-quarter sum of monthly lending fails. A December cumulative total can survive the loss of the September cumulative total. A regional APK control can invalidate a result without contributing one ruble to its sum. A late revision can change a historical calculation without altering any economic date. A list of nonzero formula coefficients is consequently insufficient as a record of what a calculation depends on.

**15.1.3 Choose storage according to the claim.** Direct records suffice when their relationship can be checked for the request. Retained derived records help when later users need the same calculation at a stable definition. An integrated snapshot earns its cost when users need a common model, preserved conflicts, correspondence decisions or shared support across queries. A published cell needs a route back to its evidence in each case.

### 15.2 Placement in the future body of knowledge

| ID | Destination | What the evidence supports | Scope or remaining condition |
|---|---|---|---|
| KN1 | Science | Economic support, disjoint flows, reset conditions, ratios, nested controls, joint uncertainty, numerical precision and information dates | Preserve the failed alternatives and counterexamples alongside each rule. Weights, resets, signs and reporting conventions remain measure-specific. |
| KN2 | Current HOW | Record the actual density paths, verified industry inputs, book dependencies, revision selectors and forecast acceptance boundary. Record the observed retention failure with its fixture. | Keep positive and negative outcomes together. Avoid generalising the small model or the selected archive to all releases. |
| KN3 | Target WHAT | Candidate user guarantees are explainable origin, admissible inputs, explicit uncertainty, a stated information policy and a visible difference between absence and zero. | Decide which uses require strict evidence and which permit a disclosed approximation. |
| KN4 | Architecture | The source establishes publication meaning. A calculation owner defines eligible roles and controls. A selector fixes the history. The caller declares purpose. A consumer checks retained evidence against that purpose. | A destination cannot silently strengthen the claim. One component may perform several of these functions. |
| KN5 | Target HOW | Reuse existing selectors and comparison mechanisms. Pass a verifiable choice of history to forecasts. Keep source bundles stable across model assembly. Evaluate requested coverage separately from intermediate coverage. | Confirm each proposed change with the smallest failing case and a positive case before extending its scope. |
| KN6 | LDD and LCD | Specify the selection record, binding ownership, tolerance and endpoint rules, minimum proof for a changed method, and receipt for a reused derived result. | Preserve explicit examples such as N2–N6, P1–P5 and K1–K5 where implementation details can change a user-visible answer. |

### 15.3 Decisions in recommended order

1. **Define the meaning of the forecast cutoff.** Decide whether a historical mode promises public availability, local knowledge or a recorded decision. Select the corresponding history and require its proof when freezing the facts. In a strict public-history replay K1 must yield 110. The late selection must fail for that cutoff, while a separately identified restatement must still be able to yield 132. An edition of unknown date needs a visible disposition. This choice matters first because a plausible workbook can conceal the error.
2. **Restore and verify the shortest SORS retention path.** Resolve ownership of the binding grid. Require the original context and the result to validate, project, persist and reopen together. Independently define numerical exactness, publication precision and the treatment of a narrow interval crossing a rounding boundary. Run the complete reviewed releases before making any claim about production coverage.
3. **Agree on the scope of completeness.** Decide how to present a valid annual cell inside a partial quarterly route or product. The calendar masks supply a small deterministic regression suite. The removal of the middle issue supplies the corresponding archive check. Preserve the refusal when an indispensable operand is unavailable.
4. **Approve method changes as economic changes.** Register a second, genuinely different density definition before treating a revision parameter as evidence of new arithmetic. Test it directly, through a retained calculation and through a model. Retain the original definition for the earlier result's explanation. Apply the same discipline to a proposed change in the APK control or a territorial correspondence.
5. **Measure the benefit of reuse under equal guarantees.** Resolve the policy failure in the FNS comparison and repeat it with identical inputs and required evidence. Compare actual reads, memory, elapsed time and retained bytes for first use and repeated use. The compressed input comparison in Section 8 establishes an admission difference. It cannot settle the cost of operating an integrated model.

### 15.4 The open question for synthesis

Which evidence must be present in a portable result for the next consumer to make a stronger claim without reopening the original computation? The experiments establish a lower bound. An amount and a source name lose the distinction between publication and reconstruction. A method identifier alone misses the relationship between its operands. A frozen reference can reproduce an ineligible history. Conversely, preserving an entire constraint model for every direct ratio would add work with no demonstrated benefit.

A practical decision is to start with the answer, its definition, economic support, evidence identity, permitted uses and unresolved limits. Require additional evidence at the point where a consumer asks for a stronger guarantee. The acceptance test is whether a reader can explain the value in the book, identify what a corrected input would change, and tell why a previous result could be reused or had to be refused. The forecast and reconstruction cases provide concrete tests for that decision. They can proceed as focused engineering checks within the existing programme. This research makes no change to maintained specifications or runtime behaviour.

## 16. External evidence

The following sources establish economic distinctions and independent methodological precedents. The implementation findings and numerical experiments are attributable to the tested revision and the specified inputs. The sources below do not certify a Stratbox formula, a particular release time or an internal acceptance decision.

| ID | Source | Exact use in this study |
|---|---|---|
| E1 | [International Monetary Fund, Government Finance Statistics Manual 2014, chapter 3, paragraph 3.1](https://www.elibrary.imf.org/view/book/9781498343763/ch003.xml) | Distinguishes flows over periods from stock positions at points in time. Choosing a particular calendar close still requires the source definition. |
| E2 | [Eurostat, HICP methodology](https://ec.europa.eu/eurostat/en/web/hicp/methodology/) and [HICP monthly data](https://ec.europa.eu/eurostat/databrowser/product/page/PRC_HICP_MINR) | Supports the need to identify an index's linking, weights and comparison span. A monthly year-on-year comparison has a different basis from a change in average index levels. |
| E3 | [Eurostat, Rounding of numbers](https://ec.europa.eu/eurostat/statistics-explained/SEPDF/cache/37384.pdf) | Supports late rounding and explains why displayed components can fail to sum to displayed totals. The interval endpoints and solver tolerances tested here are separate project decisions. |
| E4 | [Bank of Russia, Funds placed and raised](https://www.cbr.ru/statistics/bank_sector/sors/) | Identifies distinct publications for lending volumes and outstanding balances, including overdue amounts, by activity and geography. The industry combinations analysed here are project calculations. |
| E5 | [Federal Reserve Bank of St. Louis, Real-Time Periods](https://fred.stlouisfed.org/docs/api/fred/realtime_period.html) and [ALFRED](https://fred.stlouisfed.org/docs/api/fred/alfred.html) | Provides a working precedent for retrieving observations according to the history available on a chosen date. Local knowledge still requires local evidence. |
| E6 | [Croushore and Stark, A Real-Time Data Set for Macroeconomists](https://www.philadelphiafed.org/the-economy/macroeconomics/a-real-time-data-set-for-macroeconomists) and [Forecasting with a Real-Time Data Set for Macroeconomists](https://www.philadelphiafed.org/the-economy/macroeconomics/forecasting-with-a-real-time-data-set-for-macroeconomists) | Establishes why the vintage of macroeconomic data can affect forecasts and their evaluation. The numerical 110 and 132 example is a controlled Stratbox experiment. |
