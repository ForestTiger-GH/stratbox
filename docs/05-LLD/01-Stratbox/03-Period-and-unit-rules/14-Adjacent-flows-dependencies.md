# Two monthly flows and their shared boundary · Direct dependencies

The [consuming decision](13-LLD-SBX-A01-001590-Adjacent-flows.md) owns these bindings in the proposed design. Applies to two consecutive periods recovered from cumulative flows. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001590

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001590#I01](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590i01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires two decisions on the requested adjacent months | Monthly comparison |
| [LLD-SBX-A01-001590#R01](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r01) | [LLD-SBX-A01-001540#R02](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02) | requires the immediate preceding calendar month | Month selection |
| [LLD-SBX-A01-001590#R01](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r01) | [LLD-SBX-A01-001580#R01](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r01) | requires the correct interval, method and governing cycle for each extraction | Cumulative inputs |
| [LLD-SBX-A01-001590#R02](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r02) | [LLD-SBX-A01-001580#R02](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r02) | requires agreement of each embedded prefix and the applicable reset | Each selected pair |
| [LLD-SBX-A01-001590#R02](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires the actual common observation or separately evidenced opening | Cumulative boundaries |
| [LLD-SBX-A01-001590#R02](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a separate opening on crossing into a new cycle | Adjacent months |
| [LLD-SBX-A01-001590#R03](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r03) | [LLD-SBX-A01-001580#R03](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r03) | requires the sign and precision decision on each general flow | Extracted amounts |
| [LLD-SBX-A01-001590#R03](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r03) | [LLD-SBX-A01-001320#R03](../02-Source-methods/121-LLD-SBX-A01-001320-Fiscal-increments.md#lld-sbx-a01-001320r03) | requires all original breakdown conditions | Fiscal order |
| [LLD-SBX-A01-001590#R03](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r03) | [LLD-SBX-A01-000020#R03](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) | requires individually supported months and the gross flow domain | Lending order |
| [LLD-SBX-A01-001590#R03](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r03) | [LLD-SBX-A01-001560#R03](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) | requires eligible relative interpretation and the first monthly flow as base | Growth |
| [LLD-SBX-A01-001590#R03](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r03) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires ordered monthly amounts before their difference is expanded | Change |
| [LLD-SBX-A01-001590#R04](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r04) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the surviving extent of both amounts and comparison | Result |
| [LLD-SBX-A01-001590#V01](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590v01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies separation of monthly and cumulative growth | Shared October |
| [LLD-SBX-A01-001590#V02](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590v02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies distinct obligations on either side of reset | December and January |
