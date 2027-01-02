# LLD-SBX-A01-002410 · Peers and the lifetime of a link

**A useful economic peer can stay the same when its statistical rank changes.** This proposed [peer and context decision](../../../02-What/01-Stratbox/01-Statistical-objects/44-Economic-links-between-indicators.md#3-which-series-makes-a-useful-comparison) establishes [which links still apply](../../../03-How/01-Stratbox/01-Discovery-and-preparation/32-Finding-an-economic-connection.md) before any scoring.

[Direct dependencies](124-Connection-scope-dependencies.md#lld-sbx-a01-002410) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M05](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m05) · [R03](#lld-sbx-a01-002410r03). Resolves the valid reasons and unanswered portion of each connection request.
- Contributes [ARC-SBX-A01-000110#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m04) · [R02](#lld-sbx-a01-002410r02). Supplies the peer rule and eligible population before scoring.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-002410r02). Establishes whether the categories and measurement periods correspond.
- Contributes [ARC-SBX-A01-000420#M01](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m01) · [R03](#lld-sbx-a01-002410r03). Limits the membership available in an application response.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R03](#lld-sbx-a01-002410r03). Checks the combined exposure of the permitted answer.

## Contents

1. Establish the grounds for a link.
2. Test a peer on its own evidence.
3. Return only applicable connections.
4. Challenge expiry and incomplete lookup.

## 1. Establish the grounds for a link

### LLD-SBX-A01-002410#I01

**FIXED.** The connection owner identifies a directed relation with its evidence and validity. The catalogue governs the eligible universe. A personal choice changes the reader's view within that universe. It gives no statistical weight to a candidate.

### LLD-SBX-A01-002410#R01

Bind the selected endpoint, other endpoint or permitted candidate class, direction, relation type, role in the question, evidence source and edition, populations, applicable coordinates, validity limits, exceptions and current audience. For an interval use its actual period convention. When a relation changes inside it, split at each material boundary unless a supported bridge applies to the whole. Preserve the unsupported intervals.

For each eligible endpoint distinguish verified representation, [construction or counterpart](121-LLD-SBX-A01-002400-Counterpart-roles.md#lld-sbx-a01-002400r02), peer, common issuer, common method, personal pin and earlier measured result. Store each reason in the finding with its own applicability. Do not substitute common publication for common construction, or a pin for an economic relationship.

## 2. Test a peer on its own evidence

### LLD-SBX-A01-002410#R02

For the peer role establish the [selection rule](83-LLD-SBX-A01-001940-Peer-rank.md#lld-sbx-a01-001940r01) before observing the compared movement. Compare required dimensions on that rule. A mandatory mismatch rules out the peer for that use. An unknown mandatory dimension leaves the comparison unassessed. Report qualifying differences on allowed dimensions including economic structure, common currency basis, reference date, exposure weight and inclusion of the selected unit.

For a composition test with exhaustive disjoint industry weights summing to one, one permitted rule uses half the sum of absolute differences in shares. Require the same categories and eligibility period. Admit a peer under an inclusive maximum only with established distance at most that bound. If a category is unknown, do not set it to zero. A rule using different weights or tolerance defines a separate question.

## 3. Return only applicable connections

### LLD-SBX-A01-002410#R03

Collect surviving relations without merging their meanings. Return each permitted result with direction, actual validity, evidence and unresolved exceptions. A verified connection can be offered even without an eligible statistic. Provide a saved measured finding only with its original support and use limits. No fresh search, fit or saved preference is committed on opening the list.

If no result survives, distinguish completed examination with no supported relation in scope, unresolved eligibility, failed lookup and unexamined remainder where disclosure allows. A hidden count cannot be reconstructed by subtracting from an unrestricted total. Check the actual combined response before exposure.

### LLD-SBX-A01-002410#R04

**BOUNDED_OPEN.** The analyst can request one kind of connection or a grouped account. The same conditions govern a page and a full list. Bound candidate count, category comparisons, range intersections and returned evidence. On an interruption freeze the inspected subset and last supported position. Resume only on the same accessible ordering and definition revisions. Otherwise establish a new scope and repeat the affected tests.

## 4. Challenge expiry and incomplete lookup

### LLD-SBX-A01-002410#V01

Target shares are 60% and 40%. Peers at 55% and 45%, and at 70% and 30%, have distances 0.05 and 0.10. An inclusive upper bound of 0.05 selects only the first. Pinning the second changes no distance. A country containing the target may also satisfy a distance test while overlapping the target.

### LLD-SBX-A01-002410#V02

A component leaves a published total on 1 July. A June connection remains valid. A July lookup interrupted after inspecting only earlier evidence cannot establish an absence in July. A title retained in both months cannot extend the connection.
