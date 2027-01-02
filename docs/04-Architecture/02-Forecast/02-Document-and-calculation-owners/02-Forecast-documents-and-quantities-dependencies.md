# Forecast documents and quantities dependencies

Direct consumer records for [Who decides what a forecast figure means](01-Forecast-documents-and-quantities.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Document and position register.
2. Projection calculator.
3. Forecast assessment.
4. Contributor combination.

## ARC-SBX-A01-000280

The document and position register consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000280#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p02) | [ARC-SBX-A01-000280#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p01) | requires evidence for each match | changing a table |
| [ARC-SBX-A01-000280#P03](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p03) | [ARC-SBX-A01-000280#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p02) | requires an identified predecessor and proposal | revising positions |
| [ARC-SBX-A01-000280#P03](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p03) | [ARC-SBX-A01-000290#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p01) | requires attributed calculated values and limits | applying a computed adjustment |
| [ARC-SBX-A01-000280#P03](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p03) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires a current editing mandate | application-mediated document edit |
| [ARC-SBX-A01-000280#P04](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p04) | [ARC-SBX-A01-000280#P03](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p03) | requires the exact committed edition | reading an accepted change |

## ARC-SBX-A01-000290

The projection calculator consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000290#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p01) | [ARC-SBX-A01-000280#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p01) | requires typed positions and the entered basis | working with an imported forecast |
| [ARC-SBX-A01-000290#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p01) | [ARC-SBX-A01-000290#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p02) | requires compatible aggregation | combined forecast calculation |
| [ARC-SBX-A01-000290#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p01) | [ARC-SBX-A01-000300#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p01) | requires an eligible input at the origin | an actual is an operand |

## ARC-SBX-A01-000300

The forecast assessment consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000300#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p01) | [ARC-SBX-A01-000030#P01](../../01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires the qualified increment | selected external QI-1 calculation |
| [ARC-SBX-A01-000300#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p01) | [ARC-SBX-A01-000190#P02](../../01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires the exact pinned factual selection | using an integrated observation |
| [ARC-SBX-A01-000300#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p02) | [ARC-SBX-A01-000300#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p01) | requires the evaluation basis and outcome vintage | assessment |
| [ARC-SBX-A01-000300#P03](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p03) | [ARC-SBX-A01-000300#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000300p02) | requires earlier scores and availability | selection using past errors |

## ARC-SBX-A01-000310

The contributor combination consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000310#P01](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000310p01) | [ARC-SBX-A01-000280#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p02) | requires common or explicitly reconciled positions | combining contributions |
| [ARC-SBX-A01-000310#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000310p02) | [ARC-SBX-A01-000290#P02](01-Forecast-documents-and-quantities.md#arc-sbx-a01-000290p02) | requires explicit weights, units and coverage | component means |
