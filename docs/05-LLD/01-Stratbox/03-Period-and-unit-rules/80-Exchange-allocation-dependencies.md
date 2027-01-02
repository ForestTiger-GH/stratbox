# Constant exchange rates and revaluation · Direct dependencies

The [consuming decision](79-LLD-SBX-A01-001920-Exchange-allocation.md) owns these bindings in the proposed design. Covers matched amounts at two dates and a named common valuation. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001920

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001920#I01](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920i01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires an identified reference valuation and underlying currencies | Constant-rate comparison |
| [LLD-SBX-A01-001920#R01](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r01) | [LLD-SBX-A01-001910#R01](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r01) | requires source amounts separate from translated carrying values | Currency inventory |
| [LLD-SBX-A01-001920#R01](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r01) | [LLD-SBX-A01-000910#R01](../02-Source-methods/39-LLD-SBX-A01-000910-Currency-components.md#lld-sbx-a01-000910r01) | requires the actual scope of the published denomination group | Banking decomposition |
| [LLD-SBX-A01-001920#R01](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires the applicable class of bank exposures and denomination | Lending stock |
| [LLD-SBX-A01-001920#R01](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires comparable matched exposures and explicit units | Currency pairs |
| [LLD-SBX-A01-001920#R02](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r02) | [LLD-SBX-A01-001910#R02](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r02) | requires positive normalized rates and correct scale | Common valuation |
| [LLD-SBX-A01-001920#R02](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r02) | [LLD-SBX-A01-001910#R03](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r03) | requires the actual effective quote at each relevant close | Current valuation |
| [LLD-SBX-A01-001920#R02](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires a common vector across both actual inventories | Fixed rates |
| [LLD-SBX-A01-001920#R03](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r03) | [LLD-SBX-A01-001850#R03](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r03) | requires the actual reported discrepancy on each side | Publication controls |
| [LLD-SBX-A01-001920#R03](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r03) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires complete allocation of the rate and amount interaction | Revaluation |
| [LLD-SBX-A01-001920#R04](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r04) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires joint treatment of possible exposure and quotation pairs | Unknown composition |
| [LLD-SBX-A01-001920#V01](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920v01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies different attributions at unchanged reported movement | Ordered effects |
| [LLD-SBX-A01-001920#V02](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920v02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies ambiguity under missing currency detail | Combined totals |
