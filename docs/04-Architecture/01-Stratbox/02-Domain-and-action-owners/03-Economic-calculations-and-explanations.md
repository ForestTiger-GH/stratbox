# Which calculation owns the economic claim?

**A numerical answer, the method that qualified it and an analyst's statement about it have different revision histories. The method register governs shared applicability. The analyst remains accountable for the inference drawn from it.**

Proposed architecture for Stratbox. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Capture accepted applicability before evaluating a comparison. Retain the identity of the expression and the method actually used. This permits reopening an earlier calculation after the shared method changes. Replacing older explanations with a single live note would silently change an issued quotation.

**FIXED.** [Methodology register](#arc-sbx-a01-000100) · [Comparison evaluator](#arc-sbx-a01-000110) · [Indicator and interpretation owner](#arc-sbx-a01-000120). The [direct bindings](04-Economic-calculations-and-explanations-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000100

**Methodology register.** The register owns methodology statements, their applicability and succession. An independently changed statement has its own identity and evidence. Keep proposals separate from accepted editions and from an explanation already printed for a recipient.

[Direct dependencies of methodology register](04-Economic-calculations-and-explanations-dependencies.md#arc-sbx-a01-000100)

#### ARC-SBX-A01-000100#P01

[Physical assignment ARC-SBX-A01-000100#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000100m01)

**Propose and decide.** Take the statement, subject, effective period, supporting basis, intended use and predecessor. Decide conflicts and effective scope together with the edition change. A later interpretation cannot silently rewrite an earlier explanation.

Read [MP-01](../../../02-What/01-Stratbox/01-Statistical-objects/20-What-a-methodology-statement-asserts.md#1-what-kind-of-assertion-is-this) with [Qualifying a methodology statement](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/21-Qualifying-a-methodology-statement.md) · [Preparing a methodology edit](../../../03-How/01-Stratbox/01-Discovery-and-preparation/26-Preparing-a-methodology-edit.md) · [Accepting a methodology edition](../../../03-How/01-Stratbox/06-Edition-and-delivery/22-Accepting-a-methodology-edition.md) · [Reviewing a method for shared use](../../../03-How/01-Stratbox/06-Edition-and-delivery/24-Reviewing-a-method-for-shared-use.md).

#### ARC-SBX-A01-000100#P02

[Physical assignment ARC-SBX-A01-000100#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000100m02)

**Explain a position.** Resolve the statement used for a calculation or displayed cell. Return applicability, permitted explanation and any missing basis. Distinguish the method actually used from today's recommendation.

Read [HT-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/17-Which-treatment-applied.md#1-which-decision-is-being-explained) with [Recovering the treatment of a result](../../../03-How/01-Stratbox/05-Execution-and-evidence/22-Recovering-the-treatment-of-a-result.md) · [Associating explanations with positions](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/22-Associating-explanations-with-positions.md) · [Asking for the basis of a result](../../../03-How/01-Stratbox/01-Discovery-and-preparation/27-Asking-for-the-basis-of-a-result.md) · [Presenting methodology on the contents sheet](../../../03-How/01-Stratbox/06-Edition-and-delivery/23-Presenting-methodology-on-the-contents-sheet.md).

#### ARC-SBX-A01-000100#P03

[Physical assignment ARC-SBX-A01-000100#M03](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000100m03)

**Correct a method note.** Identify products and audiences that received the superseded methodological qualification. Preserve the wording and evidence used at issue. Supply a correction request for the affected editions.

Read [HD-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/16-Carrying-and-correcting-explanations.md#1-what-did-this-copy-promise) with [Correcting a delivered explanation](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/17-Correcting-a-delivered-explanation.md).

### ARC-SBX-A01-000110

**Comparison evaluator.** The evaluator returns typed statistical comparisons. Bind the economic question before aligning values. Preserve the reported precision and keep rounding at the selected display boundary. A downstream formula cannot create a missing observation.

[Direct dependencies of comparison evaluator](04-Economic-calculations-and-explanations-dependencies.md#arc-sbx-a01-000110)

#### ARC-SBX-A01-000110#P01

[Physical assignment ARC-SBX-A01-000110#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01)

**Choose a comparison.** Take interval, quantity kind, time basis, method and qualified operands. Select the permitted difference, growth, accumulation, rolling, rate or index calculation. Return a result with its exact comparison basis or the first unmet condition.

Read [LY-01](../../../02-What/01-Stratbox/01-Statistical-objects/21-Choosing-the-comparison-period.md#1-what-does-“previous”-mean) with [Matching the bounds of a comparison](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/23-Matching-the-bounds-of-a-comparison.md) · [Calculating movement and growth](../../../03-How/01-Stratbox/04-Integration-and-calculation/29-Calculating-movement-and-growth.md) · [Measuring activity since reset](../../../03-How/01-Stratbox/04-Integration-and-calculation/30-Measuring-activity-since-reset.md) · [Comparing months from cumulative closes](../../../03-How/01-Stratbox/04-Integration-and-calculation/31-Comparing-months-from-cumulative-closes.md) · [Comparing rolling totals and means](../../../03-How/01-Stratbox/04-Integration-and-calculation/32-Comparing-rolling-totals-and-means.md) · [Calculating annual equivalents and compound rates](../../../03-How/01-Stratbox/04-Integration-and-calculation/33-Calculating-annual-equivalents-and-compound-rates.md) · [Comparing rates, spreads and index readings](../../../03-How/01-Stratbox/04-Integration-and-calculation/34-Comparing-rates-spreads-and-index-readings.md) · [Verifying precision and rounding](../../../03-How/01-Stratbox/08-Recipient-verification/13-Verifying-precision-and-rounding.md) · [Selecting a standard calculation](../../../03-How/01-Stratbox/01-Discovery-and-preparation/28-Selecting-a-standard-calculation.md).

#### ARC-SBX-A01-000110#P02

[Physical assignment ARC-SBX-A01-000110#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m02)

**Build a panel.** Fix required rows, history and exposure before filtering. Track missing contributions, work and evidence against that population. An earlier panel stays reproducible after a correction or a change of membership.

Read [YS-01](../../../02-What/01-Stratbox/03-Operation-contracts/18-One-result-or-a-table.md#1-which-combinations-are-due) with [Defining a comparison table](../../../03-How/01-Stratbox/01-Discovery-and-preparation/29-Defining-a-comparison-table.md) · [Checking required history and common controls](../../../03-How/01-Stratbox/05-Execution-and-evidence/23-Checking-required-history-and-common-controls.md) · [Accounting for a comparison table](../../../03-How/01-Stratbox/08-Recipient-verification/14-Accounting-for-a-comparison-table.md) · [Reopening a comparison and its conclusions](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/18-Reopening-a-comparison-and-its-conclusions.md).

#### ARC-SBX-A01-000110#P03

[Physical assignment ARC-SBX-A01-000110#M03](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03)

**Explain contributions.** Receive a declared total, eligible components, weights, exposures and denominator. Reconcile levels, shares, contributions, price, volume and currency effects. Keep an unassigned residual and a choice of decomposition visible.

Read [YE-01](../../../02-What/01-Stratbox/01-Statistical-objects/29-Shares-and-per-unit-measures.md#1-is-this-a-share) with [Calculating shares and amounts per unit](../../../03-How/01-Stratbox/04-Integration-and-calculation/35-Calculating-shares-and-amounts-per-unit.md) · [Weighting rates and active time](../../../03-How/01-Stratbox/04-Integration-and-calculation/36-Weighting-rates-and-active-time.md) · [Separating rate and composition effects](../../../03-How/01-Stratbox/04-Integration-and-calculation/37-Separating-rate-and-composition-effects.md) · [Measuring contributions to growth](../../../03-How/01-Stratbox/04-Integration-and-calculation/38-Measuring-contributions-to-growth.md) · [Reconciling a total with reported components](../../../03-How/01-Stratbox/08-Recipient-verification/15-Reconciling-a-total-with-reported-components.md) · [Separating price and volume](../../../03-How/01-Stratbox/04-Integration-and-calculation/39-Separating-price-and-volume.md) · [Reconciling currency and balance movements](../../../03-How/01-Stratbox/04-Integration-and-calculation/40-Reconciling-currency-and-balance-movements.md).

#### ARC-SBX-A01-000110#P04

[Physical assignment ARC-SBX-A01-000110#M04](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m04)

**Place in context.** Resolve peers, ties, date range and common information before ranking. To attribute a difference to a revision, hold the reference calculation constant or report the other changes.

Read [YM-01](../../../02-What/01-Stratbox/01-Statistical-objects/36-Peer-ranks-and-historical-context.md#1-who-belongs-in-the-comparison) with [Checking rank and historical context](../../../03-How/01-Stratbox/04-Integration-and-calculation/41-Checking-rank-and-historical-context.md) · [Attributing a change between issues](../../../03-How/01-Stratbox/04-Integration-and-calculation/42-Attributing-a-change-between-issues.md).

### ARC-SBX-A01-000120

**Indicator and interpretation owner.** This owner binds an analyst's expression or interpretation to its exact supporting observations. A personal definition and a quotation about a standard calculation both need their own versions. Shared acceptance remains a methodology decision. Publication belongs to the party authorized to replace the issued statement.

[Direct dependencies of indicator and interpretation owner](04-Economic-calculations-and-explanations-dependencies.md#arc-sbx-a01-000120)

#### ARC-SBX-A01-000120#P01

[Physical assignment ARC-SBX-A01-000120#M01](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m01)

**Bind an expression.** Take named operands, operations, units, periods, missing-value policy and declared use. Check dependencies, dimensions, allowed functions and termination before evaluation. A reference back to an unfinished definition cannot establish a value.

Read [YA-01](../../../02-What/01-Stratbox/03-Operation-contracts/21-Defining-a-personal-indicator.md#1-what-can-i-define) with [Defining a personal indicator from a worked comparison](../../../03-How/01-Stratbox/01-Discovery-and-preparation/30-Defining-a-personal-indicator.md) · [Checking a personal expression](../../../03-How/01-Stratbox/04-Integration-and-calculation/43-Checking-a-personal-expression.md).

#### ARC-SBX-A01-000120#P02

[Physical assignment ARC-SBX-A01-000120#M02](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m02)

**Reopen an indicator.** Resolve each dependency and permission at the requested edition. Return the retained result with scope or prepare a separately identified recalculation. A matching title under another author cannot substitute for definition identity.

Read [YO-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/22-Reusing-a-defined-indicator.md#1-what-did-the-colleague-receive) with [Reopening an indicator from another analyst](../../../03-How/01-Stratbox/08-Recipient-verification/16-Reopening-an-indicator-from-another-analyst.md).

#### ARC-SBX-A01-000120#P03

[Physical assignment ARC-SBX-A01-000120#M03](../05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m03)

**Correct an interpretation.** Trace an issued passage to its author, conditions, points and component claims. Test each premise even if the total is unchanged. Record the correction, disclosure limits and affected uses. A claim that both groups fell can fail while their mean stays 8.4 percent.

Read [YQ-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/19-Quoting-and-correcting-an-explanation.md#1-what-exactly-was-asserted) with [Correcting an analytical explanation](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/19-Correcting-an-analytical-explanation.md).

## 3. Failure and recovery test

With weights 0.1 and 0.9 the rates 3 and 9 percent give 8.4 percent. The rates 12 and 8 percent also give 8.4. Relative to 4 and 10 the first pair both fell. In the second pair one rose. Reopen the statement even if the workbook displays the same total.

## 4. Permitted variation

**BOUNDED_OPEN.** An analyst may select a supported decomposition or comparison family at preparation. Retain the choice, inputs, denominator, unit and unexplained residual. Changing the family requires another identified calculation.
