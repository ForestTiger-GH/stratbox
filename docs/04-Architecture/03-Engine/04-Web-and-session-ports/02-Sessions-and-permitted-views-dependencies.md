# Sessions and permitted views dependencies

Direct consumer records for [Where is each session and disclosure checked](01-Sessions-and-permitted-views.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Session and mandate authority.
2. Disclosure authority.
3. Browser interface.

## ARC-SBX-A01-000410

The session and mandate authority consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000410#P01](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p01) | [ARC-SBX-A01-000400#P03](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p03) | requires effective membership and history scope | reestablishing access |
| [ARC-SBX-A01-000410#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | [ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires a grant predicate evaluated in the governing order | mutable grant guarding commitment |
| [ARC-SBX-A01-000410#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | [ARC-SBX-A01-000410#P01](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p01) | requires an attributable live role | session-mediated action |
| [ARC-SBX-A01-000410#P03](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p03) | [ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires ordered access change and prior standing | revocation |

## ARC-SBX-A01-000420

The disclosure authority consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000420#P01](01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p01) | [ARC-SBX-A01-000230#P01](../../01-Stratbox/04-SDK-and-extension-ports/01-Library-callers-and-adapters.md#arc-sbx-a01-000230p01) | requires eligible analytical entries | application catalogue |
| [ARC-SBX-A01-000420#P01](01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p01) | [ARC-SBX-A01-000410#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires visibility in the active context | every protected search |
| [ARC-SBX-A01-000420#P01](01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p01) | [ARC-SBX-A01-000420#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires the actual response and concurrent exposure check | selection returned to a participant |
| [ARC-SBX-A01-000420#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | [ARC-SBX-A01-000400#P01](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires exposure reservation before response | interacting disclosures |
| [ARC-SBX-A01-000420#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | [ARC-SBX-A01-000410#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires permission for the combined disclosure | releasing protected material |

## ARC-SBX-A01-000430

The browser interface consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000430#P01](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p01) | [ARC-SBX-A01-000350#P02](../01-Host-and-client-topology/01-Application-authority-and-placement.md#arc-sbx-a01-000350p02) | requires the designated Web offer and verified session | browser access |
| [ARC-SBX-A01-000430#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p02) | [ARC-SBX-A01-000360#P01](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | requires one host decision on the reviewed request | browser submission |
| [ARC-SBX-A01-000430#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p02) | [ARC-SBX-A01-000360#P02](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p02) | requires the original disposition | returning after lost contact |
| [ARC-SBX-A01-000430#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p02) | [ARC-SBX-A01-000360#P03](../02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p03) | requires the permitted case position | restored chat |
| [ARC-SBX-A01-000430#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p02) | [ARC-SBX-A01-000390#P02](../03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000390p02) | requires a real withdrawal request | deliberate cancellation |
| [ARC-SBX-A01-000430#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p02) | [ARC-SBX-A01-000410#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires the current action and scope | browser order changing work |
| [ARC-SBX-A01-000430#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p02) | [ARC-SBX-A01-000420#P02](01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires a permitted response for the active tab | protected content |
| [ARC-SBX-A01-000430#P03](01-Sessions-and-permitted-views.md#arc-sbx-a01-000430p03) | [ARC-SBX-A01-000410#P03](01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p03) | requires closure of the identified access | user chooses to end a session |
