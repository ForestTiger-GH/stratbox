# Currency quotations and valuation time · Direct dependencies

The [consuming decision](77-LLD-SBX-A01-001910-Currency-quotation.md) owns these bindings in the proposed design. Applies to a closing stock, a transaction or an explicitly specified average. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001910

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001910#I01](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910i01) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires an identified conversion direction, quoted amount and valuation event | Translation |
| [LLD-SBX-A01-001910#R01](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r01) | [LLD-SBX-A01-000880#R04](../02-Source-methods/33-LLD-SBX-A01-000880-Monetary-observations.md#lld-sbx-a01-000880r04) | requires the supported quote, multiplier and effective period | Native monetary series |
| [LLD-SBX-A01-001910#R01](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r01) | [ARC-SBX-A01-000060#P05](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000060p05) | requires the actual published market reading in its native hierarchy | Monetary quote |
| [LLD-SBX-A01-001910#R01](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires correspondence of currency roles, amount units and valuation basis | Conversion inputs |
| [LLD-SBX-A01-001910#R02](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r02) | [LLD-SBX-A01-001630#R02](21-LLD-SBX-A01-001630-Exact-comparison.md#lld-sbx-a01-001630r02) | requires exact oriented scale conversion | Currency arithmetic |
| [LLD-SBX-A01-001910#R02](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires positive quote terms and one conversion | Translation |
| [LLD-SBX-A01-001910#R03](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r03) | [LLD-SBX-A01-001550#R01](05-LLD-SBX-A01-001550-Close-evidence.md#lld-sbx-a01-001550r01) | requires an established time basis and close | Effective valuation |
| [LLD-SBX-A01-001910#R03](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r03) | [LLD-SBX-A01-001810#R03](57-LLD-SBX-A01-001810-Exposure-means.md#lld-sbx-a01-001810r03) | requires a qualified weight population and denominator | Authorized average quote |
| [LLD-SBX-A01-001910#R03](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r03) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | requires the actual events or the declared averaging convention | Time basis |
| [LLD-SBX-A01-001910#R04](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910r04) | [LLD-SBX-A01-001640#R02](23-LLD-SBX-A01-001640-Numerical-evidence.md#lld-sbx-a01-001640r02) | requires support for the joint rate and exposure assignments | Uncertain valuation |
| [LLD-SBX-A01-001910#V01](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910v01) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | verifies direct and inverse units at the same quote | Currency direction |
| [LLD-SBX-A01-001910#V02](77-LLD-SBX-A01-001910-Currency-quotation.md#lld-sbx-a01-001910v02) | [ARC-SBX-A01-000110#P03](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/03-Economic-calculations-and-explanations.md#arc-sbx-a01-000110p03) | verifies nonzero translated movement at zero net native flow | Transaction timing |
