# Returns on the same holding · Direct dependencies

The [consuming decision](131-LLD-SBX-A01-002450-Holding-return.md) owns these bindings in the proposed design. Applies to matched returns with a stated investment convention. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-002450

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-002450#I01](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450i01) | [ARC-SBX-A01-000140#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | requires paired returns on the declared investment basis | Comparison |
| [LLD-SBX-A01-002450#R01](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r01) | [LLD-SBX-A01-002440#R03](129-LLD-SBX-A01-002440-Paired-closes.md#lld-sbx-a01-002440r03) | requires the eligible interval and actual endpoints | Holding |
| [LLD-SBX-A01-002450#R01](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r01) | [LLD-SBX-A01-001910#R03](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r03) | requires the eligible exchange basis at each valuation | Cross-currency holding |
| [LLD-SBX-A01-002450#R01](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r01) | [ARC-SBX-A01-000040#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires actual availability of the adjustment evidence | Historical comparison |
| [LLD-SBX-A01-002450#R01](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires equivalent valuation and entitlement conventions | Two return series |
| [LLD-SBX-A01-002450#R02](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r02) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | requires the eligible simple change in the requested unit | Holding value |
| [LLD-SBX-A01-002450#R02](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r02) | [LLD-SBX-A01-001560#R03](07-LLD-SBX-A01-001560-Movement-and-growth.md#lld-sbx-a01-001560r03) | requires the strictly positive earlier amount and supported domain | Simple change |
| [LLD-SBX-A01-002450#R03](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r03) | [LLD-SBX-A01-001630#R02](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) | requires exact rational factors before display | Compounding |
| [LLD-SBX-A01-002450#R03](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r03) | [LLD-SBX-A01-001640#R03](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r03) | requires an adequate bound on every derived decision | Log enclosure |
| [LLD-SBX-A01-002450#R04](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450r04) | [ARC-SBX-A01-000140#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | requires actual qualified transformations and support lost to events | Pair admission |
| [LLD-SBX-A01-002450#V01](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450v01) | [ARC-SBX-A01-000110#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p01) | verifies constant holding and price-only results separately | Share split |
| [LLD-SBX-A01-002450#V02](131-LLD-SBX-A01-002450-Holding-return.md#lld-sbx-a01-002450v02) | [ARC-SBX-A01-000140#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/05-Statistical-estimation-and-assessment.md#arc-sbx-a01-000140p01) | verifies loss of log support at zero | Compounding |
