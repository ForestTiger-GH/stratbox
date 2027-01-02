# Annual totals, pace and compound growth · Direct dependencies

The [consuming decision](25-LLD-SBX-A01-001650-Annual-basis.md) owns these bindings in the proposed design. Covers annual, regular-period and compound comparisons on supported economic bases. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001650

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001650#I01](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650i01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a specific observed, scaled or equivalent annual question | Annual reading |
| [LLD-SBX-A01-001650#R01](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r01) | [LLD-SBX-A01-001560#R01](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r01) | requires the actual economic basis and scaling history | Input pair |
| [LLD-SBX-A01-001650#R01](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r01) | [LLD-SBX-A01-001570#R04](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r04) | requires the eligible complete cycle and any comparable earlier span | Annual flow |
| [LLD-SBX-A01-001650#R01](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r01) | [LLD-SBX-A01-001610#R02](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r02) | requires full support of the requested rolling amount | Trailing year |
| [LLD-SBX-A01-001650#R01](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched valuation, exposure and calendar | Annual amounts |
| [LLD-SBX-A01-001650#R02](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the explicit uniform repetition convention and an unscaled regular flow | Annual pace |
| [LLD-SBX-A01-001650#R03](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r03) | [LLD-SBX-A01-001540#R03](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r03) | requires comparable elapsed periods and authorized calendar exceptions | Horizon |
| [LLD-SBX-A01-001650#R03](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r03) | [LLD-SBX-A01-001620#R01](19-LLD-SBX-A01-001620-Window-differences.md#lld-sbx-a01-001620r01) | requires actual flow windows and their end spacing | Flow momentum |
| [LLD-SBX-A01-001650#R03](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r03) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires explicit support for repetition of an overlapping comparison | Annualised flow change |
| [LLD-SBX-A01-001650#R04](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r04) | [LLD-SBX-A01-001660#R03](27-LLD-SBX-A01-001660-Compound-precision.md#lld-sbx-a01-001660r03) | requires a justified decision on the original compound expression | Rational-power preview |
| [LLD-SBX-A01-001650#R04](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r04) | [LLD-SBX-A01-001560#R03](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) | requires the separate ordinary domain before reporting a complete loss | Zero endpoint |
| [LLD-SBX-A01-001650#R04](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650r04) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires positive endpoints and the actual annual exponent | Compound result |
| [LLD-SBX-A01-001650#V01](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650v01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies different treatments of a regular flow and a quarterly level ratio | Annual pace |
| [LLD-SBX-A01-001650#V02](25-LLD-SBX-A01-001650-Annual-basis.md#lld-sbx-a01-001650v02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies interval count and independence of an intervening level | Endpoint rate |
