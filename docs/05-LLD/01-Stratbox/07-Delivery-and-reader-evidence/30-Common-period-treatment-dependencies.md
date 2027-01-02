# Assigning a value to a reporting close · Direct dependencies

The [consuming decision](29-LLD-SBX-A01-000560-Common-period-treatment.md) owns these bindings in the proposed design. Distinguish closing levels, reported periods, monthly flows and comparisons. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000560

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000560#I01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560i01) | [ARC-SBX-A01-000200#P01](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000200p01) | requires one accountable placement rule | Book coordinate |
| [LLD-SBX-A01-000560#R01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) | [LLD-SBX-A01-000550#R02](27-LLD-SBX-A01-000550-Economic-order.md#lld-sbx-a01-000550r02) | requires a completed frequency end | Reference product |
| [LLD-SBX-A01-000560#R01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) | [LLD-SBX-A01-000130#R02](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02) | requires admissible actual time and scope | Cross-date placement |
| [LLD-SBX-A01-000560#R01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) | [ARC-SBX-A01-000070#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000070p02) | requires the effective register correspondence | Regular register observations |
| [LLD-SBX-A01-000560#R01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) | [ARC-SBX-A01-000090#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000090p02) | requires a qualified dated denominator | Population stock |
| [LLD-SBX-A01-000560#R01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) | [LLD-SBX-A01-001170#R01](../02-Source-methods/91-LLD-SBX-A01-001170-Register-issues.md#lld-sbx-a01-001170r01) | requires a supported native day and inverse closing correspondence | Regular register dates |
| [LLD-SBX-A01-000560#R01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r01) | [LLD-SBX-A01-001250#R01](../02-Source-methods/107-LLD-SBX-A01-001250-Register-comparison.md#lld-sbx-a01-001250r01) | requires distinct sources at the common boundary | Paired register close |
| [LLD-SBX-A01-000560#R02](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the operation appropriate to the time support | Period arithmetic |
| [LLD-SBX-A01-000560#R02](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r02) | [LLD-SBX-A01-000020#R02](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r02) | requires one supported contribution per month | Lending flow |
| [LLD-SBX-A01-000560#R02](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r02) | [ARC-SBX-A01-000060#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p03) | requires the actual release definition for each field | Project survey |
| [LLD-SBX-A01-000560#R03](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r03) | [LLD-SBX-A01-000010#R02](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) | requires the complete closed-selection disposition | Cumulative quarter in the direct profile |
| [LLD-SBX-A01-000560#R03](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r03) | [ARC-SBX-A01-000080#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p02) | requires fiscal signs and reset evidence | Budget comparison |
| [LLD-SBX-A01-000560#R04](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r04) | [LLD-SBX-A01-000060#R02](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) | requires reach over actual uses | Revision |
| [LLD-SBX-A01-000560#R04](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560r04) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires precision and scale compatibility | Combining values |
| [LLD-SBX-A01-000560#V01](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560v01) | [ARC-SBX-A01-000200#P01](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000200p01) | verifies hidden support independently of visible columns | Opening and missing months |
| [LLD-SBX-A01-000560#V02](29-LLD-SBX-A01-000560-Common-period-treatment.md#lld-sbx-a01-000560v02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies different requirements for endpoints and components | Internal gap |
