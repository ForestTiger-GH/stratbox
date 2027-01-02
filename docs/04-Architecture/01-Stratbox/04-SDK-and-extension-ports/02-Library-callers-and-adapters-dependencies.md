# Library callers and adapters dependencies

Direct consumer records for [How do callers reach the analytical owners](01-Library-callers-and-adapters.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Analytical catalogue and search.
2. SDK and notebook session.
3. File and service adapters.

## ARC-SBX-A01-000230

The analytical catalogue and search consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000230#P01](01-Library-callers-and-adapters.md#arc-sbx-a01-000230p01) | [ARC-SBX-A01-000040#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p01) | requires the actual scope of the source | publisher-backed result |
| [ARC-SBX-A01-000230#P02](01-Library-callers-and-adapters.md#arc-sbx-a01-000230p02) | [ARC-SBX-A01-000530#P04](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p04) | verifies evaluated suggestions on the declared question set | assisted ranking |

## ARC-SBX-A01-000240

The sdk and notebook session consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000240#P01](01-Library-callers-and-adapters.md#arc-sbx-a01-000240p01) | [ARC-SBX-A01-000010#P02](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p02) | requires the effective reviewed request | SDK action |
| [ARC-SBX-A01-000240#P01](01-Library-callers-and-adapters.md#arc-sbx-a01-000240p01) | [ARC-SBX-A01-000010#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | requires the named analytical result | library invocation |
| [ARC-SBX-A01-000240#P01](01-Library-callers-and-adapters.md#arc-sbx-a01-000240p01) | [ARC-SBX-A01-000360#P01](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | requires explicit host admission | notebook user chose the application route |
| [ARC-SBX-A01-000240#P02](01-Library-callers-and-adapters.md#arc-sbx-a01-000240p02) | [ARC-SBX-A01-000190#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires retained selection and availability terms | sharing a snapshot reference |
| [ARC-SBX-A01-000240#P02](01-Library-callers-and-adapters.md#arc-sbx-a01-000240p02) | [ARC-SBX-A01-000360#P02](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02) | requires the original intention | uncertain host submission |

## ARC-SBX-A01-000250

The file and service adapters consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000250#P01](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p01) | [ARC-SBX-A01-000530#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires the actual file capability | service-backed file use |
| [ARC-SBX-A01-000250#P02](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | [ARC-SBX-A01-000250#P01](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p01) | requires the chosen operation and extent | file selection |
| [ARC-SBX-A01-000250#P02](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | [ARC-SBX-A01-000540#P03](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p03) | requires return conditions on the actual resource | borrowed reader |
| [ARC-SBX-A01-000250#P03](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p03) | [ARC-SBX-A01-000530#P03](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p03) | verifies the concrete service output | provider file round trip |
| [ARC-SBX-A01-000250#P04](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p04) | [ARC-SBX-A01-000530#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires qualification at actual invocation | optional service |
| [ARC-SBX-A01-000250#P04](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p04) | [ARC-SBX-A01-000530#P03](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p03) | requires the identified representation | rendering, printing or file exchange |
| [ARC-SBX-A01-000250#P04](01-Library-callers-and-adapters.md#arc-sbx-a01-000250p04) | [ARC-SBX-A01-000560#P03](../../06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p03) | requires an effective binding | optional service |
