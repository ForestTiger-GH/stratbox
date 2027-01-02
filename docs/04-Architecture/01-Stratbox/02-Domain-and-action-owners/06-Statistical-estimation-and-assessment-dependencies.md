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
| [ARC-SBX-A01-000140#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the actual edition and availability cut | historical lead |
| [ARC-SBX-A01-000140#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | [ARC-SBX-A01-000110#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the selected comparison convention and valid bases | calculated returns or changes |
| [ARC-SBX-A01-000140#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | [ARC-SBX-A01-000150#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01) | requires the fitted input model and eligible estimation support | estimated input filter |
| [ARC-SBX-A01-000140#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p02) | [ARC-SBX-A01-000140#P05](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05) | requires the eligible alternatives and mechanical exclusions | discovery across distinct measures |
| [ARC-SBX-A01-000140#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p02) | [ARC-SBX-A01-000140#P04](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | requires the qualified statistic on each declared support | selection or confirmation by coefficient |
| [ARC-SBX-A01-000140#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | [ARC-SBX-A01-000140#P05](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05) | requires the authorized connection and its dates | structural explanation |
| [ARC-SBX-A01-000140#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | [ARC-SBX-A01-000140#P04](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | requires the actual estimate and sensitivity evidence | reported coefficient |
| [ARC-SBX-A01-000140#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | [ARC-SBX-A01-000140#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p02) | requires the search history and the surviving choice | selected association |
| [ARC-SBX-A01-000140#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | [ARC-SBX-A01-000140#P06](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p06) | requires the uncertainty assessment on the claim actually made | inferential statement |
| [ARC-SBX-A01-000140#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p03) | [ARC-SBX-A01-000040#P04](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p04) | requires the affected selections and limits of the known history | reopening after a source correction |
| [ARC-SBX-A01-000140#P04](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | [ARC-SBX-A01-000140#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | requires the paired support and exclusions | descriptive statistic |
| [ARC-SBX-A01-000140#P04](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | [ARC-SBX-A01-000150#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01) | requires separate fit and rank evidence on common rows | fitted controls |
| [ARC-SBX-A01-000140#P04](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | [ARC-SBX-A01-000130#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p02) | requires the qualified estimate and supporting treatment | adjusted comparison |
| [ARC-SBX-A01-000140#P04](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | [ARC-SBX-A01-000130#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000130p03) | requires the eligible historical treatment and refit basis | comparison of seasonal vintages |
| [ARC-SBX-A01-000140#P05](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires comparison of actual scope and meaning | equivalence or inclusion |
| [ARC-SBX-A01-000140#P05](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05) | [ARC-SBX-A01-000110#P03](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires eligible components and the unassigned portion | remainder from a declared account |
| [ARC-SBX-A01-000140#P05](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05) | [ARC-SBX-A01-000120#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p01) | requires actual operand roles under the permitted expression | personal measure |
| [ARC-SBX-A01-000140#P05](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p05) | [ARC-SBX-A01-000110#P04](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p04) | requires the explicit peer rule and eligible population | peer comparison |
| [ARC-SBX-A01-000140#P06](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p06) | [ARC-SBX-A01-000140#P04](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p04) | requires the observed statistic and support | coefficient uncertainty |
| [ARC-SBX-A01-000140#P06](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p06) | [ARC-SBX-A01-000140#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p02) | requires the actual selection and the procedure repeated for each reference case | assessment after selection |

## ARC-SBX-A01-000150

The regression and prediction consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000150#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires the actual paired fitting population | fitted model |
| [ARC-SBX-A01-000150#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p02) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires availability at the stated origin | historical assessment |
| [ARC-SBX-A01-000150#P02](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p02) | [ARC-SBX-A01-000150#P01](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p01) | requires the selected equation and identified fitting data | conditional forecast |
| [ARC-SBX-A01-000150#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p03) | [ARC-SBX-A01-000220#P01](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | requires issue authority for the selected statement | published fit |
| [ARC-SBX-A01-000150#P03](05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000150p03) | [ARC-SBX-A01-000330#P01](../../02-Forecast/03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | prohibits treating a fitted amount as an issued forecast | analytical output alone |
