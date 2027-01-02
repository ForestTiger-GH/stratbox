# Who makes an edition available?

**An integrated data edition, an economic workbook and an issued reader product have different commit points. The report owner can use qualified records directly when no integrated publication is requested.**

Proposed architecture for Stratbox. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

Admission to Universe requires full harmonisation for the declared use. A storage adapter supplies stable edition access. It cannot change the logical selection. Book assembly begins from required positions and can take qualified records directly to wiki. Rendering and actual issue follow separate checks. Treating every file write as a publication would expose mixtures of successive editions.

**FIXED.** [Universe edition owner](#arc-sbx-a01-000190) · [Economic book assembly](#arc-sbx-a01-000200) · [Report presentation](#arc-sbx-a01-000210) · [Issue and correction authority](#arc-sbx-a01-000220). The [direct bindings](04-Editions-and-reader-products-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000190

**Universe edition owner.** This authority owns the integrated edition and the logical query result. Storage adapters implement its persistence contract. A database's latest physical rows, successful file replacement or an in-memory table are insufficient to establish the current edition.

[Direct dependencies of universe edition owner](04-Editions-and-reader-products-dependencies.md#arc-sbx-a01-000190)

#### ARC-SBX-A01-000190#P01

[Physical assignment ARC-SBX-A01-000190#M01](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m01)

**Qualify a contribution.** Take identified records and versions of definitions, correspondence rules and coverage. Reject unharmonised contributions. Keep a forecast's role distinct from an observation even at a matching date. The result is a qualified candidate and unresolved set.

Read [UE-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md#1-which-contributions-qualify) with [Admitting a Universe edition](../../../03-How/01-Stratbox/04-Integration-and-calculation/07-Admitting-a-Universe-edition.md).

#### ARC-SBX-A01-000190#P02

[Physical assignment ARC-SBX-A01-000190#M02](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m02)

**Read a selection.** Pin an edition, ordered positions, purpose and access scope for the entire query. Return membership, actual values, units, status and support. Require the same logical selection from each eligible adapter, including missing members and ties. Compare a supplied selection independently.

Read [UE-05](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md#3-what-the-query-must-preserve) with [Reading one Universe edition across engines](../../../03-How/01-Stratbox/04-Integration-and-calculation/08-Reading-one-Universe-edition-across-engines.md) · [Comparing a supplied and an integrated selection](../../../03-How/01-Stratbox/04-Integration-and-calculation/09-Comparing-a-supplied-and-an-integrated-selection.md).

#### ARC-SBX-A01-000190#P03

[Physical assignment ARC-SBX-A01-000190#M03](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m03)

**Commit or inquire.** Check predecessor, complete membership, effective right and durable availability together. Publish one designation with its decision history. Recover it by original intention after loss. A stale preparer cannot displace a later edition.

Read [UE-08](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/03-Harmonised-Universe-editions.md#4-who-may-make-an-edition-available) with [Publishing and recovering a Universe edition](../../../03-How/01-Stratbox/06-Edition-and-delivery/10-Publishing-and-recovering-a-Universe-edition.md).

#### ARC-SBX-A01-000190#P04

[Physical assignment ARC-SBX-A01-000190#M04](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m04)

**Require storage.** The adapter must retain an immutable candidate, conditional designation, consistent reads at the selected version and their recovery evidence for the promised term. Refuse an unsupported mode before acquiring a publisher role. A read-only adapter can still serve a qualified read.

### ARC-SBX-A01-000200

**Economic book assembly.** An economic book begins with a roster of expected positions. The assembler owns the roster and its qualifications independently of filled sheets. It supplies a complete candidate or a result explicitly limited to supported members. A single national check can invalidate a claim about a whole set.

[Direct dependencies of economic book assembly](04-Editions-and-reader-products-dependencies.md#arc-sbx-a01-000200)

#### ARC-SBX-A01-000200#P01

[Physical assignment ARC-SBX-A01-000200#M01](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m01)

**Order and align.** Bind the release profile, region list, calendar, measure definitions and applicable histories. Resolve the common close and each permitted source-date adjustment. Keep actual source dates and gaps.

Read [EQ-01](../../../02-What/01-Stratbox/03-Operation-contracts/05-Economic-book-requests.md#1-choose-the-offer-and-its-scope) with [Ordering an economic book edition](../../../03-How/01-Stratbox/01-Discovery-and-preparation/25-Ordering-an-economic-book-edition.md) · [Assigning measures to a common close](../../../03-How/01-Stratbox/04-Integration-and-calculation/27-Assigning-measures-to-a-common-close.md).

#### ARC-SBX-A01-000200#P02

[Physical assignment ARC-SBX-A01-000200#M02](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m02)

**Assemble books.** Build the monthly, quarterly and annual regional rosters and the macroeconomic sheets. Reconcile national values across their required appearances. An omitted national cell on both sides fails the required-position check.

Read [RG-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/09-Regional-book-membership.md#1-recognize-the-three-offers) with [Assembling the regional book trio](../../../03-How/01-Stratbox/06-Edition-and-delivery/18-Assembling-the-regional-book-trio.md) · [Counting regional obligations](../../../03-How/01-Stratbox/06-Edition-and-delivery/19-Counting-regional-obligations.md) · [Assembling the macroeconomic book](../../../03-How/01-Stratbox/06-Edition-and-delivery/20-Assembling-the-macroeconomic-book.md) · [Matching country observations across books](../../../03-How/01-Stratbox/04-Integration-and-calculation/28-Matching-country-observations-across-books.md).

#### ARC-SBX-A01-000200#P03

[Physical assignment ARC-SBX-A01-000200#M03](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000200m03)

**Check readings.** Require readable indicator, agency, unit, date and coverage. Compare the recipient's actual cells and explanations with the requested roster. Preserve distinctions among absent, withheld, rounded and measured zero.

Read [WR-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/12-Reading-an-economic-workbook.md#1-find-the-right-sheet-and-position) with [Presenting economic workbooks](../../../03-How/01-Stratbox/06-Edition-and-delivery/21-Presenting-economic-workbooks.md) · [Checking an economic figure and its use](../../../03-How/01-Stratbox/08-Recipient-verification/12-Checking-an-economic-figure-and-its-use.md).

### ARC-SBX-A01-000210

**Report presentation.** The presentation owner transforms an already qualified answer into a required table, figure or report treatment. It owns the meaning of the representation. A renderer supplies measurements or drawing capability. Redrawing cannot select a new sample or recalculate a fit.

[Direct dependencies of report presentation](04-Editions-and-reader-products-dependencies.md#arc-sbx-a01-000210)

#### ARC-SBX-A01-000210#P01

[Physical assignment ARC-SBX-A01-000210#M01](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m01)

**Describe a view.** Bind each mark and cell to its exact position, value, role, scale, unit and gap rule. Specify the accessible reading and inspect a reduced view against the underlying dates. Preserve the difference between observation, estimate and future scenario.

Read [TB-01](../../../02-What/01-Stratbox/03-Operation-contracts/30-An-analytical-answer-without-graphics.md#1-what-can-i-ask-for-directly) with [Using an analytical answer without graphics](../../../03-How/01-Stratbox/06-Edition-and-delivery/29-Using-an-analytical-answer-without-graphics.md) · [Drawing dated amounts and index comparisons](../../../03-How/01-Stratbox/06-Edition-and-delivery/30-Drawing-dated-amounts-and-index-comparisons.md) · [Checking a scatter plot and its line](../../../03-How/01-Stratbox/06-Edition-and-delivery/31-Checking-a-scatter-plot-and-its-line.md) · [Separating observations, fits and predictions](../../../03-How/01-Stratbox/06-Edition-and-delivery/32-Separating-observations-fits-and-predictions.md).

#### ARC-SBX-A01-000210#P02

[Physical assignment ARC-SBX-A01-000210#M02](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m02)

**Detach a copy.** Select the permitted values, explanation, legend, basis and qualifications needed away from the session. A pasted number and a standalone conclusion have different context requirements. Return a qualified copy or withhold the use.

Read [TR-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/25-Copying-a-number-or-a-table.md#1-which-number-am-i-taking) with [Copying a number or data table](../../../03-How/01-Stratbox/06-Edition-and-delivery/33-Copying-a-number-or-data-table.md) · [Preparing a detached figure or summary](../../../03-How/01-Stratbox/06-Edition-and-delivery/34-Preparing-a-detached-figure-or-summary.md).

#### ARC-SBX-A01-000210#P03

[Physical assignment ARC-SBX-A01-000210#M03](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000210m03)

**Verify a treatment.** Resolve the style and resources for this use. Test the final output under the actual page and display limits. If the minus sign disappears, reject the reading even though the stored value survives.

Read [SA-01](../../../02-What/01-Stratbox/03-Operation-contracts/36-Requesting-a-report-treatment.md#1-what-must-remain-the-same) with [Requesting a report treatment for a specific use](../../../03-How/01-Stratbox/01-Discovery-and-preparation/36-Requesting-a-report-treatment.md) · [Checking a common treatment across reports](../../../03-How/01-Stratbox/06-Edition-and-delivery/35-Checking-a-common-treatment-across-reports.md) · [Checking an issued report and its basis](../../../03-How/01-Stratbox/08-Recipient-verification/24-Checking-an-issued-report-and-its-basis.md).

### ARC-SBX-A01-000220

**Issue and correction authority.** The release authority keeps the designation history of reader products. It owns which complete set was issued and what correction is due. A recipient or external service still decides the external effect. Preserve its evidence independently of the current issue.

[Direct dependencies of issue and correction authority](04-Editions-and-reader-products-dependencies.md#arc-sbx-a01-000220)

#### ARC-SBX-A01-000220#P01

[Physical assignment ARC-SBX-A01-000220#M01](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m01)

**Designate.** Accept the candidate, intended use, predecessor and complete roster. Make the qualified set and decision visible together. A lost decision reply is resolved against that history before admitting a competing successor.

Read [XN-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/17-From-a-release-to-a-quoted-comparison.md#1-what-event-starts-the-inquiry) with [Quoting a comparison from a release](../../../03-How/01-Stratbox/06-Edition-and-delivery/07-Quoting-a-comparison-from-a-release.md) · [Replacing an economic book set](../../../03-How/01-Stratbox/06-Edition-and-delivery/08-Replacing-an-economic-book-set.md).

#### ARC-SBX-A01-000220#P02

[Physical assignment ARC-SBX-A01-000220#M02](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m02)

**Inspect and correct.** Read back the actual destination and the earlier statement. Locate affected readers and intervening uses. Commit a correction or withdrawal with its scope, while leaving any unresolved receipt open.

Read [QJ-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/29-Reopening-a-replaced-workbook.md#1-which-number-did-the-address-contain) with [Checking a replaced workbook](../../../03-How/01-Stratbox/08-Recipient-verification/08-Checking-a-replaced-workbook.md) · [Correcting an issued statement for each affected reader](../../../03-How/01-Stratbox/06-Edition-and-delivery/09-Correcting-an-issued-statement.md).

#### ARC-SBX-A01-000220#P03

[Physical assignment ARC-SBX-A01-000220#M03](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m03)

**Reconcile an external effect.** Identify the authorized order, delivery unit, attempts, prior condition and all protected consequences. For a local file change require an effective conditional decision at the actual object. Account separately for destination placement, source removal and restoration. Query the actual decision point and recheck need and rights before a repeat. Missing evidence leaves the effect unresolved. A source interpreter can determine eligible material but cannot perform an implied removal.

Read [OF-01](../../../02-What/01-Stratbox/03-Operation-contracts/14-Writes-and-repeated-attempts.md#1-which-value-will-be-saved) with [Reconciling an uncertain write](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/14-Reconciling-an-uncertain-write.md).

## 3. Failure and recovery test

Take the three regional workbooks and one national workbook. Remove the same mandatory national amount from both appearances. A comparison of surviving cells passes while the roster fails. Restore an observed zero, then change the visible minus sign on another row by clipping. The last defect is in the delivered reading.

## 4. Permitted variation

**BOUNDED_OPEN.** A deployment may choose its database, file storage and renderer. Bind the actual supported role. Reject a publisher without conditional visibility or a display path that changes the reader's conclusion. A limited reader may still be eligible.
