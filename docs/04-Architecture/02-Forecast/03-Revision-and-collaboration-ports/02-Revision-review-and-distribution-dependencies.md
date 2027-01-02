# Revision review and distribution dependencies

Direct consumer records for [Where do approval, issue and delivery take effect](01-Revision-review-and-distribution.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Review authority.
2. Forecast issue register.
3. Circulation manager.

## ARC-SBX-A01-000320

The review authority consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000320#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p01) | [ARC-SBX-A01-000280#P04](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p04) | requires the exact reviewed copy and missing evidence | opening review |
| [ARC-SBX-A01-000320#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p01) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires the verified participant and current appointment | shared application |
| [ARC-SBX-A01-000320#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p01) | [ARC-SBX-A01-000530#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | permits contact resolution within confirmed scope | optional directory |
| [ARC-SBX-A01-000320#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p02) | [ARC-SBX-A01-000320#P04](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04) | requires one effective appointment and predecessor check | delegating a decision |
| [ARC-SBX-A01-000320#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p02) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires active delegation and successor eligibility | application-mediated assignment |
| [ARC-SBX-A01-000320#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03) | [ARC-SBX-A01-000320#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p01) | requires the retained question, rights and reviewed representation | binding response |
| [ARC-SBX-A01-000320#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03) | [ARC-SBX-A01-000320#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p02) | requires the active appointment and counted advice | delegated or conditional position |
| [ARC-SBX-A01-000320#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03) | [ARC-SBX-A01-000320#P04](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04) | requires effective decision order and recoverable disposition | binding response |
| [ARC-SBX-A01-000320#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires current action authority at acceptance | shared application |
| [ARC-SBX-A01-000320#P04](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04) | [ARC-SBX-A01-000400#P01](../../03-Engine/03-State-and-worker-boundaries/01-Job-control-and-continuity.md#arc-sbx-a01-000400p01) | requires a joint conditional change and original answer | application supplies ordering |
| [ARC-SBX-A01-000320#P04](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04) | [ARC-SBX-A01-000550#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | prohibits treating a channel receipt as a decision | every review |

## ARC-SBX-A01-000330

The forecast issue register consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000330#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | [ARC-SBX-A01-000280#P04](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p04) | requires the approved exact workbook and accompanying material | issuing a document |
| [ARC-SBX-A01-000330#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | [ARC-SBX-A01-000320#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p03) | requires the applicable joint conclusion | issue after agreement |
| [ARC-SBX-A01-000330#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | [ARC-SBX-A01-000320#P04](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04) | requires an exclusive predecessor decision | designated single issue |
| [ARC-SBX-A01-000330#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires issuer authority at the designation boundary | application-mediated designation |
| [ARC-SBX-A01-000330#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p02) | [ARC-SBX-A01-000280#P02](../02-Document-and-calculation-owners/01-Forecast-documents-and-quantities.md#arc-sbx-a01-000280p02) | requires identified changes against the chosen basis | new round |
| [ARC-SBX-A01-000330#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p03) | [ARC-SBX-A01-000320#P04](01-Revision-review-and-distribution.md#arc-sbx-a01-000320p04) | requires the effective decision history | inquiry |

## ARC-SBX-A01-000340

The circulation manager consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000340#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p01) | [ARC-SBX-A01-000330#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p03) | requires the active issue, standing and retained terms | approved mailing |
| [ARC-SBX-A01-000340#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p01) | [ARC-SBX-A01-000420#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires the actual permitted disclosure for the audience | application-managed communication |
| [ARC-SBX-A01-000340#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | [ARC-SBX-A01-000330#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p03) | requires the effective issue and current restrictions at the governing event | each distribution attempt |
| [ARC-SBX-A01-000340#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | [ARC-SBX-A01-000340#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p01) | requires individual scope and applicable permission | sending |
| [ARC-SBX-A01-000340#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires fresh sender and destination authority | each application-mediated attempt |
| [ARC-SBX-A01-000340#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | [ARC-SBX-A01-000420#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires confirmation of the actual exposure scope | each application-mediated release |
| [ARC-SBX-A01-000340#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | [ARC-SBX-A01-000550#P01](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | requires a distinct authorized submission | service mailing |
| [ARC-SBX-A01-000340#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | [ARC-SBX-A01-000550#P02](../../06-Plugins/01-Provider-and-consumer-ports/01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires the responsible history for each consequence | interrupted service mailing |
| [ARC-SBX-A01-000340#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p03) | [ARC-SBX-A01-000330#P01](01-Revision-review-and-distribution.md#arc-sbx-a01-000330p01) | requires a valid successor designation | distributing a corrected issue |
| [ARC-SBX-A01-000340#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p03) | [ARC-SBX-A01-000340#P02](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p02) | requires the account of possible earlier exposures | stopping or correcting a mailing |
| [ARC-SBX-A01-000340#P03](01-Revision-review-and-distribution.md#arc-sbx-a01-000340p03) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires authority for the proposed remedy | application correction or stop order |
