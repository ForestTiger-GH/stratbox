# Case admission and delegation dependencies

Direct consumer records for [Who can commit a request on a participant's behalf](01-Case-admission-and-delegation.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Request authority.
2. Investigation controller.
3. Watch coordinator.

## ARC-SBX-A01-000360

The request authority consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | [ARC-SBX-A01-000010#P02](../../01-Stratbox/01-Library-boundaries/01-Analytical-requests-and-values.md#arc-sbx-a01-000010p02) | requires the bound analytical terms | analytical order |
| [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | [ARC-SBX-A01-000370#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000370p01) | requires scope and stopping terms | delegated inquiry |
| [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | [ARC-SBX-A01-000380#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p01) | requires schedule terms | watch registration |
| [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | [ARC-SBX-A01-000390#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | permits dispatch only on the accepted obligation | admission effective |
| [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | [ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires ordered admission with a dispatch obligation | accepted work |
| [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires effective rights for this act | every admission |
| [ARC-SBX-A01-000360#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02) | [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | prohibits admission on a miss | pure inquiry |
| [ARC-SBX-A01-000360#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02) | [ARC-SBX-A01-000400#P03](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p03) | requires the original disposition and coverage term | inquiry |
| [ARC-SBX-A01-000360#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02) | [ARC-SBX-A01-000420#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires a permitted status release | returning a protected disposition |
| [ARC-SBX-A01-000360#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p03) | [ARC-SBX-A01-000400#P03](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p03) | requires the supported prefix and gaps | resuming a case |
| [ARC-SBX-A01-000360#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p03) | [ARC-SBX-A01-000420#P01](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p01) | requires filtering before reporting unread work | reopening a list |
| [ARC-SBX-A01-000360#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p03) | [ARC-SBX-A01-000420#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires the current combined exposure decision | releasing a resumed case or unread indication |
| [ARC-SBX-A01-000360#P04](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p04) | [ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires ordering against the possible original acceptance | closing intake |
| [ARC-SBX-A01-000360#P04](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p04) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires authority for a consequential exclusion | closing intake |

## ARC-SBX-A01-000370

The investigation controller consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000370#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000370p01) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires a mandate covering the requested discretion | assisted action |
| [ARC-SBX-A01-000370#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000370p01) | [ARC-SBX-A01-000530#P04](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p04) | permits a scoped proposal without action rights | assistance selected |
| [ARC-SBX-A01-000370#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000370p02) | [ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires one effective answer on the correct question | resuming a branch |
| [ARC-SBX-A01-000370#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000370p02) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires a permitted current respondent | supplying input |
| [ARC-SBX-A01-000370#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000370p03) | [ARC-SBX-A01-000360#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | prohibits automatic submission of a derived procedure | deriving a suggestion |
| [ARC-SBX-A01-000370#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000370p03) | [ARC-SBX-A01-000390#P02](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p02) | requires the status of already commissioned work | stopping an investigation |

## ARC-SBX-A01-000380

The watch coordinator consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000380#P01](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p01) | [ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires dated ownership and transfer state | creating or moving a watch |
| [ARC-SBX-A01-000380#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p02) | [ARC-SBX-A01-000040#P03](../../01-Stratbox/02-Domain-and-action-owners/01-Source-interpretation-and-coverage.md#arc-sbx-a01-000040p03) | requires actual source observation and limits | publisher monitoring |
| [ARC-SBX-A01-000380#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p02) | [ARC-SBX-A01-000390#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p01) | requires evidence for the scheduled visit | application-managed watch |
| [ARC-SBX-A01-000380#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p03) | [ARC-SBX-A01-000380#P02](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p02) | requires an attributable visit | publication notice |
| [ARC-SBX-A01-000380#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p03) | [ARC-SBX-A01-000410#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires current audience and destination grant | new notice order |
| [ARC-SBX-A01-000380#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p03) | [ARC-SBX-A01-000420#P02](../04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires clearance of the actual notice content | protected application notification |
| [ARC-SBX-A01-000380#P03](01-Case-admission-and-delegation.md#arc-sbx-a01-000380p03) | [ARC-SBX-A01-000550#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | requires an attributable notice attempt | service dispatch |
