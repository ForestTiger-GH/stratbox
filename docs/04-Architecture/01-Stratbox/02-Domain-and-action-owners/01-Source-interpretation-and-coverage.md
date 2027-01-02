# Who qualifies a publisher's observations?

**Source identity and interpretation are separate decisions. The catalogue establishes the occurrence available to a reader. The interpreter establishes which economic claim the occurrence supports.**

Proposed architecture for Stratbox. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Select a Russian or world source by its supported operation. Issuer location is separate from the territory observed. A monitoring-only appearance can yield a dated notice without a table. Delegate interpretation by publication family. A single generic spreadsheet parser would retain coordinates but lose distinctions such as an office count versus a bank count or a flow versus a closing balance.

**FIXED.** [Publisher and issue catalogue](#arc-sbx-a01-000040) · [Supplied report reader](#arc-sbx-a01-000050) · [Banking statistics interpreter](#arc-sbx-a01-000060) · [Enterprise register interpreter](#arc-sbx-a01-000070) · [Fiscal statement interpreter](#arc-sbx-a01-000080) · [Economic and population interpreter](#arc-sbx-a01-000090). The [direct bindings](02-Source-interpretation-and-coverage-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000040

**Publisher and issue catalogue.** The catalogue owns the economic identity and dated availability of a publication. Keep the outside observation, retained occurrence, interpretation and current choice distinct. Repeating an unchanged download can add evidence of availability without introducing a different value.

[Direct dependencies of publisher and issue catalogue](02-Source-interpretation-and-coverage-dependencies.md#arc-sbx-a01-000040)

#### ARC-SBX-A01-000040#P01

[Physical assignment ARC-SBX-A01-000040#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m01)

**Identify.** Receive a publisher, dataset, monitored location or supplied occurrence. Return a scoped identity, evidence for the claim, eligible operations and unresolved interpretation. Preserve the difference between where an issuer is listed and what economy the table describes.

Read [PC-01](../../../02-What/01-Stratbox/02-Publisher-coverage/01-Publishers-and-source-capabilities.md#1-who-issued-it) with [Choosing a publisher and source](../../../03-How/01-Stratbox/01-Discovery-and-preparation/10-Choosing-a-publisher-and-source.md) · [Qualifying a source table for a particular use](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/01-Qualifying-a-source-table.md).

#### ARC-SBX-A01-000040#P02

[Physical assignment ARC-SBX-A01-000040#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02)

**Select.** Resolve the required issue as known to a specified participant at a cutoff. Retain the basis of an earlier saved choice. If two admissible releases conflict, return the competing candidates and withhold the dependent use.

Read [FS-06](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md#4-what-to-save) with [Reopening a saved selection](../../../03-How/01-Stratbox/01-Discovery-and-preparation/14-Reopening-a-saved-selection.md) · [Selecting an issue at a cutoff](../../../03-How/01-Stratbox/01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md) · [Resolving competing calculations](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/13-Resolving-competing-calculations.md).

#### ARC-SBX-A01-000040#P03

[Physical assignment ARC-SBX-A01-000040#M03](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m03)

**Observe.** Compare the last supported publication state with a dated observation. Report discovery, evidence of change and any time interval still unobserved. Create separate notice intentions, each with its own status. A missed visit cannot be reconstructed from a later successful read.

Read [QA-01](../../../02-What/01-Stratbox/02-Publisher-coverage/26-Release-stages-and-revised-dates.md#1-which-date-applies) with [Dating a change in a release](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/09-Dating-a-change-in-a-release.md) · [Recording and delivering publication notices](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/10-Recording-and-delivering-publication-notices.md).

#### ARC-SBX-A01-000040#P04

[Physical assignment ARC-SBX-A01-000040#M04](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04)

**Trace impact.** Accept corrected or withdrawn occurrences. Traverse known dependent selections and retained quotations, report gaps in lineage, keep intervening uses and qualify the historical replay.

Read [QH-01](../../../02-What/01-Stratbox/03-Operation-contracts/35-Checking-the-reach-of-a-revision.md#1-what-population-is-covered) with [Finding the uses of a correction](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md) · [Replaying a history of corrections](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/12-Replaying-a-history-of-corrections.md).

### ARC-SBX-A01-000050

**Supplied report reader.** A supplied workbook is evidence in its own right. Keep the receipt and edition of the supplied report separate from the normalized observations extracted from it. The owner also defines what counts as an intact collection when the original reports must go to a reader.

[Direct dependencies of supplied report reader](02-Source-interpretation-and-coverage-dependencies.md#arc-sbx-a01-000050)

#### ARC-SBX-A01-000050#P01

[Physical assignment ARC-SBX-A01-000050#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000050m01)

**Recognize supply.** Accept a source envelope, claimed report family and native issue. Distinguish duplicate delivery, correction and overlapping alternative. Establish the interpretation basis, table and exact occurrence evidence for each candidate. Return the qualified extent, unresolved competing claims and observed gaps. An unreadable workbook may retain its identity for unchanged carriage.

Read [DR-01](../../../02-What/01-Stratbox/02-Publisher-coverage/24-Frank-RG-supplied-reports.md#1-what-the-supplier-provided) with [Identifying supplied Frank RG reports](../../../03-How/01-Stratbox/02-Collection-and-decoding/06-Identifying-supplied-Frank-RG-reports.md) · [Choosing between Frank RG deliveries](../../../03-How/01-Stratbox/01-Discovery-and-preparation/22-Choosing-between-Frank-RG-deliveries.md) · [Reading a Frank RG workbook](../../../03-How/01-Stratbox/02-Collection-and-decoding/07-Reading-a-Frank-RG-workbook.md).

#### ARC-SBX-A01-000050#P02

[Physical assignment ARC-SBX-A01-000050#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000050m02)

**Read the comparison.** Return qualified retail positions and matched populations. For balances bind the actual day. For issuance and refinancing bind both interval limits, the inclusion relation and whether the amount is cumulative. Preserve bank and territorial roles, coverage, scale and precision. Require both sides of each change and all components needed for its basis. Keep an unmatched member outside a continuing panel. Return the operands and qualification to the requested calculation. A supported commercial panel cannot establish the entire market.

Read [DS-01](../../../02-What/01-Stratbox/03-Operation-contracts/03-Selecting-observations-in-a-report.md#1-what-is-due) with [Selecting Frank RG observations](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/05-Selecting-Frank-RG-observations.md) · [Comparing retail banking amounts](../../../03-How/01-Stratbox/04-Integration-and-calculation/10-Comparing-retail-banking-amounts.md).

#### ARC-SBX-A01-000050#P03

[Physical assignment ARC-SBX-A01-000050#M03](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000050m03)

**Specify a delivery.** Return the exact ordered originals and qualifications owed for the archive. Independently determine which occurrences can enter an explicitly approved local change and which originals and associations require recoverable protection. Give the effect owner one bounded action set with predecessors, dependencies, approval and recovery terms. Reconcile retained originals, outgoing membership and previous destinations against its actual dispositions. A reading, election or archive order alone never authorizes a source change.

Read [DZ-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/08-Report-archives-and-receipts.md#1-what-the-archive-must-contain) with [Delivering a ZIP of supplied reports](../../../03-How/01-Stratbox/06-Edition-and-delivery/11-Delivering-a-ZIP-of-supplied-reports.md) · [Reconciling changes to supplied reports](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/16-Reconciling-changes-to-supplied-reports.md).

### ARC-SBX-A01-000060

**Banking statistics interpreter.** This element interprets banking publications under the method applicable to each series. It owns population and measurement decisions. It can refuse an unsupported comparison without disqualifying a separately reported amount. Each output carries issuer, release, method, selection and unresolved extent.

[Direct dependencies of banking statistics interpreter](02-Source-interpretation-and-coverage-dependencies.md#arc-sbx-a01-000060)

#### ARC-SBX-A01-000060#P01

[Physical assignment ARC-SBX-A01-000060#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m01)

**Network and credit.** Resolve the unit of an office count, bank scope, geography and observation date separately from resident denominators. For lending and funding distinguish flows, balances, currencies and rates. Require eligible monthly disbursements for a quarterly sum and explicit coverage for industry combinations.

Read [BO-01](../../../02-What/01-Stratbox/02-Publisher-coverage/05-Bank-of-Russia-office-counts.md#1-which-observation) with [Reading bank and territorial office counts](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/06-Reading-bank-and-territorial-office-counts.md) · [Calculating office network change and density](../../../03-How/01-Stratbox/04-Integration-and-calculation/11-Calculating-office-network-change-and-density.md) · [Selecting lending and funding tables](../../../03-How/01-Stratbox/02-Collection-and-decoding/08-Selecting-lending-and-funding-tables.md) · [Identifying the lending measure](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/07-Identifying-the-lending-measure.md) · [Building quarterly and annual loan disbursements](../../../03-How/01-Stratbox/04-Integration-and-calculation/12-Building-quarterly-and-annual-loan-disbursements.md) · [Checking overdue shares and currency components](../../../03-How/01-Stratbox/04-Integration-and-calculation/13-Checking-overdue-shares-and-currency-components.md) · [Calculating agribusiness and forestry aggregates](../../../03-How/01-Stratbox/04-Integration-and-calculation/14-Calculating-agribusiness-and-forestry-aggregates.md).

#### ARC-SBX-A01-000060#P02

[Physical assignment ARC-SBX-A01-000060#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02)

**Reporting forms.** Qualify the reporting institution or group, dated form, encoding, account window and sign convention. Keep direct indicators distinct from formula contributions. A failed component blocks its dependent total. Return the expected form positions for recipient comparison.

Read [BF-01](../../../02-What/01-Stratbox/02-Publisher-coverage/08-Reporting-forms-and-registered-subjects.md#1-publication-and-question) with [Selecting reporting forms, banks and groups](../../../03-How/01-Stratbox/01-Discovery-and-preparation/23-Selecting-reporting-forms-banks-and-groups.md) · [Converting and reopening DBF issues](../../../03-How/01-Stratbox/02-Collection-and-decoding/10-Converting-and-reopening-DBF-issues.md) · [Reading account windows on form 101](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/08-Reading-account-windows-on-form-101.md) · [Evaluating bank statement formulas](../../../03-How/01-Stratbox/04-Integration-and-calculation/15-Evaluating-bank-statement-formulas.md) · [Reading direct indicators and signed adjustments](../../../03-How/01-Stratbox/04-Integration-and-calculation/16-Reading-direct-indicators-and-signed-adjustments.md) · [Producing and checking a bank form workbook](../../../03-How/01-Stratbox/06-Edition-and-delivery/12-Producing-and-checking-a-bank-form-workbook.md).

#### ARC-SBX-A01-000060#P03

[Physical assignment ARC-SBX-A01-000060#M03](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m03)

**Project finance.** Bind the survey, escrow population, unit, period and publication cycle. Test the continuity of the history before comparing releases. Report a definition change separately from a measured movement.

Read [HP-01](../../../02-What/01-Stratbox/02-Publisher-coverage/10-Housing-project-finance-surveys.md#1-issue-and-territory) with [Reading housing project finance surveys](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/09-Reading-housing-project-finance-surveys.md) · [Comparing escrow accounts and monthly releases](../../../03-How/01-Stratbox/04-Integration-and-calculation/17-Comparing-escrow-accounts-and-monthly-releases.md) · [Checking a project finance history](../../../03-How/01-Stratbox/06-Edition-and-delivery/13-Checking-a-project-finance-history.md).

#### ARC-SBX-A01-000060#P04

[Physical assignment ARC-SBX-A01-000060#M04](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m04)

**Regional credit.** Resolve the SORS population and eligible sector bridge. Bind a common input and cost envelope to alternative reconstructions. Preserve the original amount, estimated components and uncertainty. Reconcile the table with the independently specified required regions.

Read [SV-01](../../../02-What/01-Stratbox/02-Publisher-coverage/11-SORS-credit-source-populations.md#1-stock-selection) with [Qualifying the SORS credit populations](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/10-Qualifying-the-SORS-credit-populations.md) · [Controlling a regional credit inquiry](../../../03-How/01-Stratbox/05-Execution-and-evidence/21-Controlling-a-regional-credit-inquiry.md) · [Reconstructing regional corporate credit](../../../03-How/01-Stratbox/04-Integration-and-calculation/18-Reconstructing-regional-corporate-credit.md) · [Testing industry correspondences](../../../03-How/01-Stratbox/04-Integration-and-calculation/19-Testing-industry-correspondences.md) · [Comparing credit estimates under one budget](../../../03-How/01-Stratbox/04-Integration-and-calculation/20-Comparing-credit-estimates-under-one-budget.md) · [Verifying regional credit tables](../../../03-How/01-Stratbox/08-Recipient-verification/11-Verifying-regional-credit-tables.md).

#### ARC-SBX-A01-000060#P05

[Physical assignment ARC-SBX-A01-000060#M05](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m05)

**Rolling monetary and debt series.** Accept a native series, eligible edition, role, period and bounded evidence from the original tables. Resolve monetary, balance, exchange, household, external debt and securities readings against their full published hierarchy. Keep each debt range, row and maturity basis. Settle an equivalent tie by a declared representative rule. Require a supported selection among differing readings. Return the native positions, unresolved alternatives, missing controls and limits of any independent comparison. A selected quotation establishes neither precedence across releases nor admission to Universe.

Read [RS-01](../../../02-What/01-Stratbox/02-Publisher-coverage/07-Rolling-statistical-tables.md#1-selection-and-evidence) with [Reconciling rolling statistical tables](../../../03-How/01-Stratbox/02-Collection-and-decoding/09-Reconciling-rolling-statistical-tables.md).

### ARC-SBX-A01-000070

**Enterprise register interpreter.** The interpreter distinguishes legal entities, establishments and register populations. Freeze the effective register snapshot and the dated population rule together. An unresolved historical correspondence stays visible when the reporting date moves.

[Direct dependencies of enterprise register interpreter](02-Source-interpretation-and-coverage-dependencies.md#arc-sbx-a01-000070)

#### ARC-SBX-A01-000070#P01

[Physical assignment ARC-SBX-A01-000070#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m01)

**Read a register.** Select the dated FNS material and parse the applicable legal-entity or SME totals. Count the requested population and test the actual breakdown. A release locator alone supplies no count.

Read [FR-01](../../../02-What/01-Stratbox/02-Publisher-coverage/12-Federal-Tax-Service-publications.md#1-select-the-issue-behind-a-month) with [Finding dated FNS register material](../../../03-How/01-Stratbox/02-Collection-and-decoding/11-Finding-dated-FNS-register-material.md) · [Reading legal entity counts in form 1-YUR](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/11-Reading-legal-entity-counts-in-form-1-YUR.md) · [Validating SME register counts](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/12-Validating-SME-register-counts.md).

#### ARC-SBX-A01-000070#P02

[Physical assignment ARC-SBX-A01-000070#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000070m02)

**Compare and return.** Attach the mapping between the source date and requested period, measures, exclusions and reusable descriptors. Check common population and available history before comparison. Expose a missing denominator separately from zero.

Read [SC-01](../../../02-What/01-Stratbox/01-Statistical-objects/12-Register-subtotals-changes-and-shares.md#1-choose-a-reported-or-calculated-result) with [Calculating and disclosing register measures](../../../03-How/01-Stratbox/04-Integration-and-calculation/21-Calculating-and-disclosing-register-measures.md) · [Preparing and reusing register records](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/13-Preparing-and-reusing-register-records.md) · [Closing a register comparison](../../../03-How/01-Stratbox/06-Edition-and-delivery/14-Closing-a-register-comparison.md).

### ARC-SBX-A01-000080

**Fiscal statement interpreter.** The fiscal interpreter separates budget execution from fund balances and valuation changes. Keep the source column and basis with every reading so a year-to-date headline can coexist with a quarterly increment.

[Direct dependencies of fiscal statement interpreter](02-Source-interpretation-and-coverage-dependencies.md#arc-sbx-a01-000080)

#### ARC-SBX-A01-000080#P01

[Physical assignment ARC-SBX-A01-000080#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m01)

**Qualify a statement.** Resolve the eligible Minfin report, budget scope, line identity and release. Separate recorded cash movement from reported value. Reconcile converted deposits on the declared dates without merging two currency bases.

Read [MF-01](../../../02-What/01-Stratbox/02-Publisher-coverage/15-Ministry-of-Finance-publications.md#1-thirteen-independent-selections) with [Selecting budget and fund publications](../../../03-How/01-Stratbox/02-Collection-and-decoding/12-Selecting-budget-and-fund-publications.md) · [Matching budget execution lines](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/14-Matching-budget-execution-lines.md) · [Reading National Wealth Fund movements](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/15-Reading-National-Wealth-Fund-movements.md) · [Checking fund reports and converted deposits](../../../03-How/01-Stratbox/02-Collection-and-decoding/13-Checking-fund-reports-and-converted-deposits.md).

#### ARC-SBX-A01-000080#P02

[Physical assignment ARC-SBX-A01-000080#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m02)

**Reconcile an interval.** Check signs, residual, reset, earlier release and available components. Return qualified budget flows, ratios or a fund movement with unexplained balance. A different valuation can change a balance without providing new spending.

Read [BC-01](../../../02-What/01-Stratbox/01-Statistical-objects/13-Budget-balances-and-release-comparisons.md#1-three-numbers-for-one-interval) with [Reconciling budget balances and releases](../../../03-How/01-Stratbox/04-Integration-and-calculation/22-Reconciling-budget-balances-and-releases.md) · [Calculating budget increments and ratios](../../../03-How/01-Stratbox/04-Integration-and-calculation/23-Calculating-budget-increments-and-ratios.md) · [Explaining a fund position change](../../../03-How/01-Stratbox/04-Integration-and-calculation/24-Explaining-a-fund-position-change.md).

#### ARC-SBX-A01-000080#P03

[Physical assignment ARC-SBX-A01-000080#M03](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000080m03)

**Supply a fiscal view.** Keep observations and their evidence addressable and provide the expected overview and national positions with captions. Block a cumulative caption on an increment and conversely.

Read [FT-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/09-Fiscal-tables-and-evidence.md#1-what-the-name-and-header-can-establish) with [Preserving fiscal observations and evidence](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/16-Preserving-fiscal-observations-and-evidence.md) · [Delivering fiscal overviews and national rows](../../../03-How/01-Stratbox/06-Edition-and-delivery/15-Delivering-fiscal-overviews-and-national-rows.md).

### ARC-SBX-A01-000090

**Economic and population interpreter.** The interpreter owns the dated publication rules for economic indicators and population, including changes in classification, geography and frequency. Preserve direct reports separately from reconstructed levels. A substituted denominator changes the analytical use even when the displayed quotient agrees.

[Direct dependencies of economic and population interpreter](02-Source-interpretation-and-coverage-dependencies.md#arc-sbx-a01-000090)

#### ARC-SBX-A01-000090#P01

[Physical assignment ARC-SBX-A01-000090#M01](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m01)

**Read economic indicators.** Bind a Rosstat issue, selected KEP2 cells and the comparison base of an industrial index. Require the exact reference period and classification for growth. Preserve distinct reported readings at the same printed date.

Read [RX-01](../../../02-What/01-Stratbox/02-Publisher-coverage/19-Rosstat-publications-and-document-evidence.md#1-five-publication-channels) with [Selecting Rosstat issues and report evidence](../../../03-How/01-Stratbox/02-Collection-and-decoding/14-Selecting-Rosstat-issues-and-report-evidence.md) · [Reading KEP2 indicators](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/17-Reading-KEP2-indicators.md) · [Reading regional industrial comparisons](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/18-Reading-regional-industrial-comparisons.md) · [Calculating growth and comparing indices](../../../03-How/01-Stratbox/04-Integration-and-calculation/25-Calculating-growth-and-comparing-indices.md) · [Checking economic indicator tables](../../../03-How/01-Stratbox/06-Edition-and-delivery/16-Checking-economic-indicator-tables.md).

#### ARC-SBX-A01-000090#P02

[Physical assignment ARC-SBX-A01-000090#M02](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m02)

**Resolve population.** Use the municipality and locality correspondence valid at the decision date. Qualify the issue available at the cutoff. Record the direct or derived denominator and the date to which it refers before computing a per-resident result.

Read [PB-01](../../../02-What/01-Stratbox/02-Publisher-coverage/22-Population-bulletins-and-January-estimates.md#1-the-requested-table) with [Locating population tables by issue](../../../03-How/01-Stratbox/02-Collection-and-decoding/15-Locating-population-tables-by-issue.md) · [Resolving municipalities and localities](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/19-Resolving-municipalities-and-localities.md) · [Choosing a population edition at a cutoff](../../../03-How/01-Stratbox/01-Discovery-and-preparation/24-Choosing-a-population-edition-at-a-cutoff.md) · [Reconciling population and per-resident measures](../../../03-How/01-Stratbox/04-Integration-and-calculation/26-Reconciling-population-and-per-resident-measures.md).

#### ARC-SBX-A01-000090#P03

[Physical assignment ARC-SBX-A01-000090#M03](../05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000090m03)

**Carry a replacement.** Return the compact population table, effective placement and exact changed positions. Recheck dependent January readings and preserve the earlier selection for historical claims.

Read [PT-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/11-Compact-population-tables.md#1-collection-and-filenames) with [Preparing compact population tables](../../../03-How/01-Stratbox/03-Interpretation-and-alignment/20-Preparing-compact-population-tables.md) · [Placing and correcting January population](../../../03-How/01-Stratbox/06-Edition-and-delivery/17-Placing-and-correcting-January-population.md).

## 3. Failure and recovery test

Receive a later issue with identical bytes and a newly dated territorial split. Preserve both occurrences. Keep a valid earlier comparison. Hold an allocation across successor areas when no correspondence supports it. Remove a month from a reported loan flow. An end balance cannot complete the disbursement sum.

For the same debt position let a second range repeat the amount and change the maturity basis. Return both readings. Withhold an automatic tie and keep a later explicit choice within its permitted use. Remove the second range from a filtered copy. The copy cannot establish that the original had one candidate.

## 4. Permitted variation

**BOUNDED_OPEN.** A family maintainer can share extraction machinery when the issue identity, field interpretation and observed gaps agree. Test against a changed worksheet, overlapping period and different register population before widening scope.
