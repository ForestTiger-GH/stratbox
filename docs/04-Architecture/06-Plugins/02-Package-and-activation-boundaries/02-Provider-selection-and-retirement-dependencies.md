# Provider selection and retirement dependencies

Direct consumer records for [Which provider remains responsible after a change](01-Provider-selection-and-retirement.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Provider selection.
2. Resource and succession manager.

## ARC-SBX-A01-000560

The provider selection consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000560#P01](01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p01) | [ARC-SBX-A01-000560#P02](01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p02) | requires compatible declarations for the selected layout | resolving competing providers |
| [ARC-SBX-A01-000560#P03](01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p03) | [ARC-SBX-A01-000560#P01](01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p01) | requires an eligible choice | opening a service |
| [ARC-SBX-A01-000560#P03](01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p03) | [ARC-SBX-A01-000570#P02](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires an acquisition budget | resource allocation |
| [ARC-SBX-A01-000560#P03](01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p03) | [ARC-SBX-A01-000570#P03](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p03) | requires release of partial acquisition | failed activation |

## ARC-SBX-A01-000570

The resource and succession manager consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000570#P01](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p01) | [ARC-SBX-A01-000560#P02](01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p02) | requires a compatible replacement | provider change |
| [ARC-SBX-A01-000570#P03](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p03) | [ARC-SBX-A01-000550#P02](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires the extent of possible commitment | withdrawal with an uncertain effect |
| [ARC-SBX-A01-000570#P03](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p03) | [ARC-SBX-A01-000570#P02](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires the actual outstanding users and charges | closure |
| [ARC-SBX-A01-000570#P04](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p04) | [ARC-SBX-A01-000550#P02](../01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires original consequence evidence | claiming transfer settles prior effects |
| [ARC-SBX-A01-000570#P04](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p04) | [ARC-SBX-A01-000570#P01](01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p01) | requires the effective boundary and actual history custodian | settling old obligations |
