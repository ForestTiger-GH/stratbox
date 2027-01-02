# Quarterly increment on a closed selection · Direct dependencies

The [consuming decision](01-LLD-SBX-A01-000010-Quarterly-increment.md) owns these bindings in the proposed design. Scope covers every supplied QI-1 calculation, including a qualified call from a larger analysis. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000010

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000010#I01](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010i01) | [ARC-SBX-A01-000030](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030) | requires one call-local owner of the analytical result | Every QI-1 calculation |
| [LLD-SBX-A01-000010#R01](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) | [ARC-SBX-A01-000010#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | requires the prepared selection and effective invocation authority | Every QI-1 invocation |
| [LLD-SBX-A01-000010#R01](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) | [ARC-SBX-A01-000030#P01](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires a selection closed before evaluation | Every QI-1 invocation |
| [LLD-SBX-A01-000010#R01](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) | [ARC-SBX-A01-000190#P02](../../../04-Architecture/01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000190p02) | prohibits resolving a live edition during arithmetic | Every QI-1 calculation |
| [LLD-SBX-A01-000010#R01](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) | [ARC-SBX-A01-000240#P01](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000240p01) | prohibits requiring an initialized SDK | Every QI-1 calculation |
| [LLD-SBX-A01-000010#R01](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01) | [ARC-SBX-A01-000530#P01](../../../04-Architecture/06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | prohibits provider acquisition | Every QI-1 calculation |
| [LLD-SBX-A01-000010#R02](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r02) | [ARC-SBX-A01-000030#P01](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires the evaluator to reject contradictory states without disclosing a value | Every submitted selection |
| [LLD-SBX-A01-000010#R03](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r03) | [ARC-SBX-A01-000030#P01](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires exact conversion and grid tests | Reported amounts |
| [LLD-SBX-A01-000010#R04](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r04) | [ARC-SBX-A01-000030#P01](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires a qualified amount in base units | Admitted arithmetic |
| [LLD-SBX-A01-000010#R05](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r05) | [ARC-SBX-A01-000030#P01](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000030p01) | requires a single isolated handoff | Completion or interruption |
| [LLD-SBX-A01-000010#R05](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r05) | [ARC-SBX-A01-000010#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | requires delivery to the original invocation alone | Normal return |
| [LLD-SBX-A01-000010#V03](01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010v03) | [ARC-SBX-A01-000010#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | verifies isolation of simultaneous direct calls | Overlapping invocations |
