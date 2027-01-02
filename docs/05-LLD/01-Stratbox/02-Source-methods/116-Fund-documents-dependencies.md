# Fund documents and converted deposits · Direct dependencies

The [consuming decision](115-LLD-SBX-A01-001290-Fund-documents.md) owns these bindings in the proposed design. Volume, preferred shares and VEB deposits. Apply the stated condition to each row on the same edition. Hold the affected use if the condition cannot be established.

## Contents

1. Resolve the participants and constraints for this decision.

## LLD-SBX-A01-001290

| From | To | Relation | When |
| --- | --- | --- | --- |
| [LLD-SBX-A01-001290#I01](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290i01) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires a supported fund report position | Document intake |
| [LLD-SBX-A01-001290#R01](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r01) | [LLD-SBX-A01-001260#R02](109-LLD-SBX-A01-001260-Fiscal-selection.md#lld-sbx-a01-001260r02) | requires a specific qualified fiscal attachment | Native material |
| [LLD-SBX-A01-001290#R01](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r01) | [ARC-SBX-A01-000040#P02](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p02) | requires the selected fiscal edition at the requested cutoff | Statement intake |
| [LLD-SBX-A01-001290#R01](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r01) | [ARC-SBX-A01-000250#P02](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p02) | requires actual original and converted occurrences and read limits | Deposit conversion |
| [LLD-SBX-A01-001290#R01](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r01) | [ARC-SBX-A01-000250#P03](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p03) | requires verified representation and preserved sign on the selected positions | Source fidelity |
| [LLD-SBX-A01-001290#R02](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r02) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires subject, date, heading and exactly one eligible grid | Field selection |
| [LLD-SBX-A01-001290#R03](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r03) | [LLD-SBX-A01-001280#R02](113-LLD-SBX-A01-001280-Fund-positions.md#lld-sbx-a01-001280r02) | requires verified percentage encoding | Relative fund size |
| [LLD-SBX-A01-001290#R03](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r03) | [ARC-SBX-A01-000020#P03](../../../04-Architecture/01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000020p03) | requires compatible financial quantity and currency basis | Unit normalization |
| [LLD-SBX-A01-001290#R03](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r03) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires the actual institution, instrument and measured role | Placement identity |
| [LLD-SBX-A01-001290#R04](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r04) | [LLD-SBX-A01-000510#R02](../07-Delivery-and-reader-evidence/19-LLD-SBX-A01-000510-Members-and-companions.md#lld-sbx-a01-000510r02) | requires the examined extent and material identities | Reader qualification |
| [LLD-SBX-A01-001290#R04](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290r04) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | requires the actual source assurance and unresolved portions | Return |
| [LLD-SBX-A01-001290#V01](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290v01) | [ARC-SBX-A01-000080#P01](../../../04-Architecture/01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000080p01) | verifies that valuation and nominal amount remain distinct | Preferred shares |
| [LLD-SBX-A01-001290#V02](115-LLD-SBX-A01-001290-Fund-documents.md#lld-sbx-a01-001290v02) | [ARC-SBX-A01-000250#P03](../../../04-Architecture/01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p03) | verifies that association alone cannot establish fidelity | Changed sign |
