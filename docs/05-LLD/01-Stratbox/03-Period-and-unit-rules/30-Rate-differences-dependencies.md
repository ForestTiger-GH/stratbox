# Rate movements and ordered spreads · Direct dependencies

The [consuming decision](29-LLD-SBX-A01-001670-Rate-differences.md) owns these bindings in the proposed design. Covers percentage points, basis points, relative change and named spreads. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001670

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001670#I01](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670i01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a named output and ordered rate roles | Rate comparison |
| [LLD-SBX-A01-001670#R01](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r01) | [LLD-SBX-A01-000130#R01](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r01) | requires actual conventions, reference period and denominators | Each leg |
| [LLD-SBX-A01-001670#R01](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched terms and explicit intentional differences | Comparable rates |
| [LLD-SBX-A01-001670#R02](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r02) | [LLD-SBX-A01-001560#R03](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) | requires a separate eligible ratio interpretation | Relative growth |
| [LLD-SBX-A01-001670#R02](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires exact point movement before conversion to basis points | Rate movement |
| [LLD-SBX-A01-001670#R03](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r03) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the selected instrument order on the matched basis | Spread |
| [LLD-SBX-A01-001670#R03](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r03) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires both admitted rate observations at the common boundary | Two legs |
| [LLD-SBX-A01-001670#R04](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r04) | [LLD-SBX-A01-001550#R03](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r03) | requires the same start and end correspondence for both roles | Spread movement |
| [LLD-SBX-A01-001670#R04](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r04) | [LLD-SBX-A01-001630#R04](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r04) | requires the final chosen unit and one display rounding | Preview |
| [LLD-SBX-A01-001670#R04](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r04) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires a justified decision on the joint source evidence | Underlying direction |
| [LLD-SBX-A01-001670#R04](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670r04) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires all four inputs with unchanged role order | Spread change |
| [LLD-SBX-A01-001670#V01](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670v01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies consistent treatment of fractional, negative and zero rates | Point change |
| [LLD-SBX-A01-001670#V02](29-LLD-SBX-A01-001670-Rate-differences.md#lld-sbx-a01-001670v02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies the ordered pair at each date even under consistent arithmetic | Orientation |
