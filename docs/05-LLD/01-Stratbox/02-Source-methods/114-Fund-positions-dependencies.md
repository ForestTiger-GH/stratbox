# Fund movement positions and boundary checks · Direct dependencies

The [consuming decision](113-LLD-SBX-A01-001280-Fund-positions.md) owns these bindings in the proposed design. Twenty movement roles, stock eligibility and continuity. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001280

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001280#I01](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280i01) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires a movement-specific measurement and coverage decision | Fund matrix |
| [LLD-SBX-A01-001280#R01](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r01) | [LLD-SBX-A01-001260#R02](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r02) | requires the actual eligible fund attachment | Movement |
| [LLD-SBX-A01-001280#R01](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r01) | [ARC-SBX-A01-000040#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the relevant fiscal publication | Statement intake |
| [LLD-SBX-A01-001280#R01](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r01) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires exact fund roles and included quantities | Role binding |
| [LLD-SBX-A01-001280#R02](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r02) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires the actual note, representation and unit | Normalization |
| [LLD-SBX-A01-001280#R02](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires an established scale and currency before conversion | Denomination |
| [LLD-SBX-A01-001280#R03](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r03) | [LLD-SBX-A01-000130#R02](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02) | requires actual dates and qualified coverage | Boundary |
| [LLD-SBX-A01-001280#R03](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r03) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires aligned boundary, valuation and revision | Opening comparison |
| [LLD-SBX-A01-001280#R03](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r03) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires separate position and movement dates | Dating a column |
| [LLD-SBX-A01-001280#R04](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r04) | [LLD-SBX-A01-000070#R03](../01-Issue-and-revision-selection/03-LLD-SBX-A01-000070-Publisher-and-table-scope.md#lld-sbx-a01-000070r03) | requires actual measured positions and identified gaps | Roster comparison |
| [LLD-SBX-A01-001280#R04](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r04) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires two supported nonnegative ruble stocks in order | Residual eligibility |
| [LLD-SBX-A01-001280#V01](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280v01) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | verifies month, explicit day, inclusion and precision | Leap February |
| [LLD-SBX-A01-001280#V02](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280v02) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | verifies the separate boundary population | Missing close |
