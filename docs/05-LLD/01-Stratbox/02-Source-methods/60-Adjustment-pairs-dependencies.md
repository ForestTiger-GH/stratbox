# Signed field adjustments · Direct dependencies

The [consuming decision](59-LLD-SBX-A01-001010-Adjustment-pairs.md) owns these bindings in the proposed design. Bind the sign convention and exact domain even when the second value is zero. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001010

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001010#I01](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010i01) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires a limited adjustment with explicit sign evidence | Reported form pair |
| [LLD-SBX-A01-001010#R01](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r01) | [LLD-SBX-A01-000950#R02](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r02) | requires one bank on the selected reporting day | Form 134 |
| [LLD-SBX-A01-001010#R01](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r01) | [LLD-SBX-A01-000950#R03](47-LLD-SBX-A01-000950-Reporting-subjects.md#lld-sbx-a01-000950r03) | requires the effective C1 and C3 mapping | Stock pair |
| [LLD-SBX-A01-001010#R01](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r01) | [ARC-SBX-A01-000020#P02](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires the full root and field identity | Sibling selection |
| [LLD-SBX-A01-001010#R02](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r02) | [LLD-SBX-A01-000940#R03](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r03) | requires the actual ordered interval before the reporting day | Form 803 |
| [LLD-SBX-A01-001010#R02](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r02) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires the exact section and row code | Interval pair |
| [LLD-SBX-A01-001010#R03](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r03) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires compatible scope, period, integer unit and scale | Pair admission |
| [LLD-SBX-A01-001010#R03](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r03) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | requires a witnessed convention before subtraction | Signed result |
| [LLD-SBX-A01-001010#R04](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r04) | [LLD-SBX-A01-000060#R02](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) | requires review of each changed selection and use | Reassessment |
| [LLD-SBX-A01-001010#R04](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010r04) | [ARC-SBX-A01-000420#P02](../../../04-Architecture/03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires review of operand recovery from combined answers | Application release |
| [LLD-SBX-A01-001010#V01](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010v01) | [ARC-SBX-A01-000060#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p02) | verifies magnitude and signed readings independently of the final result | Same adjustment |
| [LLD-SBX-A01-001010#V02](59-LLD-SBX-A01-001010-Adjustment-pairs.md#lld-sbx-a01-001010v02) | [ARC-SBX-A01-000020#P02](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | verifies leading zeros, interval match and upper domain boundary | Matched field limits |
