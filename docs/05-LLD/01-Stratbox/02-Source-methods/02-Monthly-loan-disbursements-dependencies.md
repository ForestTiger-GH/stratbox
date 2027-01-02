# Loan disbursements from qualified months · Direct dependencies

The [consuming decision](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md) owns these bindings in the proposed design. Scope is LD-1 for direct and hosted use. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000020

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000020#I01](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020i01) | [ARC-SBX-A01-000060](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060) | requires the banking interpreter to own gross flow qualification | Every LD-1 request |
| [LLD-SBX-A01-000020#I01](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020i01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires one qualified amount per calendar month | Quarterly or annual sum |
| [LLD-SBX-A01-000020#I01](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020i01) | [LLD-SBX-A01-000010#R01](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) | prohibits substitution of a closed quarterly selection for the month roster | Only the outer quarter closes are supplied |
| [LLD-SBX-A01-000020#R01](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r01) | [ARC-SBX-A01-000040#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires dated release eligibility for each selected occurrence | Banking publication |
| [LLD-SBX-A01-000020#R01](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched population and time basis | Combining months |
| [LLD-SBX-A01-000020#R01](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires separate identification of flows and stocks | Dated lending issues |
| [LLD-SBX-A01-000020#R02](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires monthly choice and support for each derivation | All monthly routes |
| [LLD-SBX-A01-000020#R03](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires suppression of unsupported sums | Incomplete or contradictory roster |
| [LLD-SBX-A01-000020#R04](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r04) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires exact unit and precision correspondence | Converting source operands |
| [LLD-SBX-A01-000020#R05](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r05) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires a bound after signed observation reuse | Complete selection |
| [LLD-SBX-A01-000020#R06](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r06) | [ARC-SBX-A01-000170#P01](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | requires the responsible execution to retain request scope and resources | Supervised execution |
| [LLD-SBX-A01-000020#V02](01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020v02) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | verifies that equal values alone cannot cancel uncertainty | Alternative occurrence at an interior boundary |
