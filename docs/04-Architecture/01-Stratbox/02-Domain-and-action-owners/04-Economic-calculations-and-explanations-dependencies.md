# Economic calculations and explanations dependencies

Direct consumer records for [Which calculation owns the economic claim](03-Economic-calculations-and-explanations.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Methodology register.
2. Comparison evaluator.
3. Indicator and interpretation owner.

## ARC-SBX-A01-000100

The methodology register consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000100#P02](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p02) | [ARC-SBX-A01-000100#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p01) | requires the applicable accepted statement | shared methodology |
| [ARC-SBX-A01-000100#P03](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p03) | [ARC-SBX-A01-000220#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p02) | requires correction of the affected released note | previously issued explanation |

## ARC-SBX-A01-000110

The comparison evaluator consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000110#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched economic operands | statistical comparison |
| [ARC-SBX-A01-000110#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | [ARC-SBX-A01-000030#P01](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires the selected direct increment | QI-1 requested inside a comparison |
| [ARC-SBX-A01-000110#P02](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p02) | [ARC-SBX-A01-000110#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires eligible calculations on the fixed panel | comparison table |
| [ARC-SBX-A01-000110#P03](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | [ARC-SBX-A01-000020#P03](../01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires compatible weights, denominator and components | attribution |
| [ARC-SBX-A01-000110#P04](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p04) | [ARC-SBX-A01-000040#P02](01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires origins and historical support | vintage comparison |

## ARC-SBX-A01-000120

The indicator and interpretation owner consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000120#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p01) | [ARC-SBX-A01-000110#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the contracted calculation for each referenced operation | named comparison in expression |
| [ARC-SBX-A01-000120#P02](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p02) | [ARC-SBX-A01-000100#P02](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000100p02) | requires the applicable public definition | shared indicator |
| [ARC-SBX-A01-000120#P02](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p02) | [ARC-SBX-A01-000120#P01](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p01) | requires binding against the selected edition | reevaluation |
| [ARC-SBX-A01-000120#P03](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p03) | [ARC-SBX-A01-000110#P03](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires the actual contributing amounts | revised contribution explanation |
| [ARC-SBX-A01-000120#P03](03-Economic-calculations-and-explanations.md#arc-sbx-a01-000120p03) | [ARC-SBX-A01-000220#P02](../03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p02) | requires review of prior recipients | issued quotation |
