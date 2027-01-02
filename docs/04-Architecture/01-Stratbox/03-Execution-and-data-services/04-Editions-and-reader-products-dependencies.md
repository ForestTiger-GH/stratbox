# Editions and reader products dependencies

Direct consumer records for [Who makes an edition available](03-Editions-and-reader-products.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Universe edition owner.
2. Economic book assembly.
3. Report presentation.
4. Issue and correction authority.

## ARC-SBX-A01-000190

The universe edition owner consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000190#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000190p01) | [ARC-SBX-A01-000020#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires harmonised membership at the declared grain | admission |
| [ARC-SBX-A01-000190#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000190p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires all selected definitions and compatible bases | combined contributions |
| [ARC-SBX-A01-000190#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | [ARC-SBX-A01-000190#P04](03-Editions-and-reader-products.md#arc-sbx-a01-000190p04) | requires a consistent pinned read | adapter-backed query |
| [ARC-SBX-A01-000190#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000190p03) | [ARC-SBX-A01-000190#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000190p01) | requires the previously qualified membership | integrated issue |
| [ARC-SBX-A01-000190#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000190p03) | [ARC-SBX-A01-000190#P04](03-Editions-and-reader-products.md#arc-sbx-a01-000190p04) | requires atomic designation and durable inquiry | integrated publication |
| [ARC-SBX-A01-000190#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000190p03) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires the current publisher right | application-mediated designation |
| [ARC-SBX-A01-000190#P04](03-Editions-and-reader-products.md#arc-sbx-a01-000190p04) | [ARC-SBX-A01-000530#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires the corresponding storage guarantees | provider-supplied persistence |

## ARC-SBX-A01-000200

The economic book assembly consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000200#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000200p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires the declared period and scope bridge | align a row |
| [ARC-SBX-A01-000200#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000200p01) | [ARC-SBX-A01-000040#P02](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires historical eligibility for the requested period | publisher contribution |
| [ARC-SBX-A01-000200#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000200p02) | [ARC-SBX-A01-000020#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires qualified statistical records | direct records to report |
| [ARC-SBX-A01-000200#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000200p02) | [ARC-SBX-A01-000080#P03](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p03) | requires the fiscal basis and caption | fiscal row |
| [ARC-SBX-A01-000200#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000200p02) | [ARC-SBX-A01-000100#P02](../02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p02) | requires dated explanation scope | attached methodology |
| [ARC-SBX-A01-000200#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000200p02) | [ARC-SBX-A01-000190#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires one identified integrated edition | integrated report |
| [ARC-SBX-A01-000200#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000200p02) | [ARC-SBX-A01-000200#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000200p01) | requires a fixed independent roster | assembling books |
| [ARC-SBX-A01-000200#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000200p03) | [ARC-SBX-A01-000210#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000210p03) | verifies actual page and cell treatment | formatted reader copies |

## ARC-SBX-A01-000210

The report presentation consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000210#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000210p01) | [ARC-SBX-A01-000250#P04](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p04) | permits a replaceable drawing service | an external renderer is selected |
| [ARC-SBX-A01-000210#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000210p02) | [ARC-SBX-A01-000210#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000210p01) | requires the identified analytical reading | detaching a figure |
| [ARC-SBX-A01-000210#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000210p03) | [ARC-SBX-A01-000530#P03](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p03) | verifies the reader's actual representation | optional presentation provider |

## ARC-SBX-A01-000220

The issue and correction authority consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000220#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | [ARC-SBX-A01-000200#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000200p03) | requires the candidate set and coverage decision | economic books |
| [ARC-SBX-A01-000220#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | [ARC-SBX-A01-000210#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000210p03) | requires the qualified final representation | output with a treatment contract |
| [ARC-SBX-A01-000220#P01](03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires the current right to issue the set | application-mediated publication |
| [ARC-SBX-A01-000220#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000220p02) | [ARC-SBX-A01-000040#P04](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p04) | requires the affected selections | source correction |
| [ARC-SBX-A01-000220#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000220p02) | [ARC-SBX-A01-000220#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | requires the original disposition | assessing recipient exposure |
| [ARC-SBX-A01-000220#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000220p02) | [ARC-SBX-A01-000250#P03](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p03) | requires independent readback | returned workbook |
| [ARC-SBX-A01-000220#P02](03-Editions-and-reader-products.md#arc-sbx-a01-000220p02) | [ARC-SBX-A01-000420#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires clearance of correction evidence for its audience | application-mediated correction |
| [ARC-SBX-A01-000220#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | [ARC-SBX-A01-000550#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | requires explicit placement terms | provider executes a submission |
| [ARC-SBX-A01-000220#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | [ARC-SBX-A01-000550#P02](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires a bounded inquiry | unresolved provider placement |
| [ARC-SBX-A01-000220#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires the current effective application grant | application-mediated file change |
| [ARC-SBX-A01-000220#P03](03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | [ARC-SBX-A01-000540#P02](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p02) | requires evidence of separate destination and source actions | optional material movement service |
