# Source interpretation and coverage dependencies

Direct consumer records for [Who qualifies a publisher's observations](01-Source-interpretation-and-coverage.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Publisher and issue catalogue.
2. Supplied report reader.
3. Banking statistics interpreter.
4. Enterprise register interpreter.
5. Fiscal statement interpreter.
6. Economic and population interpreter.

## ARC-SBX-A01-000040

The publisher and issue catalogue consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | [ARC-SBX-A01-000040#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p01) | requires the issued identity and applicable dates | every historical selection |
| [ARC-SBX-A01-000040#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p03) | [ARC-SBX-A01-000540#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p01) | requires actual observation terms and coverage | optional observation service |
| [ARC-SBX-A01-000040#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p03) | [ARC-SBX-A01-000550#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | requires a separate attributed notice order | service notification authorized |
| [ARC-SBX-A01-000040#P04](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p04) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the originally selected occurrences | revision analysis |

## ARC-SBX-A01-000050

The supplied report reader consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000050#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p01) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires a dated issue choice | competing releases |
| [ARC-SBX-A01-000050#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p01) | [ARC-SBX-A01-000250#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires supplied members and scope | archive input |
| [ARC-SBX-A01-000050#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p01) | [ARC-SBX-A01-000250#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires the exact readable occurrence and limits | supplied workbook outside an archive |
| [ARC-SBX-A01-000050#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p02) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires both operands for each population | retail comparison |
| [ARC-SBX-A01-000050#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p02) | [ARC-SBX-A01-000050#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p01) | requires the interpretation and exact issue evidence | comparison on a supplied report |
| [ARC-SBX-A01-000050#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p02) | [ARC-SBX-A01-000110#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a calculation on the qualified interval and units | retail difference or period calculation requested |
| [ARC-SBX-A01-000050#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p02) | [ARC-SBX-A01-000110#P03](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires a supported total and denominator | retail share or contribution requested |
| [ARC-SBX-A01-000050#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p03) | [ARC-SBX-A01-000220#P03](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | requires the disposition of the original transfer | outgoing supplied archive |
| [ARC-SBX-A01-000050#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p03) | [ARC-SBX-A01-000050#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p01) | requires attributable supply and the requested election | selected originals or changes to supplied material |
| [ARC-SBX-A01-000050#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p03) | [ARC-SBX-A01-000250#P03](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p03) | requires independent correspondence with the exact originals | archive verification or recovery check |
| [ARC-SBX-A01-000050#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000050p03) | [ARC-SBX-A01-000220#P03](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p03) | requires separate dispositions for the approved action set | local change or restoration of supplied originals |

## ARC-SBX-A01-000060

The banking statistics interpreter consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000060#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires common population and dated closing rules | combined measures |
| [ARC-SBX-A01-000060#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires publication and release eligibility | bank and territorial series |
| [ARC-SBX-A01-000060#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | [ARC-SBX-A01-000090#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p02) | requires qualified denominator and date | bank offices per resident |
| [ARC-SBX-A01-000060#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | [ARC-SBX-A01-000020#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires explicit group and reporting populations | derived banking position |
| [ARC-SBX-A01-000060#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | [ARC-SBX-A01-000250#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires the actual file members and encoding | DBF and companion tables |
| [ARC-SBX-A01-000060#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p03) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires compatible escrow and survey populations | project comparisons |
| [ARC-SBX-A01-000060#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p03) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the survey version and availability | survey history |
| [ARC-SBX-A01-000060#P04](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p04) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires the applicable industry correspondence | credit allocation |
| [ARC-SBX-A01-000060#P04](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p04) | [ARC-SBX-A01-000170#P03](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p03) | requires the bounded investigation record | competing regional estimates |
| [ARC-SBX-A01-000060#P05](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the eligible edition and evidence cutoff | rolling statistical series |
| [ARC-SBX-A01-000060#P05](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05) | [ARC-SBX-A01-000020#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires the actual published hierarchy and period | native position |
| [ARC-SBX-A01-000060#P05](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires comparable quantities and time bases | two readings compared |
| [ARC-SBX-A01-000060#P05](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05) | [ARC-SBX-A01-000250#P02](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires actual members and the inspected extent | workbook reading |
| [ARC-SBX-A01-000060#P05](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05) | [ARC-SBX-A01-000180#P02](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000180p02) | requires the independent scope and untested dependencies | claim of independent comparison |

## ARC-SBX-A01-000070

The enterprise register interpreter consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000070#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p01) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires eligible dated register material | every register intake |
| [ARC-SBX-A01-000070#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p02) | [ARC-SBX-A01-000020#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires the reference and reporting-date association | register output |
| [ARC-SBX-A01-000070#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p02) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires compatible subject and status populations | change in register count |

## ARC-SBX-A01-000080

The fiscal statement interpreter consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000080#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the relevant fiscal publication | statement intake |
| [ARC-SBX-A01-000080#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched balances, flows and currency basis | reconciliation |
| [ARC-SBX-A01-000080#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | [ARC-SBX-A01-000030#P01](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires the selected quarter contract | QI-1 fiscal increment |
| [ARC-SBX-A01-000080#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p03) | [ARC-SBX-A01-000020#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires qualified evidence for each line | fiscal records |

## ARC-SBX-A01-000090

The economic and population interpreter consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000090#P01](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p01) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the actual release and comparison period | economic indicator |
| [ARC-SBX-A01-000090#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p02) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires a dated territorial and time bridge | per-resident reading |
| [ARC-SBX-A01-000090#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p02) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the permitted population vintage | dated population |
| [ARC-SBX-A01-000090#P03](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p03) | [ARC-SBX-A01-000040#P04](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p04) | requires the list of prior dependent uses | changed population |
