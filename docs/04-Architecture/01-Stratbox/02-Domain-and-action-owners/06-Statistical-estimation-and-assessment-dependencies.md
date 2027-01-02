# Statistical estimation and assessment dependencies

Direct consumer records for [Where do model selection and assessment separate](05-Statistical-estimation-and-assessment.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Seasonal analysis.
2. Association search.
3. Regression and prediction.

## ARC-SBX-A01-000130

The seasonal analysis consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000130#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matching calendar and source coverage | estimation series |
| [ARC-SBX-A01-000130#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p02) | [ARC-SBX-A01-000130#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p01) | requires the actual estimation contract | adjustment |
| [ARC-SBX-A01-000130#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p02) | [ARC-SBX-A01-000250#P04](../04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p04) | requires a bounded provider result | externally evaluated adjustment |
| [ARC-SBX-A01-000130#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p03) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires evidence available at each origin | seasonal revision |
| [ARC-SBX-A01-000130#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p03) | [ARC-SBX-A01-000220#P01](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | requires independent issue qualification | publishing an adjusted series |

## ARC-SBX-A01-000140

The association search consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000140#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires common positions and release availability | analytical pairs |
| [ARC-SBX-A01-000140#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p02) | [ARC-SBX-A01-000140#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | requires the retained pairing and source exclusions | association search |
| [ARC-SBX-A01-000140#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | [ARC-SBX-A01-000150#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p02) | requires separately reserved outcomes | comparing a fitted prediction |
| [ARC-SBX-A01-000140#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | [ARC-SBX-A01-000210#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p02) | requires the quotation context | detached reading |

## ARC-SBX-A01-000150

The regression and prediction consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000150#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires the actual paired fitting population | fitted model |
| [ARC-SBX-A01-000150#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p02) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires availability at the stated origin | historical assessment |
| [ARC-SBX-A01-000150#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p02) | [ARC-SBX-A01-000150#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01) | requires the selected equation and identified fitting data | conditional forecast |
| [ARC-SBX-A01-000150#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p03) | [ARC-SBX-A01-000220#P01](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | requires issue authority for the selected statement | published fit |
| [ARC-SBX-A01-000150#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p03) | [ARC-SBX-A01-000330#P01](../../02-Forecast/03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | prohibits treating a fitted amount as an issued forecast | analytical output alone |
