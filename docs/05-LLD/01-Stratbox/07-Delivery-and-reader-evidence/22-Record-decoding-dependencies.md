# Decoding records across fragments · Direct dependencies

The [consuming decision](21-LLD-SBX-A01-000520-Record-decoding.md) owns these bindings in the proposed design. The worked profile uses a vertical bar, quoted fields and decimal commas. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-000520

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-000520#I01](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520i01) | [ARC-SBX-A01-000250#P02](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires a bounded stream and actual occurrence | Every decoded table |
| [LLD-SBX-A01-000520#R01](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r01) | [LLD-SBX-A01-000510#R02](19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02) | requires a fixed selection and confirmed extent | Member read |
| [LLD-SBX-A01-000520#R01](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r01) | [LLD-SBX-A01-000260#R02](../04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r02) | requires limits for record and decoder state | Bounded work |
| [LLD-SBX-A01-000520#R02](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r02) | [ARC-SBX-A01-000250#P02](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires precise continuation and recorded coverage | Fragmented input |
| [LLD-SBX-A01-000520#R03](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r03) | [ARC-SBX-A01-000020#P02](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | requires original dimensions and native field meaning | Economic records |
| [LLD-SBX-A01-000520#R03](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r03) | [LLD-SBX-A01-000510#R04](19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r04) | requires applicable common descriptors outside the container | Detached reading |
| [LLD-SBX-A01-000520#R04](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r04) | [LLD-SBX-A01-000260#R03](../04-Plan-and-value-lifetime/21-LLD-SBX-A01-000260-Execution-capacity.md#lld-sbx-a01-000260r03) | requires allowance for additional reading and retained state | Replay or extension |
| [LLD-SBX-A01-000520#R04](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520r04) | [ARC-SBX-A01-000540#P03](../../../04-Architecture/06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p03) | requires independent reader position and restoration | Lent input |
| [LLD-SBX-A01-000520#V01](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520v01) | [ARC-SBX-A01-000250#P02](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | verifies partition independence and evidence at end | Quoted field and fragmented code |
| [LLD-SBX-A01-000520#V02](21-LLD-SBX-A01-000520-Record-decoding.md#lld-sbx-a01-000520v02) | [ARC-SBX-A01-000020#P02](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p02) | verifies that lossy decoding cannot supply an identifier | Distinct original codes |
