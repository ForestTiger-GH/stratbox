# Analytical requests and values dependencies

Direct consumer records for [What can a library caller ask for](01-Analytical-requests-and-values.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Analytical request boundary.
2. Statistical position contract.
3. Quarter evaluator.

## ARC-SBX-A01-000010

The analytical request boundary consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000010#P01](01-Analytical-requests-and-values.md#arc-sbx-a01-000010p01) | [ARC-SBX-A01-000230#P01](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000230p01) | requires the eligible operation and its version | catalogue discovery |
| [ARC-SBX-A01-000010#P02](01-Analytical-requests-and-values.md#arc-sbx-a01-000010p02) | [ARC-SBX-A01-000020#P01](01-Analytical-requests-and-values.md#arc-sbx-a01-000020p01) | requires the permitted input and result positions | statistical transformations |
| [ARC-SBX-A01-000010#P02](01-Analytical-requests-and-values.md#arc-sbx-a01-000010p02) | [ARC-SBX-A01-000160#P01](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p01) | requires the actual logical duties behind the preview | composed work |
| [ARC-SBX-A01-000010#P03](01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | [ARC-SBX-A01-000030#P01](01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires a direct calculation on the closed selection | supplied QI-1 |
| [ARC-SBX-A01-000010#P03](01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | [ARC-SBX-A01-000160#P02](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000160p02) | requires an eligible physical plan | planned execution |
| [ARC-SBX-A01-000010#P03](01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | [ARC-SBX-A01-000170#P01](../03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | requires execution within the accepted limits | planned execution |
| [ARC-SBX-A01-000010#P03](01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | [ARC-SBX-A01-000360#P01](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | prohibits implicit application submission | direct library invocation |

## ARC-SBX-A01-000020

The statistical position contract consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000020#P02](01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | [ARC-SBX-A01-000040#P01](../02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p01) | requires identified source meaning | publisher observations |
| [ARC-SBX-A01-000020#P03](01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | [ARC-SBX-A01-000020#P02](01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires qualified positions and dated mappings | comparing statistical records |

## ARC-SBX-A01-000030

The quarter evaluator consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000030#P01](01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | [ARC-SBX-A01-000190#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | prohibits resolving a live edition during arithmetic | all direct calculations |
| [ARC-SBX-A01-000030#P01](01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | [ARC-SBX-A01-000240#P01](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000240p01) | prohibits a dependency on an initialized SDK | all direct calculations |
| [ARC-SBX-A01-000030#P01](01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | [ARC-SBX-A01-000530#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | prohibits provider acquisition | all direct calculations |
| [ARC-SBX-A01-000030#P02](01-Analytical-requests-and-values.md#arc-sbx-a01-000030p02) | [ARC-SBX-A01-000020#P03](01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires common scope or an explicit bridge | cross-edition attribution |
| [ARC-SBX-A01-000030#P02](01-Analytical-requests-and-values.md#arc-sbx-a01-000030p02) | [ARC-SBX-A01-000030#P01](01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires both supported computations | attribution to changed closes |
