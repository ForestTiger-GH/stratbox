# Exposure weights and a combined rate · Direct dependencies

The [consuming decision](57-LLD-SBX-A01-001810-Exposure-means.md) owns these bindings in the proposed design. Applies to contemporaneous weighted means with nonnegative exposures. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001810

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001810#I01](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810i01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires an identified economic weight and rate convention | Weighted mean |
| [LLD-SBX-A01-001810#R01](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r01) | [LLD-SBX-A01-001670#R01](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r01) | requires a common rate interpretation and actual dates | Rate groups |
| [LLD-SBX-A01-001810#R01](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r01) | [LLD-SBX-A01-000130#R01](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) | requires an independent expected population and terms | Exposure roster |
| [LLD-SBX-A01-001810#R01](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched rate, weight, member and effective period | Pairing |
| [LLD-SBX-A01-001810#R02](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires explicit treatment of absent, zero and positive exposures | Weight eligibility |
| [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | [LLD-SBX-A01-001630#R02](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) | requires exact rational products and positive total exposure | Mean arithmetic |
| [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | [LLD-SBX-A01-001850#R02](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r02) | requires an actual independent control result where commissioned | Exposure total |
| [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires the complete positive-weight support and range test | Calculation |
| [LLD-SBX-A01-001810#R04](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r04) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires sufficient joint precision for the stated decision | Rounded group evidence |
| [LLD-SBX-A01-001810#R04](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r04) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires total weights and sufficient numerator evidence or a demonstrated invariant | Second aggregation |
| [LLD-SBX-A01-001810#V01](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810v01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies different assignment within an unchanged supported range | Swapped weights |
| [LLD-SBX-A01-001810#V02](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810v02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies the separate effect of a missing rate at zero and positive weight | Reweighting |
