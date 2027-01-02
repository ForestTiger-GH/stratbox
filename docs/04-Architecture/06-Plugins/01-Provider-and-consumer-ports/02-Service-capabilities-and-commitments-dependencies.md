# Service capabilities and commitments dependencies

Direct consumer records for [Who answers for an optional service's work](01-Service-capabilities-and-commitments.md). Use these with the [architecture profiles](../../README.md) on the same publication tree. A condition applies only to its row. Treat an unknown prerequisite as unestablished.

## Contents

1. Service contract boundary.
2. Object and source service.
3. Effect and inquiry service.

## ARC-SBX-A01-000530

The service contract boundary consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires effective application permission | acting for a host participant |
| [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | [ARC-SBX-A01-000560#P03](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p03) | requires the exact provider and generation | bound service operation |
| [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | [ARC-SBX-A01-000570#P02](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires the actual remaining resources | resource-bound operation |
| [ARC-SBX-A01-000530#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p02) | [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires the admitted object and extent | catalogue or material read |
| [ARC-SBX-A01-000530#P03](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p03) | [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires binding to the requested use | rendering or returning a file |
| [ARC-SBX-A01-000530#P04](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p04) | [ARC-SBX-A01-000360#P01](../../03-Engine/02-Application-services/01-Case-admission-and-delegation.md#arc-sbx-a01-000360p01) | prohibits executing a proposed action on suggestion alone | every suggestion |
| [ARC-SBX-A01-000530#P04](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p04) | [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires a scoped advisory operation | optional assistance |
| [ARC-SBX-A01-000530#P05](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p05) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires a current inquiry mandate independent of write permission | application inquiry |
| [ARC-SBX-A01-000530#P05](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p05) | [ARC-SBX-A01-000550#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | prohibits submitting to determine a prior outcome | historical inquiry |
| [ARC-SBX-A01-000530#P05](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p05) | [ARC-SBX-A01-000560#P03](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000560p03) | prohibits requiring activation of a new writer | historical inquiry |
| [ARC-SBX-A01-000530#P05](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p05) | [ARC-SBX-A01-000570#P02](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires an available inspection allowance | metered history service |

## ARC-SBX-A01-000540

The object and source service consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000540#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p01) | [ARC-SBX-A01-000530#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p02) | requires the identified source and revision | source read |
| [ARC-SBX-A01-000540#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p02) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires the effective removal grant | application-mediated source removal |
| [ARC-SBX-A01-000540#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p02) | [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires separate removal terms | deleting the original after a copy |
| [ARC-SBX-A01-000540#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p02) | [ARC-SBX-A01-000550#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | requires separate acceptance at the destination | placing the copy |
| [ARC-SBX-A01-000540#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p02) | [ARC-SBX-A01-000550#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | requires attributable earlier acceptance | before separately authorized removal |
| [ARC-SBX-A01-000540#P03](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p03) | [ARC-SBX-A01-000570#P02](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires a lease and scope for the active users | lending or sharing |
| [ARC-SBX-A01-000540#P03](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000540p03) | [ARC-SBX-A01-000570#P03](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p03) | requires return or isolation of lent state | last consumer leaves |

## ARC-SBX-A01-000550

The effect and inquiry service consumes the following contracts. Read the condition at the point of use.

| From | To | Relation | When |
| --- | --- | --- | --- |
| [ARC-SBX-A01-000550#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | [ARC-SBX-A01-000410#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000410p02) | requires a current right at the external effect boundary | placement for an application with revocable permission |
| [ARC-SBX-A01-000550#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | [ARC-SBX-A01-000530#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p01) | requires exact authority and capability | external service action |
| [ARC-SBX-A01-000550#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | [ARC-SBX-A01-000570#P02](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p02) | requires capacity through the decision | metered submission |
| [ARC-SBX-A01-000550#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | [ARC-SBX-A01-000420#P02](../../03-Engine/04-Web-and-session-ports/01-Sessions-and-permitted-views.md#arc-sbx-a01-000420p02) | requires a permitted response including prior disclosures | protected application reply |
| [ARC-SBX-A01-000550#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | [ARC-SBX-A01-000530#P05](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p05) | requires bounded read-only access to the prior decision | every service inquiry |
| [ARC-SBX-A01-000550#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | [ARC-SBX-A01-000550#P01](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p01) | prohibits submission on missing evidence | status inquiry |
| [ARC-SBX-A01-000550#P02](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p02) | [ARC-SBX-A01-000550#P03](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p03) | requires history and evidence of gaps | restored provider inquiry |
| [ARC-SBX-A01-000550#P03](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p03) | [ARC-SBX-A01-000530#P05](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000530p05) | requires proof of the actual inspection scope | restoring service evidence for use |
| [ARC-SBX-A01-000550#P03](01-Service-capabilities-and-commitments.md#arc-sbx-a01-000550p03) | [ARC-SBX-A01-000570#P01](../02-Package-and-activation-boundaries/01-Provider-selection-and-retirement.md#arc-sbx-a01-000570p01) | requires established custody and former service scope | transferred provider history |
