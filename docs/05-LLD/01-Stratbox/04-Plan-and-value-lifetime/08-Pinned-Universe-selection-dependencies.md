# Pinned selection across engines · Direct dependencies

The [consuming decision](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md) owns these bindings in the proposed design. Scope covers authorized reads of identified representations and comparisons to supplied material. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000170

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000170#I01](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170i01) | [ARC-SBX-A01-000190#P02](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires a logical selection independent of the evaluation engine | Every integrated read |
| [LLD-SBX-A01-000170#R01](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r01) | [ARC-SBX-A01-000190#P04](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p04) | requires a consistent pinned read under the actual representation | Adapter-backed query |
| [LLD-SBX-A01-000170#R01](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r01) | [LLD-SBX-A01-000160#R03](../06-Edition-commit-and-recovery/03-LLD-SBX-A01-000160-Universe-publication.md#lld-sbx-a01-000160r03) | requires the resolved decision, immutable edition and current read permission | Shared name resolved for the query |
| [LLD-SBX-A01-000170#R01](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r01) | [LLD-SBX-A01-000150#R04](../06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r04) | requires demonstrated coverage of the selected representation | Edition or projection |
| [LLD-SBX-A01-000170#R01](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r01) | [LLD-SBX-A01-000120#R03](01-LLD-SBX-A01-000120-Statistical-route-admission.md#lld-sbx-a01-000120r03) | requires evidence of actual readback | Reading a preserved original is mandated |
| [LLD-SBX-A01-000170#R02](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r02) | [LLD-SBX-A01-000040#R03](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r03) | requires source replacement scope before filtering | Competing publications |
| [LLD-SBX-A01-000170#R02](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r02) | [LLD-SBX-A01-000130#R02](03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02) | requires the selected temporal relation and information boundary | Dated operand matching |
| [LLD-SBX-A01-000170#R02](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r02) | [ARC-SBX-A01-000190#P02](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires exact selection and occurrence membership | Each comparison |
| [LLD-SBX-A01-000170#R03](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r03) | [ARC-SBX-A01-000190#P02](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires numerical agreement and control coverage | Calculated read or cross-reader comparison |
| [LLD-SBX-A01-000170#R04](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r04) | [ARC-SBX-A01-000190#P04](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p04) | requires version and continuity support through the last page | Paged adapter read |
| [LLD-SBX-A01-000170#R05](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170r05) | [ARC-SBX-A01-000190#P02](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | requires a qualified scope at exhaustion or interruption | Completing a traversal |
| [LLD-SBX-A01-000170#V02](07-LLD-SBX-A01-000170-Pinned-Universe-selection.md#lld-sbx-a01-000170v02) | [ARC-SBX-A01-000190#P04](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p04) | verifies that a new reader cannot reuse an unbound offset | Reader change at tied keys |
