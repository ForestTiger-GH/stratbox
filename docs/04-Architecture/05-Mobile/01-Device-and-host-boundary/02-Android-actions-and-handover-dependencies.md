# Android actions and handover dependencies

Direct consumer records for [What may the Android client decide locally](01-Android-actions-and-handover.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Android connection.
2. Android evidence and response.

## ARC-SBX-A01-000490

The android connection consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000490#P01](01-Android-actions-and-handover.md#arc-sbx-a01-000490p01) | [ARC-SBX-A01-000350#P02](../../03-Engine/01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p02) | requires the compatible Web offer | every Android attachment |
| [ARC-SBX-A01-000490#P01](01-Android-actions-and-handover.md#arc-sbx-a01-000490p01) | [ARC-SBX-A01-000420#P01](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p01) | requires the current permitted selection | remote search |
| [ARC-SBX-A01-000490#P01](01-Android-actions-and-handover.md#arc-sbx-a01-000490p01) | [ARC-SBX-A01-000440#P01](../../04-Desktop/01-Startup-and-platform-adapters/01-Windows-activation-and-attachment.md#arc-sbx-a01-000440p01) | prohibits dependence on a Windows client | all Android use |
| [ARC-SBX-A01-000490#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000490p02) | [ARC-SBX-A01-000360#P01](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | requires one host admission | remote request |
| [ARC-SBX-A01-000490#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000490p02) | [ARC-SBX-A01-000360#P02](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02) | requires the attributed decision | Android status inquiry |
| [ARC-SBX-A01-000490#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000490p02) | [ARC-SBX-A01-000420#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires the qualified release | result or progress view |
| [ARC-SBX-A01-000490#P03](01-Android-actions-and-handover.md#arc-sbx-a01-000490p03) | [ARC-SBX-A01-000360#P03](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p03) | requires the same open question | continuation on another client |
| [ARC-SBX-A01-000490#P03](01-Android-actions-and-handover.md#arc-sbx-a01-000490p03) | [ARC-SBX-A01-000510#P02](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000510p02) | prohibits silently transferring an unsent draft | handing over a reference |

## ARC-SBX-A01-000500

The android evidence and response consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000500#P01](01-Android-actions-and-handover.md#arc-sbx-a01-000500p01) | [ARC-SBX-A01-000210#P01](../../01-Stratbox/03-Execution-and-data-services/03-Editions-and-reader-products.md#arc-sbx-a01-000210p01) | requires the mark and date correspondence | chart detail |
| [ARC-SBX-A01-000500#P01](01-Android-actions-and-handover.md#arc-sbx-a01-000500p01) | [ARC-SBX-A01-000250#P03](../../01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000250p03) | requires file verification for the intended use | workbook return |
| [ARC-SBX-A01-000500#P01](01-Android-actions-and-handover.md#arc-sbx-a01-000500p01) | [ARC-SBX-A01-000490#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000490p02) | requires current evidence or an identified retained observation | remote result inspection |
| [ARC-SBX-A01-000500#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000500p02) | [ARC-SBX-A01-000320#P03](../../02-Forecast/03-Revision-and-collaboration-ports/01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03) | requires the effective domain disposition | forecast response |
| [ARC-SBX-A01-000500#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000500p02) | [ARC-SBX-A01-000370#P02](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000370p02) | requires the exact waiting question | supplying missing input |
| [ARC-SBX-A01-000500#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000500p02) | [ARC-SBX-A01-000490#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000490p02) | requires submission through the active authority | remote response |
| [ARC-SBX-A01-000500#P02](01-Android-actions-and-handover.md#arc-sbx-a01-000500p02) | [ARC-SBX-A01-000510#P02](../02-Client-state-and-background-services/01-Local-holdings-and-notices.md#arc-sbx-a01-000510p02) | requires preservation of the reviewed intention | consequential response |
