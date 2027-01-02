# What balance changes say about gross flows · Direct dependencies

The [consuming decision](81-LLD-SBX-A01-001930-Stock-flow-evidence.md) owns these bindings in the proposed design. Applies to changes in portfolio balances, including lending. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001930

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001930#I01](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930i01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires an identified balance identity and the actual remaining roles | Stock reconciliation |
| [LLD-SBX-A01-001930#R01](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r01) | [LLD-SBX-A01-000870#R01](../02-Source-methods/31-LLD-SBX-A01-000870-Loan-units.md#lld-sbx-a01-000870r01) | requires a qualified gross lending field or complete transaction roster | Actual issuance |
| [LLD-SBX-A01-001930#R01](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r01) | [LLD-SBX-A01-000020#R03](../02-Source-methods/01-LLD-SBX-A01-000020-Monthly-loan-disbursements.md#lld-sbx-a01-000020r03) | requires the complete disbursement periods | Monthly construction of a longer flow |
| [LLD-SBX-A01-001930#R01](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | requires a distinct native stock and loan movement | Banking amounts |
| [LLD-SBX-A01-001930#R01](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires comparable stock boundaries, units, scope and event interval | Bridge |
| [LLD-SBX-A01-001930#R02](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r02) | [LLD-SBX-A01-001850#R03](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r03) | requires the signed discrepancy under the actual roster | Full reconciliation |
| [LLD-SBX-A01-001930#R02](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r02) | [LLD-SBX-A01-001920#R03](79-LLD-SBX-A01-001920-Exchange-allocation.md#lld-sbx-a01-001920r03) | requires an evidenced currency allocation before testing its accounting meaning | Proposed exchange adjustment |
| [LLD-SBX-A01-001930#R02](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires each valuation and volume effect once | Signed movement |
| [LLD-SBX-A01-001930#R03](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r03) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires the supported joint constraints on remaining amounts | Identification |
| [LLD-SBX-A01-001930#R03](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r03) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires bounds valid for all feasible gross flows | Residual |
| [LLD-SBX-A01-001930#R04](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r04) | [LLD-SBX-A01-000060#R02](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) | requires review of affected assertions on changed evidence | Attribution renewal |
| [LLD-SBX-A01-001930#R04](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r04) | [ARC-SBX-A01-000040#P04](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p04) | requires the reached explanations under the original evidence boundary | Correction |
| [LLD-SBX-A01-001930#V01](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930v01) | [ARC-SBX-A01-000060#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p01) | verifies different actual advances at equal closing balances | Offsetting transactions |
| [LLD-SBX-A01-001930#V02](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930v02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies a newly identified amount and loss of its grounds | Repayment evidence |
