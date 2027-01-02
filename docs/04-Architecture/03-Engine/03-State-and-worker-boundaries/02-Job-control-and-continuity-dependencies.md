# Job control and continuity dependencies

Direct consumer records for [What survives loss of a worker or host](01-Job-control-and-continuity.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Worker supervisor.
2. Application continuity store.

## ARC-SBX-A01-000390

The worker supervisor consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000390#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | [ARC-SBX-A01-000010#P03](../../01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p03) | requires the effective library request | analytical work |
| [ARC-SBX-A01-000390#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | [ARC-SBX-A01-000180#P02](../../01-Stratbox/03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000180p02) | requires the independence disposition | separate calculation requested |
| [ARC-SBX-A01-000390#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | [ARC-SBX-A01-000260#P03](../../02-Forecast/01-Portable-package/01-Forecast-entry-and-portability.md#arc-sbx-a01-000260p03) | requires the permitted document operation | forecast work |
| [ARC-SBX-A01-000390#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | [ARC-SBX-A01-000400#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires a live admission and attempt claim | every application dispatch |
| [ARC-SBX-A01-000390#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires an effective action mandate | worker assignment |
| [ARC-SBX-A01-000390#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | [ARC-SBX-A01-000570#P02](../../06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires actual capacity and accumulated charges | shared service worker |
| [ARC-SBX-A01-000390#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000390p02) | [ARC-SBX-A01-000170#P02](../../01-Stratbox/03-Execution-and-data-services/01-Selective-execution-and-recovery.md#arc-sbx-a01-000170p02) | requires the remaining consumers of physical work | running analytical branch |
| [ARC-SBX-A01-000390#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000390p02) | [ARC-SBX-A01-000400#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires an ordered withdrawal or prior completion | job cancellation |
| [ARC-SBX-A01-000390#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000390p02) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires an effective grant for the affected withdrawal | participant requests cancellation |
| [ARC-SBX-A01-000390#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000390p02) | [ARC-SBX-A01-000550#P02](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires original service evidence | uncertain external effect |
| [ARC-SBX-A01-000390#P03](01-Job-control-and-continuity.md#arc-sbx-a01-000390p03) | [ARC-SBX-A01-000210#P03](../../01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p03) | requires the qualified representation | held report |
| [ARC-SBX-A01-000390#P03](01-Job-control-and-continuity.md#arc-sbx-a01-000390p03) | [ARC-SBX-A01-000250#P01](../../01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p01) | requires file-use and conversion limits | blocked file conversion |
| [ARC-SBX-A01-000390#P03](01-Job-control-and-continuity.md#arc-sbx-a01-000390p03) | [ARC-SBX-A01-000400#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires an explicit account of the block | retaining unfinished work |
| [ARC-SBX-A01-000390#P04](01-Job-control-and-continuity.md#arc-sbx-a01-000390p04) | [ARC-SBX-A01-000390#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | requires the original attempt evidence | any returned outcome |
| [ARC-SBX-A01-000390#P04](01-Job-control-and-continuity.md#arc-sbx-a01-000390p04) | [ARC-SBX-A01-000400#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires attribution to the current or historically liable attempt | completing a job |
| [ARC-SBX-A01-000390#P04](01-Job-control-and-continuity.md#arc-sbx-a01-000390p04) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires the current power to settle the work | worker or successor changes job standing |
| [ARC-SBX-A01-000390#P04](01-Job-control-and-continuity.md#arc-sbx-a01-000390p04) | [ARC-SBX-A01-000420#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires authorized result disclosure | delivering an outcome to a participant |

## ARC-SBX-A01-000400

The application continuity store consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000400#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | [ARC-SBX-A01-000410#P01](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p01) | requires a separately established recovery identity | operator begins isolated restore |
| [ARC-SBX-A01-000400#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires fresh authority for each reopened action | after isolated recovery and before operational use |
| [ARC-SBX-A01-000400#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | [ARC-SBX-A01-000420#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires current audience and exposure clearance | releasing restored contents |
| [ARC-SBX-A01-000400#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | [ARC-SBX-A01-000550#P03](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p03) | requires disposition of service-owned history | affected service obligations |
| [ARC-SBX-A01-000400#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | [ARC-SBX-A01-000570#P01](../../06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p01) | requires the actual service handover terms | provider change during restoration |
| [ARC-SBX-A01-000400#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | [ARC-SBX-A01-000570#P04](../../06-Plugins/02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p04) | requires resolved reach or explicit uncertainty | relying on a completed provider handover |
| [ARC-SBX-A01-000400#P03](01-Job-control-and-continuity.md#arc-sbx-a01-000400p03) | [ARC-SBX-A01-000400#P01](01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires a supported ordered decision prefix | reconstructing history |
| [ARC-SBX-A01-000400#P04](01-Job-control-and-continuity.md#arc-sbx-a01-000400p04) | [ARC-SBX-A01-000400#P02](01-Job-control-and-continuity.md#arc-sbx-a01-000400p02) | requires evidence of the handover | transferring outstanding obligations |
