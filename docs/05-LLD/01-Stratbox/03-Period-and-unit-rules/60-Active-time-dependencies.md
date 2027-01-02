# Effective time and activity per day · Direct dependencies

The [consuming decision](59-LLD-SBX-A01-001820-Active-time.md) owns these bindings in the proposed design. Applies to time-weighted quotations and flows per active unit. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001820

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001820#I01](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820i01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires an effective time exposure and the corresponding quantity | Active time |
| [LLD-SBX-A01-001820#R01](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r01) | [LLD-SBX-A01-001540#R01](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r01) | requires a declared time scale, interval and schedule | Calendar |
| [LLD-SBX-A01-001820#R01](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r01) | [LLD-SBX-A01-001550#R01](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01) | requires actual closure evidence distinct from a missing quotation | Session |
| [LLD-SBX-A01-001820#R01](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires consistent clocks and matched economic time roles | Time exposure |
| [LLD-SBX-A01-001820#R02](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires each applicable active span once per intended denominator | Time accounting |
| [LLD-SBX-A01-001820#R03](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r03) | [LLD-SBX-A01-001810#R02](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r02) | requires a supported rate on every positive duration | Time-weighted mean |
| [LLD-SBX-A01-001820#R03](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r03) | [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | requires the complete weighted total on positive exposure | Rate result |
| [LLD-SBX-A01-001820#R04](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r04) | [LLD-SBX-A01-001570#R03](09-LLD-SBX-A01-001570-Cycle-coverage.md#lld-sbx-a01-001570r03) | requires complete nonoverlapping coverage of the intended flow | Active-unit amount |
| [LLD-SBX-A01-001820#R04](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r04) | [LLD-SBX-A01-001630#R02](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) | requires exact units and division on qualified amounts | Intensity |
| [LLD-SBX-A01-001820#R04](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820r04) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires a complete flow over the actual active exposure | Per-day result |
| [LLD-SBX-A01-001820#V01](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820v01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies different roles for a calendar union and separate contract lives | Overlapping spans |
| [LLD-SBX-A01-001820#V02](59-LLD-SBX-A01-001820-Active-time.md#lld-sbx-a01-001820v02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies closure, an unreported open day and a verified zero | Activity |
