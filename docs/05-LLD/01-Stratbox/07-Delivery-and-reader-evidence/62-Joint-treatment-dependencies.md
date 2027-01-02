# One treatment across several outputs · Direct dependencies

The [consuming decision](61-LLD-SBX-A01-000720-Joint-treatment.md) owns these bindings in the proposed design. Bind all affected members, uses, witnesses and exceptions together. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000720

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000720#I01](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720i01) | [ARC-SBX-A01-000210#P03](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p03) | requires a whole-result treatment decision | Multiple outputs or conditions |
| [LLD-SBX-A01-000720#R01](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r01) | [LLD-SBX-A01-000710#R03](59-LLD-SBX-A01-000710-Treatment-precedence.md#lld-sbx-a01-000710r03) | requires complete eligible tuples before joint choice | Ordered set |
| [LLD-SBX-A01-000720#R02](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r02) | [ARC-SBX-A01-000210#P03](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p03) | requires one assignment under overlapping conditions | Common treatment |
| [LLD-SBX-A01-000720#R02](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r02) | [LLD-SBX-A01-000250#R02](../04-Plan-and-value-lifetime/19-LLD-SBX-A01-000250-Feasible-plan-selection.md#lld-sbx-a01-000250r02) | requires a jointly feasible order with actual capacities | Scheduled assignment |
| [LLD-SBX-A01-000720#R02](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r02) | [LLD-SBX-A01-000250#R03](../04-Plan-and-value-lifetime/19-LLD-SBX-A01-000250-Feasible-plan-selection.md#lld-sbx-a01-000250r03) | requires precedence and supported choice among witnesses | Several alternatives |
| [LLD-SBX-A01-000720#R03](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r03) | [LLD-SBX-A01-000260#R01](../04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r01) | requires limits at the actual charging scope | Resource-dependent choice |
| [LLD-SBX-A01-000720#R03](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r03) | [LLD-SBX-A01-000260#R02](../04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r02) | requires checked occupancy and charging | Resource admission |
| [LLD-SBX-A01-000720#R03](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r03) | [ARC-SBX-A01-000170#P01](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | requires the effective resource terms at execution | Generation |
| [LLD-SBX-A01-000720#R03](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r03) | [ARC-SBX-A01-000570#P02](../../../04-Architecture/06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires the actual reservation and account | Provider-bounded generation |
| [LLD-SBX-A01-000720#R04](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r04) | [ARC-SBX-A01-000220#P01](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000220p01) | requires an issue decision for the actual composition | Release claim |
| [LLD-SBX-A01-000720#R04](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r04) | [LLD-SBX-A01-000460#R02](../06-Edition-commit-and-recovery/13-LLD-SBX-A01-000460-Release-receipts.md#lld-sbx-a01-000460r02) | requires the supported effect for each delivered occurrence | Partial issue |
| [LLD-SBX-A01-000720#R04](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720r04) | [LLD-SBX-A01-000290#R03](../06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r03) | requires outcome inquiry before another attempt | Uncertain delivery |
| [LLD-SBX-A01-000720#V01](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720v01) | [ARC-SBX-A01-000210#P03](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p03) | verifies whole-set feasibility on equal revisions | Pairwise agreement |
| [LLD-SBX-A01-000720#V02](61-LLD-SBX-A01-000720-Joint-treatment.md#lld-sbx-a01-000720v02) | [ARC-SBX-A01-000170#P01](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p01) | verifies total and concurrent restrictions separately | Shared resource |
