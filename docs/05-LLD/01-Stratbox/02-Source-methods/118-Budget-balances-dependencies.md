# Reported budget balances and precision · Direct dependencies

The [consuming decision](117-LLD-SBX-A01-001300-Budget-balances.md) owns these bindings in the proposed design. Three reported figures on one interval. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001300

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001300#I01](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300i01) | [ARC-SBX-A01-000080#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | requires a separately qualified balance control | Budget reconciliation |
| [LLD-SBX-A01-001300#R01](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r01) | [LLD-SBX-A01-001270#R02](111-LLD-SBX-A01-001270-Budget-roles.md#lld-sbx-a01-001270r02) | requires the actual reported revenue, expenditure and balance roles | Triple |
| [LLD-SBX-A01-001300#R01](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r01) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires one qualified reading per line from the same statement | Native operands |
| [LLD-SBX-A01-001300#R01](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched unit, coverage, definition and representation | Each comparison |
| [LLD-SBX-A01-001300#R02](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r02) | [ARC-SBX-A01-000080#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | requires exact signed residual and qualified error allowance | Control |
| [LLD-SBX-A01-001300#R03](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r03) | [ARC-SBX-A01-000080#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | requires recomputation after individual half-even rounding | Preview |
| [LLD-SBX-A01-001300#R03](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r03) | [ARC-SBX-A01-000080#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | prohibits use of the alert threshold as evidence of reporting precision | Threshold |
| [LLD-SBX-A01-001300#R04](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r04) | [LLD-SBX-A01-000060#R02](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) | requires all affected controls and retained uses | Correction |
| [LLD-SBX-A01-001300#R04](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300r04) | [ARC-SBX-A01-000420#P02](../../../04-Architecture/03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires joint disclosure review of residual and terms | Application release |
| [LLD-SBX-A01-001300#V01](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300v01) | [ARC-SBX-A01-000080#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | verifies separate arithmetic and rounding judgments | Control discrepancy |
| [LLD-SBX-A01-001300#V02](117-LLD-SBX-A01-001300-Budget-balances.md#lld-sbx-a01-001300v02) | [ARC-SBX-A01-000080#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | verifies the alert on the exact representation | Preview |
