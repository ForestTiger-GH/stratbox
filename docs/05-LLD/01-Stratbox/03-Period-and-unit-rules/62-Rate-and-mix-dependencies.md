# Rate and weight substitutions · Direct dependencies

The [consuming decision](61-LLD-SBX-A01-001830-Rate-and-mix.md) owns these bindings in the proposed design. Covers the change of a weighted rate across comparable groups. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001830

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001830#I01](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830i01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires reconciliation of effects to the same portfolio movement | Rate attribution |
| [LLD-SBX-A01-001830#R01](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r01) | [LLD-SBX-A01-001840#R01](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r01) | requires a comparable group relation and entry or exit status | Changed scope |
| [LLD-SBX-A01-001830#R01](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r01) | [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | requires qualified original means and exposure fractions | Both endpoints |
| [LLD-SBX-A01-001830#R01](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires a common economic meaning across the dated operands | Pair of portfolios |
| [LLD-SBX-A01-001830#R02](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r02) | [LLD-SBX-A01-001810#R02](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r02) | requires a rate at every newly positive exposure | Substitution |
| [LLD-SBX-A01-001830#R02](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires independent eligibility of each crossed mean | Alternative weights |
| [LLD-SBX-A01-001830#R03](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r03) | [LLD-SBX-A01-001630#R02](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) | requires exact rational effects before rounding | Allocation |
| [LLD-SBX-A01-001830#R03](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r03) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires the selected order and exactly one interaction allocation | Effects |
| [LLD-SBX-A01-001830#R04](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r04) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires support across admissible joint rates and weights | Underlying claim |
| [LLD-SBX-A01-001830#R04](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r04) | [ARC-SBX-A01-000420#P02](../../../04-Architecture/03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires combined disclosure assessment of the explanation | Application response |
| [LLD-SBX-A01-001830#V01](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830v01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies opposite signs at fixed endpoint means | Non-identification |
| [LLD-SBX-A01-001830#V02](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830v02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies reconciliation after sharing a nonzero interaction | Equal orders |
