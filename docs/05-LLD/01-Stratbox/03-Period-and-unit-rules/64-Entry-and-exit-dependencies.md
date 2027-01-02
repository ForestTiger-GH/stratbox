# Entry, exit and missing rates · Direct dependencies

The [consuming decision](63-LLD-SBX-A01-001840-Entry-and-exit.md) owns these bindings in the proposed design. Applies to a changed portfolio population and conditional comparisons. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001840

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001840#I01](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840i01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires an evidenced movement of exposure between two economic rosters | Changing portfolio |
| [LLD-SBX-A01-001840#R01](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r01) | [LLD-SBX-A01-001810#R02](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r02) | requires the dated distinction between zero, unknown and positive weight | Membership |
| [LLD-SBX-A01-001840#R01](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched disjoint economic groups at both dates | Entry and exit |
| [LLD-SBX-A01-001840#R02](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r02) | [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | requires separate positive denominators for both complete and continuing means | Bridge |
| [LLD-SBX-A01-001840#R02](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires qualification of the continuing population at both dates | Continuity |
| [LLD-SBX-A01-001840#R03](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r03) | [LLD-SBX-A01-001830#R03](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r03) | requires a reconciled ordering on normalized continuing weights | Further split |
| [LLD-SBX-A01-001840#R03](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r03) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires exit, continuing movement and entry exactly once | Changing support |
| [LLD-SBX-A01-001840#R04](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r04) | [LLD-SBX-A01-001830#R02](61-LLD-SBX-A01-001830-Rate-and-mix.md#lld-sbx-a01-001830r02) | requires identified cross-period rate roles | All-group comparison |
| [LLD-SBX-A01-001840#R04](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r04) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires paired support for every conditional result | Assumed rates |
| [LLD-SBX-A01-001840#R04](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840r04) | [ARC-SBX-A01-000420#P02](../../../04-Architecture/03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires review of the recoverable rate across disclosures | Application response |
| [LLD-SBX-A01-001840#V01](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840v01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies loss of an entry conclusion on uncertain earlier participation | Roster change |
| [LLD-SBX-A01-001840#V02](63-LLD-SBX-A01-001840-Entry-and-exit.md#lld-sbx-a01-001840v02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies the paired effects under alternative earlier rates | Hypothetical entrant |
