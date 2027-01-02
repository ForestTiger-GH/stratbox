# LLD-SBX-A01-000970 · Selection and replay of converted filings

**One accepted transfer out of one offered can cover only one of two selected issues.** This proposed [collection decision](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/07-DBF-evidence-and-transfer.md#2-conversion-and-availability) separates [conversion, receipt and later replay](../../../03-How/01-Stratbox/02-Collection-and-decoding/10-Converting-and-reopening-DBF-issues.md). It preserves the selection denominator even when the recipient never sees an omitted issue.

[Direct dependencies](52-Form-replay-dependencies.md#lld-sbx-a01-000970) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000060#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000060m02) · [R01](#lld-sbx-a01-000970r01). Decides whether complete physical issues satisfy the selected collection policy.
- Contributes [ARC-SBX-A01-000250#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m03) · [R02](#lld-sbx-a01-000970r02). Checks the actual return and the disclosed omissions.
- Contributes [ARC-SBX-A01-000220#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000220m03) · [R03](#lld-sbx-a01-000970r03). Resolves delivery effects and outstanding changes at the intended destination.
- Contributes [ARC-SBX-A01-000250#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000250m02) · [R04](#lld-sbx-a01-000970r04). Restores the actual reading and deletion boundaries under the effective profile.

## Contents

1. Decide what can be returned.
2. Establish what was offered and accepted.
3. Recover the actual transfer history.
4. Reopen for a financial use.

## 1. Apply the result policy

### LLD-SBX-A01-000970#I01

**FIXED.** The form interpreter applies the collection policy to the selected issues. The receiving examiner determines what arrived. Each effect owner retains its own history. An independently authorized preservation outcome can survive rejection of the collection.

### LLD-SBX-A01-000970#R01

Freeze the [selected pairs](45-LLD-SBX-A01-000940-Form-calendar.md#lld-sbx-a01-000940r01), known coverage and [issue findings](49-LLD-SBX-A01-000960-Form-conversion.md#lld-sbx-a01-000960r04). Preserve required but unattempted positions. Distinguish invalid material from an unavailable publication. An unsettled assessment of submitted material stays open if it could change the decision. Let G contain complete eligible issues. Confirm that there is no unidentified conflict in the admitted set.

**BOUNDED_OPEN.** The caller chooses rejection or isolation of invalid issues independently of full or permitted partial coverage. Apply the first decisive condition.

| Condition | Collection result |
| --- | --- |
| Reject invalid and any submitted issue is invalid | Withhold for invalid material |
| Reject invalid and a necessary validity check is pending | Hold acceptance pending that finding |
| G empty | No usable collection at this stage |
| Full required and expected extent open or any selected issue outside G | Withhold and report the gap |
| Otherwise | Return G with the effective choices, omissions and limits |

An open publication search can support a permitted limited return. Its unexamined extent cannot be reported as a verified absence. Isolation preserves only independently complete issues. It never turns an invalid issue into a valid partial conversion.

## 2. Establish the recipient's set

### LLD-SBX-A01-000970#R02

For replay require an identified collection report with origin, policy, selected issues, offered membership, actual revisions and omissions. Establish origin under the permitted sender evidence independently of the internal consistency of that report. A display-only offer can have a narrower contract. Restrict access to deleted positions and original strings separately from display permission.

From the actual order and report enumerate expected issue, member, table and companion occurrences. Compare the receiver's actual material with each declared [table and evidence pair](49-LLD-SBX-A01-000960-Form-conversion.md#lld-sbx-a01-000960r03). Require identity and multiplicity, effective decoding, content, field and record correspondence, rights and consistent revision. Expose supplied, accepted, unconfirmed, disputed, missing and unexpected material within permitted scope. Never merge an unexplained additional CSV into the declared set.

Keep contradictory evidence about the offer open. Withhold reliance on a report whose origin or consistency cannot support the request. Reapply R01 to the receiver's established material under the selection terms. Account separately for accepted of supplied, accepted of promised delivery and qualified of selected for the requested source population. Label any open denominator.

## 3. Recover the effect

### LLD-SBX-A01-000970#R03

For each intended recipient, destination, delivery unit, edition, predecessor and stage establish the [actual event](../06-Edition-commit-and-recovery/13-LLD-SBX-A01-000460-Release-receipts.md#lld-sbx-a01-000460r02) under the [protected attempt](../06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r02). Apply the effective target check for any placement. A prior receipt can coexist with a missing display copy, damaged retained material or a revoked right today. After interruption resolve the [original history](../06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r03) and check [repeat safety](../06-Edition-commit-and-recovery/07-LLD-SBX-A01-000290-Repeating-an-uncertain-change.md#lld-sbx-a01-000290r04) before a further change. A successful local repair cannot assert publisher freshness or historical delivery.

## 4. Determine subsequent use

### LLD-SBX-A01-000970#R04

Match the exact retained revision and material to the new question, scope and effective decoding policy **per member**. Compare selected interpretation, actual mapping and deletion treatment. Reordering equivalent choices can preserve these decisions. A changed effective interpretation needs a new assessment even if old displayed values agree.

Where financial use requires physical reconstruction, require complete qualification and [every original position](49-LLD-SBX-A01-000960-Form-conversion.md#lld-sbx-a01-000960r02) in order with deleted records marked. Exclude deleted records from active financial observations. A missing visible copy, altered table and inaccessible original call for distinct findings. Require separate [preservation and origin evidence](../04-Plan-and-value-lifetime/01-LLD-SBX-A01-000120-Statistical-route-admission.md#lld-sbx-a01-000120r03) for the original or its role in the rendition. Return the qualified active positions to the field interpreter. A model, workbook and harmonised admission each require their own checks.

Bound selected and offered positions, actual verification reads, recipient capacity, file sizes, evidence lifetime and outstanding inquiries. With indexed membership use one comparison per expected and actual occurrence plus content inspection. On a tighter downstream limit retain the earlier verification and report the new unsupported extent. Delivery cannot override that limit.

### LLD-SBX-A01-000970#V01

Only April is good. May is unavailable. Rejection of invalid inputs with partial coverage allows April. Change May to known damaged input. The same choice withholds the collection. Isolation with partial coverage allows April in either case. Full coverage fails in both.

### LLD-SBX-A01-000970#V02

April and May were selected. The authorized limited offer contains April only and this is exactly what arrived. Receipt is one of one supplied and coverage one of two selected. Add a May file with no matching report or companion. It remains unexpected. A later loss of April's visible copy changes current availability without cancelling the established receipt.
