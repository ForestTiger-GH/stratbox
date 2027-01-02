# Index readings, rebasing and chaining · Direct dependencies

The [consuming decision](31-LLD-SBX-A01-001680-Index-reference.md) owns these bindings in the proposed design. Applies to original index readings and explicitly requested reconstructions. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001680

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001680#I01](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680i01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a declared native or reconstructed reference | Index use |
| [LLD-SBX-A01-001680#R01](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r01) | [LLD-SBX-A01-001410#R01](../02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r01) | requires actual economic and comparison intervals and published weights | Rosstat index |
| [LLD-SBX-A01-001680#R01](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r01) | [LLD-SBX-A01-001410#R02](../02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r02) | requires the supported native percent identity | Published economic growth |
| [LLD-SBX-A01-001680#R01](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r01) | [LLD-SBX-A01-001670#R01](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r01) | requires separate normalization of an actual interest rate | Ambiguous percent role |
| [LLD-SBX-A01-001680#R01](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r01) | [ARC-SBX-A01-000090#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p01) | requires the actual published level or index basis | Rosstat observations |
| [LLD-SBX-A01-001680#R02](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r02) | [LLD-SBX-A01-001560#R01](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r01) | requires matching the original economic quantities and valuation | Reconstruction |
| [LLD-SBX-A01-001680#R02](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires the missing comparator relationship before a new movement | Different prior periods |
| [LLD-SBX-A01-001680#R03](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r03) | [LLD-SBX-A01-001630#R02](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) | requires exact common-unit scaling and division | Base replacement |
| [LLD-SBX-A01-001680#R03](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r03) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a positive level base and the supported series scope | Rebase |
| [LLD-SBX-A01-001680#R04](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r04) | [LLD-SBX-A01-001410#R03](../02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r03) | requires compatible economic links with the specified source terms | Rosstat endpoint chain |
| [LLD-SBX-A01-001680#R04](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r04) | [LLD-SBX-A01-001410#R04](../02-Source-methods/139-LLD-SBX-A01-001410-Index-arithmetic.md#lld-sbx-a01-001410r04) | requires the actual limits on rounded factors | Rounded economic links |
| [LLD-SBX-A01-001680#R04](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r04) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires a supported decision across feasible shared quantities | Claim on measured factors |
| [LLD-SBX-A01-001680#R04](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680r04) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a complete ordered chain on a common level basis | Compound movement |
| [LLD-SBX-A01-001680#V01](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680v01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies opposite monthly paths at the same two annual comparisons | Missing base ratio |
| [LLD-SBX-A01-001680#V02](31-LLD-SBX-A01-001680-Index-reference.md#lld-sbx-a01-001680v02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies reference invariance and independent endpoint support | Rebase and chain |
