# Complete windows and moving averages · Direct dependencies

The [consuming decision](17-LLD-SBX-A01-001610-Window-membership.md) owns these bindings in the proposed design. Applies to complete totals, arithmetic and weighted means and named smoothers. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001610

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001610#I01](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610i01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a declared window and operation before observation filtering | All windows |
| [LLD-SBX-A01-001610#R01](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r01) | [LLD-SBX-A01-001540#R02](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02) | requires the ordered calendar and actual frequency | Expected member |
| [LLD-SBX-A01-001610#R01](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r01) | [LLD-SBX-A01-001550#R01](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01) | requires the period or close on its actual schedule and cutoff | Selected member |
| [LLD-SBX-A01-001610#R01](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r01) | [LLD-SBX-A01-000130#R03](../04-Plan-and-value-lifetime/03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r03) | requires one qualified occurrence per expected role | Complete coverage |
| [LLD-SBX-A01-001610#R01](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matched population, adjustment, amount and period roles | Window |
| [LLD-SBX-A01-001610#R02](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r02) | [LLD-SBX-A01-001570#R03](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r03) | requires exact complete coverage starting at the requested window boundary | Time total |
| [LLD-SBX-A01-001610#R02](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r02) | [LLD-SBX-A01-001580#R02](11-LLD-SBX-A01-001580-Cumulative-reduction.md#lld-sbx-a01-001580r02) | requires supported prefix identity for each interval taken by reduction | Cumulative inputs |
| [LLD-SBX-A01-001610#R02](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r02) | [LLD-SBX-A01-000020#R03](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) | requires all required individual terms despite an equivalent reported total | Lending history |
| [LLD-SBX-A01-001610#R02](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires an additive quantity and disjoint time coverage | Total |
| [LLD-SBX-A01-001610#R03](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r03) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires a positive actual denominator and identified samples | Mean |
| [LLD-SBX-A01-001610#R03](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r03) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires matching the exposure and time role to each individual value | Weighted mean |
| [LLD-SBX-A01-001610#R03](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r03) | [LLD-SBX-A01-001810#R02](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r02) | requires separate assessment of each rate and its time-specific weight | Weighted window of rates |
| [LLD-SBX-A01-001610#R03](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r03) | [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | requires the normalized rate on the eligible positive total | Weighted rate result |
| [LLD-SBX-A01-001610#R04](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r04) | [LLD-SBX-A01-000040#R02](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02) | requires actual availability of every future input at the claimed information boundary | Centred window |
| [LLD-SBX-A01-001610#R04](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610r04) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the declared threshold and actual retained support | Minimum coverage |
| [LLD-SBX-A01-001610#V01](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610v01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies that one missing month cannot move the opening | Trailing total |
| [LLD-SBX-A01-001610#V02](17-LLD-SBX-A01-001610-Window-membership.md#lld-sbx-a01-001610v02) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies the order of assigned exposures and the labelled date | Window mean |
