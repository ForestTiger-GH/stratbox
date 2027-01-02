# Where do model selection and assessment separate?

**An adjustment, a discovered association and a conditional prediction each have a separate basis for acceptance. Reporting one does not authorize either of the others.**

Proposed architecture for Stratbox. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Retain eligible dates, unavailable observations, release histories and the question that chose them. A service can supply estimates. A chart can motivate another inquiry. The analytical owner checks both the returned evidence and the use proposed for it. Letting a chart choose and validate a relationship on the same points would lose the independent assessment.

**FIXED.** [Seasonal analysis](#arc-sbx-a01-000130) · [Association search](#arc-sbx-a01-000140) · [Regression and prediction](#arc-sbx-a01-000150). The [direct bindings](06-Statistical-estimation-and-assessment-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000130

**Seasonal analysis.** The seasonal analysis owner qualifies the series and the interpretation of a returned adjustment. A numerical service can estimate a component. The analytical owner decides whether the evidence supports an adjusted observation or a comparison between editions.

[Direct dependencies of seasonal analysis](06-Statistical-estimation-and-assessment-dependencies.md#arc-sbx-a01-000130)

#### ARC-SBX-A01-000130#P01

[Physical assignment ARC-SBX-A01-000130#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m01)

**Specify a run.** Identify the target movement, sample, history, calendar exposure, outliers, breaks and aggregation route. Preserve the selected family and its alternatives. A coincident calendar pattern cannot on its own establish a seasonal component.

Read [ZA-01](../../../02-What/01-Stratbox/01-Statistical-objects/38-Observed-and-adjusted-movements.md#1-what-do-the-amounts-measure) with [Identifying the movement after adjustment](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/24-Identifying-the-movement-after-adjustment.md) · [Qualifying history for seasonal adjustment](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/25-Qualifying-history-for-seasonal-adjustment.md) · [Testing calendar exposure](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/26-Testing-calendar-exposure.md) · [Handling breaks and exceptional events](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/27-Handling-breaks-and-exceptional-events.md) · [Comparing X-11 and SEATS estimates](../../../03-How/01-Stratbox/04-Integration-and-calculation/44-Comparing-X-11-and-SEATS-estimates.md) · [Adjusting an aggregate or its components](../../../03-How/01-Stratbox/04-Integration-and-calculation/45-Adjusting-an-aggregate-or-its-components.md).

#### ARC-SBX-A01-000130#P02

[Physical assignment ARC-SBX-A01-000130#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m02)

**Qualify an estimate.** Order the chosen calculation within the available limits. Require the actual method, observed series, diagnostic coverage and estimated components. Return an explicit unadjusted or inconclusive result if the evidence supports only that use.

Read [ZH-01](../../../02-What/01-Stratbox/03-Operation-contracts/23-Requesting-a-seasonal-estimate.md#1-what-am-i-asking-for) with [Ordering a seasonal estimate](../../../03-How/01-Stratbox/01-Discovery-and-preparation/31-Ordering-a-seasonal-estimate.md) · [Checking a returned adjustment](../../../03-How/01-Stratbox/08-Recipient-verification/17-Checking-a-returned-adjustment.md) · [Reviewing a seasonal fit](../../../03-How/01-Stratbox/08-Recipient-verification/18-Reviewing-a-seasonal-fit.md).

#### ARC-SBX-A01-000130#P03

[Physical assignment ARC-SBX-A01-000130#M03](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000130m03)

**Compare vintages.** Match the information sets at each origin, separating new observations, changed history, refit and method changes. Qualify the publication and the extent of any revision before issuing a replacement.

Read [ZK-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/23-Revisions-at-a-common-horizon.md#1-which-estimates-form-a-pair) with [Comparing seasonal revisions at matched origins](../../../03-How/01-Stratbox/04-Integration-and-calculation/46-Comparing-seasonal-revisions-at-matched-origins.md) · [Refitting a seasonal estimate after a new observation](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/20-Refitting-and-reusing-seasonal-estimates.md) · [Issuing and correcting an adjusted series](../../../03-How/01-Stratbox/06-Edition-and-delivery/25-Issuing-and-correcting-an-adjusted-series.md).

### ARC-SBX-A01-000140

**Association search.** The analytical owner can describe an economic link, measure a named association or select one among alternatives. Retain any earlier inspection that shaped the question. A pair discovered on those data cannot be presented as independently confirmed by the same search.

[Direct dependencies of association search](06-Statistical-estimation-and-assessment-dependencies.md#arc-sbx-a01-000140)

#### ARC-SBX-A01-000140#P01

[Physical assignment ARC-SBX-A01-000140#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01)

**Bind pairs.** Take both histories, effective intervals, calendars, transformation, shared inputs, editions, decision times, lag and matching rule. Return expected and usable pairs, actual support, exclusions and evidence of availability at each origin. Keep the unshifted question and any dependence introduced by overlapping bases. A fitted input filter must qualify on its own evidence before applying that same filter to the response.

Read [XC-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/25-Pairs-of-dates-and-return-intervals.md#1-what-defines-a-pair) with [Pairing dates and return intervals](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/29-Pairing-dates-and-return-intervals.md) · [Checking lags against release time](../../../03-How/01-Stratbox/04-Integration-and-calculation/49-Checking-lags-against-release-time.md).

#### ARC-SBX-A01-000140#P02

[Physical assignment ARC-SBX-A01-000140#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02)

**Select and challenge.** Bind the allowed alternatives, earlier inspections, budget, rankings, tie and stop rules and reserved dates. Account for all candidates, failures and the selection actually made. For a prespecified confirmation decide whether the evidence is unused and the frozen direction, size and stability conditions hold. Keep this decision separate from the probability assigned to a search.

Read [XG-01](../../../02-What/01-Stratbox/03-Operation-contracts/25-Searching-for-related-indicators.md#1-what-can-be-considered) with [Searching for related indicators within a fixed budget](../../../03-How/01-Stratbox/01-Discovery-and-preparation/33-Searching-for-related-indicators.md) · [Checking a selected relationship on unused dates](../../../03-How/01-Stratbox/08-Recipient-verification/20-Confirming-a-selected-relationship.md).

#### ARC-SBX-A01-000140#P03

[Physical assignment ARC-SBX-A01-000140#M03](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m03)

**Release context.** Compare a prediction with its feasible baseline, preserving original support, failures and rank. Resolve any claim against the actual statistic, selection, uncertainty, control history and audience. Return the supported description, limitations and quotation evidence. Reopen affected statements after revisions or changes in permitted peers. A subsequent winner on surviving dates does not replace the original choice.

Read [XJ-01](../../../02-What/01-Stratbox/01-Statistical-objects/50-Predictive-value-against-a-baseline.md#1-which-decision-is-being-evaluated) with [Comparing predictions with a feasible baseline](../../../03-How/01-Stratbox/04-Integration-and-calculation/50-Comparing-predictions-with-a-feasible-baseline.md) · [Reopening a comparison after the peer group changes](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/21-Reopening-a-comparison-and-its-rank.md) · [Presenting context for a number](../../../03-How/01-Stratbox/06-Edition-and-delivery/26-Presenting-context-for-a-number.md) · [Quoting a statistical relationship in a briefing](../../../03-How/01-Stratbox/06-Edition-and-delivery/27-Quoting-a-statistical-relationship.md).

#### ARC-SBX-A01-000140#P04

[Physical assignment ARC-SBX-A01-000140#M04](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04)

**Measure association.** Take the named comparison on a fixed set of eligible pairs, with support limits, tie rule, transformations and control terms. Return linear or rank correlation, the variation and counts behind it, or a specific undefined or unresolved outcome. Compare known components, fitted residuals, influential observations and overlapping windows on their declared populations. Fitting the controls and interpreting the resulting association are separate decisions.

Read [XD-01](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#1-which-two-quantities-move) with [Calculating linear and rank correlations](../../../03-How/01-Stratbox/04-Integration-and-calculation/47-Calculating-linear-and-rank-correlations.md) · [Checking common patterns and controls](../../../03-How/01-Stratbox/04-Integration-and-calculation/48-Checking-common-patterns-and-controls.md).

#### ARC-SBX-A01-000140#P05

[Physical assignment ARC-SBX-A01-000140#M05](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m05)

**Establish a connection.** Take one selected quantity, allowed inventory, period, definitions and intended use. Resolve aliases, parts, counterparts, peers and common inputs with direction, time limits, provenance and unresolved terms. Return supported links and permitted exclusions even without a paired sample. Before proposing comparison with the rest, establish an eligible partition and assess combined disclosure. Distinguish an exhausted lookup from an interrupted one within the allowed scope.

Read [XA-01](../../../02-What/01-Stratbox/01-Statistical-objects/44-Economic-links-between-indicators.md#1-is-this-the-same-quantity) with [Finding an economic connection](../../../03-How/01-Stratbox/01-Discovery-and-preparation/32-Finding-an-economic-connection.md) · [Tracing shared inputs before comparison](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/28-Tracing-shared-inputs-before-comparison.md).

#### ARC-SBX-A01-000140#P06

[Physical assignment ARC-SBX-A01-000140#M06](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m06)

**Assess uncertainty.** Take the claim, statistic, assumptions, support, reference rule and error criterion. For selected comparisons require the effective family and the complete choice procedure. Assess dependence, reference repetitions, ties, error control and adequacy. Return the supported range, probability or restriction with the scope it covers. A fixed-pair assessment can proceed without a search. An incomplete reference exercise cannot qualify as the planned one.

Read [XH-01](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#1-which-event-needs-a-probability) with [Checking uncertainty after a search](../../../03-How/01-Stratbox/08-Recipient-verification/19-Checking-uncertainty-after-a-search.md).

### ARC-SBX-A01-000150

**Regression and prediction.** The fit owner fixes the model question, fitting sample, applicable units and independent evaluation set. It keeps fitted values, assumptions about future factors and later observations distinguishable. A displayed line or rounded score carries no power to change these roles.

[Direct dependencies of regression and prediction](06-Statistical-estimation-and-assessment-dependencies.md#arc-sbx-a01-000150)

#### ARC-SBX-A01-000150#P01

[Physical assignment ARC-SBX-A01-000150#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m01)

**Fit.** Receive paired observations, model terms and a defined estimation window. Return the supported coefficients, units, fit diagnostics and comparison population. Report rank, sample and uncertainty limits separately from the numerical fit.

Read [VA-01](../../../02-What/01-Stratbox/03-Operation-contracts/27-Requesting-a-linear-fit.md#1-what-do-i-want-to-learn) with [Requesting an ordinary linear fit](../../../03-How/01-Stratbox/01-Discovery-and-preparation/34-Requesting-an-ordinary-linear-fit.md) · [Establishing dates for fitting and scoring](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/30-Establishing-dates-for-fitting-and-scoring.md) · [Fitting a line and reconstructing R squared](../../../03-How/01-Stratbox/04-Integration-and-calculation/51-Fitting-a-line-and-reconstructing-R-squared.md) · [Comparing equations on common dates](../../../03-How/01-Stratbox/04-Integration-and-calculation/52-Comparing-equations-on-common-dates.md) · [Checking coefficients under changes of scale](../../../03-How/01-Stratbox/08-Recipient-verification/21-Checking-coefficients-under-changes-of-scale.md) · [Assessing uncertainty in a fitted slope](../../../03-How/01-Stratbox/08-Recipient-verification/22-Assessing-uncertainty-in-a-fitted-slope.md).

#### ARC-SBX-A01-000150#P02

[Physical assignment ARC-SBX-A01-000150#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m02)

**Project and score.** Bind the information available at each origin, future inputs by role, prediction horizon, comparison rule and reserved observations. Compute a conditional path and score only eligible predictions. Keep unsupported origins in the account.

Read [VK-01](../../../02-What/01-Stratbox/03-Operation-contracts/28-Reserving-outcomes-for-evaluation.md#1-which-dates-are-reserved) with [Reserving dates for prediction assessment](../../../03-How/01-Stratbox/01-Discovery-and-preparation/35-Reserving-dates-for-prediction-assessment.md) · [Entering a future factor path by period and role](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/31-Entering-a-future-factor-path.md) · [Calculating conditional and lagged predictions](../../../03-How/01-Stratbox/04-Integration-and-calculation/53-Calculating-conditional-and-lagged-predictions.md) · [Scoring predictions on reserved dates](../../../03-How/01-Stratbox/04-Integration-and-calculation/54-Scoring-predictions-on-reserved-dates.md).

#### ARC-SBX-A01-000150#P03

[Physical assignment ARC-SBX-A01-000150#M03](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000150m03)

**Reopen and qualify.** Compare the original terms, fitting data and conditional inputs with the new basis. A changed input can leave the predicted value equal. Retain both derivations and the statement each supports.

Read [VO-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/28-Reusing-a-fitted-analysis.md#1-what-is-fixed) with [Reopening a fitted analysis](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/22-Reopening-a-fitted-analysis.md) · [Issuing a fit or conditional prediction](../../../03-How/01-Stratbox/06-Edition-and-delivery/28-Issuing-a-fit-or-conditional-prediction.md).

## 3. Failure and recovery test

Keep the fitted values and replace a future factor by a later observation available only after the forecast. Reopen the assessment even if the numerical prediction agrees. In another run keep the inputs but return the raw series with no estimate. Withhold an adjustment claim.

For one review keep all five pairs (1, 4), (2, 3), (3, 2), (4, 1) and (5, 11). The positive linear result and the zero rank result belong to the same support. Remove just the last pair on an expressly restricted scope and both results are −1. A chart can motivate that restriction. Preserve the full result and the fact of prior inspection. If a later reference exercise stops early, keep the descriptive comparison and the open inference distinct. Reusing an old rank after a change of permitted peers requires a new assessment.

## 4. Permitted variation

**BOUNDED_OPEN.** The analyst may choose supported estimators, candidate sets and presentation scales. Fix them at the corresponding decision. Verify the same coverage, declared uncertainty and protected evaluation dates before comparing methods.
