# Calendar neighbours and elapsed intervals · Direct dependencies

The [consuming decision](03-LLD-SBX-A01-001540-Comparison-bounds.md) owns these bindings in the proposed design. Applies to calendar and elapsed bounds including fiscal and leap exceptions. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001540

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001540#I01](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540i01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a predeclared comparison relation and calendar | Any period pair |
| [LLD-SBX-A01-001540#R01](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r01) | [LLD-SBX-A01-000130#R01](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) | requires independently identified target and operand roles | Comparison roster |
| [LLD-SBX-A01-001540#R01](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires the time basis, role and membership of both sides | Date matching |
| [LLD-SBX-A01-001540#R02](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the requested frequency and exact lag before inspecting values | Calendar comparison |
| [LLD-SBX-A01-001540#R03](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r03) | [LLD-SBX-A01-001330#R01](../02-Source-methods/123-LLD-SBX-A01-001330-Fiscal-ratios.md#lld-sbx-a01-001330r01) | requires original start and last included day on both sides | Fiscal like-window change |
| [LLD-SBX-A01-001540#R03](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r03) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires explicit support for differing exposures and reset roles | Elapsed comparison |
| [LLD-SBX-A01-001540#R04](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r04) | [LLD-SBX-A01-000060#R02](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) | requires the affected use history for replaced calendars | Calendar change |
| [LLD-SBX-A01-001540#R04](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r04) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires explicit unresolved bounds on a stopped construction | Limited work |
| [LLD-SBX-A01-001540#V01](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540v01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies two lags across the same leap day | Year offset |
| [LLD-SBX-A01-001540#V02](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540v02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies actual inclusion despite similar successor boundaries | Fiscal comparison |
