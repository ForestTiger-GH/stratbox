# Loan units and rate exposures · Direct dependencies

The [consuming decision](31-LLD-SBX-A01-000870-Loan-units.md) owns these bindings in the proposed design. Separate events, borrowers, currencies, contractual terms and rate bases. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000870

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000870#I01](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870i01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires a lending quantity with an explicit population and measure | Credit question |
| [LLD-SBX-A01-000870#I01](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870i01) | [LLD-SBX-A01-000330#R03](../01-Issue-and-revision-selection/11-LLD-SBX-A01-000330-Question-resolution.md#lld-sbx-a01-000330r03) | requires the unresolved qualifier to survive the choice | Unspecified rate basis |
| [LLD-SBX-A01-000870#R01](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r01) | [LLD-SBX-A01-000850#R02](27-LLD-SBX-A01-000850-Credit-roles.md#lld-sbx-a01-000850r02) | requires the actual table role, event and time support | Source reading |
| [LLD-SBX-A01-000870#R01](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires the counted unit and its distinctness rule | Amount, count or flow |
| [LLD-SBX-A01-000870#R01](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r01) | [LLD-SBX-A01-000020#R02](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02) | permits the requested derivation only on qualified monthly evidence | Monthly disbursement construction |
| [LLD-SBX-A01-000870#R02](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires evidence of inclusion and compatible valuation | Subset subtraction |
| [LLD-SBX-A01-000870#R03](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r03) | [LLD-SBX-A01-000100#R02](03-LLD-SBX-A01-000100-Territory-and-perimeter.md#lld-sbx-a01-000100r02) | requires the assignment for each subject | Borrower or branch geography |
| [LLD-SBX-A01-000870#R03](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r03) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires explicit denomination and exchange terms | Converting amounts |
| [LLD-SBX-A01-000870#R04](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r04) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires the actual exposure convention and applicable weights | Weighted credit measure |
| [LLD-SBX-A01-000870#R04](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r04) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires comparable rates, time terms and populations | Combined rate or term |
| [LLD-SBX-A01-000870#V01](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870v01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | verifies event distinctness under another draw | Contract reused |
| [LLD-SBX-A01-000870#V02](31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870v02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies the population and weighting distinction | Competing rates |
