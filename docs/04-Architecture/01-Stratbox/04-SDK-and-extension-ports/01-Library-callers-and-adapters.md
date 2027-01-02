# How do callers reach the analytical owners?

**A library entry resolves a task and its environment. A service adapter supplies a bounded operation. Neither is entitled to silently exchange the selected statistical meaning or turn a query into publication.**

Proposed architecture for Stratbox. Use the [profile and dependency rules](../../README.md) for this edition. The linked procedures define the user outcomes.

## Contents

1. Allocation and operating boundary.
2. Elements and interfaces.
3. Failure and recovery test.
4. Permitted variation.

## 1. Allocation and operating boundary

A notebook can invoke the same statistical operation as a named SDK task. A separate application submission has an additional authority and recovery record. Only the selected route may claim that persistence. Making every notebook a hosted client would break the supplied-value route.

**FIXED.** [Analytical catalogue and search](#arc-sbx-a01-000230) · [SDK and notebook session](#arc-sbx-a01-000240) · [File and service adapters](#arc-sbx-a01-000250). The [direct bindings](02-Library-callers-and-adapters-dependencies.md) identify the applicable responsibilities for each interaction.

## 2. Elements and interfaces

### ARC-SBX-A01-000230

**Analytical catalogue and search.** The catalogue owns names, discoverability, public action descriptions and ranking evidence. It does not own execution permission. Eligibility, completeness and ranking are different results. A returned top choice cannot settle a materially ambiguous question.

[Direct dependencies of analytical catalogue and search](02-Library-callers-and-adapters-dependencies.md#arc-sbx-a01-000230)

#### ARC-SBX-A01-000230#P01

[Physical assignment ARC-SBX-A01-000230#M01](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m01)

**Find an eligible action.** Take the reader's terms, scope, definitions, requested period and visible catalogue. Resolve the measure, source and supported action. Preserve ambiguity and explain which distinction the user must supply.

Read [FS-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/05-Finding-and-fixing-a-series.md#1-what-a-search-returns) with [Finding an economic measure](../../../03-How/01-Stratbox/01-Discovery-and-preparation/11-Finding-an-economic-measure.md) · [Resolving an analytical question](../../../03-How/01-Stratbox/01-Discovery-and-preparation/12-Resolving-an-analytical-question.md).

#### ARC-SBX-A01-000230#P02

[Physical assignment ARC-SBX-A01-000230#M02](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000230m02)

**Bound and assess.** Report limitations of source coverage, shared methods and search quality against the full eligible question set. Distinguish an empty result from an incomplete search within the permitted disclosure.

Read [UG-01](../../../02-What/01-Stratbox/03-Operation-contracts/33-Availability-for-the-requested-positions.md#1-what-is-due) with [Checking coverage and common methods](../../../03-How/01-Stratbox/01-Discovery-and-preparation/13-Checking-coverage-and-common-methods.md) · [Assessing claims about search quality](../../../03-How/01-Stratbox/08-Recipient-verification/23-Assessing-claims-about-search-quality.md).

### ARC-SBX-A01-000240

**SDK and notebook session.** The SDK adapts a named task to a library request. A notebook kernel is one caller. Keep the identity of the actual loaded package and environment with the result, independently of any text still displayed after the kernel stops.

[Direct dependencies of sdk and notebook session](02-Library-callers-and-adapters-dependencies.md#arc-sbx-a01-000240)

#### ARC-SBX-A01-000240#P01

[Physical assignment ARC-SBX-A01-000240#M01](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000240m01)

**Call or inspect.** Resolve the active library, catalogue, input space, session and effective operation. Distinguish a calculation, retrieval, host submission and repeatable inspection before a cell runs. Return the selected result and the limits of retention.

Read [HO-01](../../../02-What/01-Stratbox/03-Operation-contracts/15-Notebook-work-and-handover.md#1-what-is-active-now) with [Working in and handing over a notebook](../../../03-How/01-Stratbox/05-Execution-and-evidence/12-Working-in-and-handing-over-a-notebook.md).

#### ARC-SBX-A01-000240#P02

[Physical assignment ARC-SBX-A01-000240#M02](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000240m02)

**Hand over.** Describe the retained selection, calculation, remaining rights of use, unresolved effects and evidence another authorized analyst can recover. Revalidate under the receiving context. Export of a table cannot transfer a publication grant.

Read [RE-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/14-Sharing-and-reusing-analytical-work.md#1-what-is-being-reused) with [Reusing and sharing analytical work](../../../03-How/01-Stratbox/05-Execution-and-evidence/13-Reusing-and-sharing-analytical-work.md).

### ARC-SBX-A01-000250

**File and service adapters.** These are required boundaries owned by the library. A built-in implementation or a qualified optional adapter may satisfy them. No concrete extension is imported by the statistical value contract. The caller retains responsibility for validating the returned material against the request.

[Direct dependencies of file and service adapters](02-Library-callers-and-adapters-dependencies.md#arc-sbx-a01-000250)

#### ARC-SBX-A01-000250#P01

[Physical assignment ARC-SBX-A01-000250#M01](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m01)

**Select a file use.** Bind format, intended use, allowed extent, input and output version, resource limits and acceptable losses. A rendering capability cannot qualify a round trip through an editable workbook.

Read [AA-01](../../../02-What/01-Stratbox/03-Operation-contracts/37-Which-file-operation-is-supported.md#1-what-is-the-requested-action) with [Choosing a file operation](../../../03-How/01-Stratbox/01-Discovery-and-preparation/21-Choosing-a-file-operation.md).

#### ARC-SBX-A01-000250#P02

[Physical assignment ARC-SBX-A01-000250#M02](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02)

**Read members.** Resolve the actual edition, requested members, companions and bounded stream. Return the material and limitations or stop at the missing member. Preserve the ownership and lifetime of every borrowed resource.

Read [AE-01](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/33-Members-and-companion-files.md#1-what-travels-together) with [Resolving members and reading companions](../../../03-How/01-Stratbox/02-Collection-and-decoding/05-Resolving-members-and-reading-companions.md).

#### ARC-SBX-A01-000250#P03

[Physical assignment ARC-SBX-A01-000250#M03](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03)

**Check a returned file.** Compare the recipient's material and required independent positions with the expected reading. Preserve unsupported formulas, formats or links as limits. A matching reader and writer can share an error.

Read [AL-01](../../../02-What/01-Stratbox/05-Product-and-release-obligations/33-Returning-an-edited-file.md#1-what-may-change) with [Testing a returned workbook](../../../03-How/01-Stratbox/08-Recipient-verification/10-Testing-a-returned-workbook.md).

#### ARC-SBX-A01-000250#P04

[Physical assignment ARC-SBX-A01-000250#M04](../05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m04)

**Request a service.** Pass only the selected operation, permitted values, time, resource terms and required evidence to a compatible service. Return the attributed outcome. A report, numerical estimate or byte transfer still requires its domain check.

## 3. Failure and recovery test

After a restart present the same notebook title, another library copy and a newer data edition. Invalidate the affected prepared choices. Inspect the old attempt before repeating a transfer. For file exchange reverse two territory columns in both reader and writer. An independent check at the recipient must catch the shared error.

## 4. Permitted variation

**BOUNDED_OPEN.** Callers may choose direct values, a named action or an authorized application. An adapter may vary format support and buffering within declared size, evidence and preservation bounds. Test the actual operation with the proposed inputs.
