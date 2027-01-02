# Who decides what a forecast figure means?

**A recognized number is not yet a calculated estimate or a scored prediction. Keep submitted evidence, calculation basis, eligible actuals and the membership of a joint panel separately recoverable.**

Proposed architecture for Forecast. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Retain original coordinates, confirmed records, revision and interpretation. A direct entry can begin at the confirmed position. A calculation can reference a supplied actual under an explicit role. The historical assessment independently asks when that actual became usable. Storing only a current number would conflate a restatement with what the author originally knew.

**FIXED.** [Document and position register](#arc-sbx-a01-000280) · [Projection calculator](#arc-sbx-a01-000290) · [Forecast assessment](#arc-sbx-a01-000300) · [Contributor combination](#arc-sbx-a01-000310). The [direct bindings](02-Forecast-documents-and-quantities-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000280

**Document and position register.** The document owner retains the submitted evidence and orders accepted changes against a version. A position is identified by its meaning within a contribution. Spreadsheet coordinates locate evidence and may change. The author of a competing submission remains independently identifiable.

[Direct dependencies of document and position register](02-Forecast-documents-and-quantities-dependencies.md#arc-sbx-a01-000280)

#### ARC-SBX-A01-000280#P01

[Physical assignment ARC-SBX-A01-000280#M01](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000280m01)

**Recognize.** Read supplied extent, original coordinates, scenario, measure, valuation, date, locale and unit. Preserve ambiguous matches, unsupported formula results and different roles for identical numbers. Admit an entry only on confirmed correspondence.

Read [FG-01](../../../02-What/02-Forecast/01-Documents-and-scenarios/09-Recognition-and-coverage.md#1-what-was-expected) with [Recognising submitted positions](../../../03-How/02-Forecast/01-Import-and-comparison/03-Recognising-submitted-positions.md) · [Comparing horizons and scenarios](../../../03-How/02-Forecast/01-Import-and-comparison/04-Comparing-horizons-and-scenarios.md) · [Importing a proposed projection](../../../03-How/02-Forecast/01-Import-and-comparison/05-Importing-a-proposed-projection.md) · [Interpreting a returned table](../../../03-How/02-Forecast/01-Import-and-comparison/06-Interpreting-a-returned-table.md).

#### ARC-SBX-A01-000280#P02

[Physical assignment ARC-SBX-A01-000280#M02](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000280m02)

**Compare versions.** Match stable positions across moves and edits. Keep notes, assumptions, calculations, source links and changed visibility with the proposal. Distinguish correction, alternative contribution and quotation.

Read [CM-01](../../../02-What/02-Forecast/01-Documents-and-scenarios/12-Comparing-two-tables.md#1-what-is-the-question) with [Following a position through table changes](../../../03-How/02-Forecast/01-Import-and-comparison/07-Following-a-position-through-table-changes.md) · [Checking an explanation against the table](../../../03-How/02-Forecast/01-Import-and-comparison/08-Checking-an-explanation-against-the-table.md).

#### ARC-SBX-A01-000280#P03

[Physical assignment ARC-SBX-A01-000280#M03](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000280m03)

**Apply a change.** Check the exact predecessor, current authority and complete proposed position set at the change boundary. Commit the new document version with its predecessor, disposition and attribution. An undo is a new change on a verified basis.

Read [FP-01](../../../02-What/02-Forecast/01-Documents-and-scenarios/11-Proposing-a-change.md#1-which-work-would-change) with [Applying and reversing a proposal](../../../03-How/02-Forecast/01-Import-and-comparison/09-Applying-and-reversing-a-proposal.md).

#### ARC-SBX-A01-000280#P04

[Physical assignment ARC-SBX-A01-000280#M04](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000280m04)

**Retain a reviewed view.** Provide immutable references to the original, version and representation actually shown. Return each retained part under its own rights. Preserve an earlier disposition even when the underlying material has expired.

### ARC-SBX-A01-000290

**Projection calculator.** The calculator resolves entered positions, formula outputs, authorized adjustments and explicit overrides for one forecast basis. Preserve the provenance of each alternative even when the numerical answers agree. It may operate on supplied values without access to the statistical library.

[Direct dependencies of projection calculator](02-Forecast-documents-and-quantities-dependencies.md#arc-sbx-a01-000290)

#### ARC-SBX-A01-000290#P01

[Physical assignment ARC-SBX-A01-000290#M01](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000290m01)

**Evaluate.** Take selected inputs, expression, convention, dependencies and precision. Return a recomputable result with discrepancies and missing checks. A stale cached value cannot resolve a dependency conflict. Reassess retained adjustments on a new basis.

Read [AF-01](../../../02-What/02-Forecast/02-Facts-and-calculations/30-Checking-an-adjusted-forecast.md#1-which-statements-need-checking) with [Verifying a forecast adjustment](../../../03-How/02-Forecast/02-Calculation-and-revision/03-Verifying-a-forecast-adjustment.md) · [Selecting and recalculating a forecast value](../../../03-How/02-Forecast/02-Calculation-and-revision/17-Selecting-and-recalculating-a-forecast-value.md) · [Reproducing the arithmetic of a forecast](../../../03-How/02-Forecast/02-Calculation-and-revision/18-Reproducing-the-arithmetic-of-a-forecast.md) · [Resolving discrepancies and missing checks](../../../03-How/02-Forecast/02-Calculation-and-revision/19-Resolving-discrepancies-and-missing-checks.md) · [Carrying or withdrawing an adjustment](../../../03-How/02-Forecast/02-Calculation-and-revision/20-Carrying-or-withdrawing-an-adjustment.md).

#### ARC-SBX-A01-000290#P02

[Physical assignment ARC-SBX-A01-000290#M02](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000290m02)

**Combine quantities.** Check quantity type, period coverage and reset before combining closes, flows, rates, shares and averages. Preserve component weights, conversion basis and residual. An incomplete interval may support an explicitly smaller question.

Read [TC-01](../../../02-What/02-Forecast/02-Facts-and-calculations/03-Closes-flows-and-period-coverage.md#1-what-time-does-each-figure-cover) with [Choosing closes and covering flows](../../../03-How/02-Forecast/02-Calculation-and-revision/21-Choosing-closes-and-covering-flows.md) · [Chaining growth on compatible bases](../../../03-How/02-Forecast/02-Calculation-and-revision/22-Chaining-growth-on-compatible-bases.md) · [Combining rates, shares and averages](../../../03-How/02-Forecast/02-Calculation-and-revision/23-Combining-rates-shares-and-averages.md) · [Converting and reconciling components](../../../03-How/02-Forecast/02-Calculation-and-revision/24-Converting-and-reconciling-components.md).

### ARC-SBX-A01-000300

**Forecast assessment.** The assessment owner distinguishes an input known at origin from an outcome used later. It retains the scheduled evaluation, eligible population and actual information used at each decision. Keep the original result even when a corrected basis permits another calculation.

[Direct dependencies of forecast assessment](02-Forecast-documents-and-quantities-dependencies.md#arc-sbx-a01-000300)

#### ARC-SBX-A01-000300#P01

[Physical assignment ARC-SBX-A01-000300#M01](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000300m01)

**Admit evidence.** Accept a typed observation or a supplied snapshot with its origin and actual availability. Check whether it is context, an operand or a later outcome. Resolve the selected issue and its eligibility independently of numerical agreement.

Read [FU-01](../../../02-What/02-Forecast/02-Facts-and-calculations/13-When-actuals-are-optional.md#1-what-can-stand-alone) with [Choosing the role of a fact](../../../03-How/02-Forecast/02-Calculation-and-revision/04-Choosing-the-role-of-a-fact.md) · [Checking a forecast input at origin](../../../03-How/02-Forecast/02-Calculation-and-revision/05-Checking-a-forecast-input-at-origin.md) · [Reopening a quarterly assessment](../../../03-How/02-Forecast/02-Calculation-and-revision/06-Reopening-a-quarterly-assessment.md) · [Restating a forecast on a revised basis](../../../03-How/02-Forecast/02-Calculation-and-revision/07-Restating-a-forecast-on-a-revised-basis.md) · [Matching observations to forecast issues](../../../03-How/02-Forecast/02-Calculation-and-revision/16-Matching-observations-to-forecast-issues.md).

#### ARC-SBX-A01-000300#P02

[Physical assignment ARC-SBX-A01-000300#M02](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000300m02)

**Score.** Match observation and projection on one basis. Fix sign, evaluation rule, horizon, common periods and treatment of missing outcomes. Keep unresolved cases in the denominator account. Distinguish revisions to truth from changes to the earlier prediction.

Read [QP-01](../../../02-What/02-Forecast/02-Facts-and-calculations/29-When-a-revised-outcome-needs-review.md#1-does-this-forecast-follow-the-source) with [Reviewing a revised outcome](../../../03-How/02-Forecast/02-Calculation-and-revision/08-Reviewing-a-revised-outcome.md) · [Resolving and scoring a forecast](../../../03-How/02-Forecast/02-Calculation-and-revision/09-Resolving-and-scoring-a-forecast.md) · [Explaining a change in error](../../../03-How/02-Forecast/02-Calculation-and-revision/10-Explaining-a-change-in-error.md) · [Comparing forecasts with partial outcomes](../../../03-How/02-Forecast/02-Calculation-and-revision/11-Comparing-forecasts-with-partial-outcomes.md) · [Scoring a path on one history](../../../03-How/02-Forecast/02-Calculation-and-revision/12-Scoring-a-path-on-one-history.md) · [Ranking forecasters with missing cases](../../../03-How/02-Forecast/02-Calculation-and-revision/13-Ranking-forecasters-with-missing-cases.md).

#### ARC-SBX-A01-000300#P03

[Physical assignment ARC-SBX-A01-000300#M03](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000300m03)

**Select at a deadline.** Recover when earlier errors and required inputs became usable. Bound the comparison to choices available then. A result learned after the decision cannot improve its historical selection.

Read [TE-01](../../../02-What/02-Forecast/02-Facts-and-calculations/23-When-past-errors-become-usable.md#1-what-had-become-available) with [Recovering the use of earlier errors](../../../03-How/02-Forecast/02-Calculation-and-revision/14-Recovering-the-use-of-earlier-errors.md) · [Selecting a forecast by a deadline](../../../03-How/02-Forecast/02-Calculation-and-revision/15-Selecting-a-forecast-by-a-deadline.md).

### ARC-SBX-A01-000310

**Contributor combination.** The combination owner turns named contributions into a proposed joint table. Membership, eligibility and weights belong to the proposal. Consolidation confers neither individual agreement nor the authority to issue the result.

[Direct dependencies of contributor combination](02-Forecast-documents-and-quantities-dependencies.md#arc-sbx-a01-000310)

#### ARC-SBX-A01-000310#P01

[Physical assignment ARC-SBX-A01-000310#M01](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000310m01)

**Assemble.** Bind the invited set, received contributions, scenario correspondences and participation conditions. Preserve absences and changes of membership. Return the combined table with its actual contributing set for each position.

Read [TA-01](../../../02-What/02-Forecast/02-Facts-and-calculations/10-Assembling-a-team-position.md#1-how-are-the-participants-contributing) with [Assembling a team forecast](../../../03-How/02-Forecast/02-Calculation-and-revision/25-Assembling-a-team-forecast.md) · [Explaining a change in panel results](../../../03-How/02-Forecast/02-Calculation-and-revision/26-Explaining-a-change-in-panel-results.md).

#### ARC-SBX-A01-000310#P02

[Physical assignment ARC-SBX-A01-000310#M02](../04-Package-layout/01-Portable-documents-and-decisions.md#arc-sbx-a01-000310m02)

**Reconcile.** Compare component means, totals, personal identities and common support on the same weights. Return differences attributable to the panel separately from arithmetic errors. Hold an unsupported total for resolution.

Read [TW-01](../../../02-What/02-Forecast/02-Facts-and-calculations/12-Consistency-of-component-means.md#1-which-figures-were-averaged) with [Testing a table of component means](../../../03-How/02-Forecast/02-Calculation-and-revision/27-Testing-a-table-of-component-means.md).

## 3. Failure and recovery test

Apply 10 percent to a base of 100 at origin. A corrected base of 120 available later yields 132 on restatement. Preserve 110 for the original claim. Present 132 as a separate authored entry and keep its identity different from the calculated 132.

## 4. Permitted variation

**BOUNDED_OPEN.** An author may select supported calculation families, input formats and comparison horizons. The assessment owner fixes the comparison population and information time before scoring. Test empty, revised and partly observed horizons.
