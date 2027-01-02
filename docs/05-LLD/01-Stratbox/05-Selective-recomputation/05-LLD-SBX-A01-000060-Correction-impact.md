# LLD-SBX-A01-000060 · Reconsidering uses after a correction

**Recheck a claim against the evidence its reader actually received.** Restoring the original amount can invalidate an intermediate correction. The proposed impact decision keeps that intermediate use and distinguishes renewed evidence from a changed number.

Follow the [impact procedure](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/11-Finding-the-uses-of-a-correction.md) and the [thirteen-transition worked history](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/12-Replaying-a-history-of-corrections.md). The question is whether a use requires review. Sending a notice or replacing an issue is a further act.

[Direct dependencies](06-Correction-impact-dependencies.md#lld-sbx-a01-000060) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R02](#lld-sbx-a01-000060r02). Determines the reach of a correction over actual uses, intermediate readings and missing lineage.
- Contributes [ARC-SBX-A01-000030#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000030m02) · [R02](#lld-sbx-a01-000060r02). Separates changes in the two cumulative endpoints when an affected use is a quarterly difference.

## Contents

1. Establish the review population and its four baselines.
2. Locate a change through both used and excluded evidence.
3. Replay each transition under the reader's rule.
4. Resume a bounded examination and check the omissions.

## 1. Establish the frame

### LLD-SBX-A01-000060#I01

**FIXED.** The catalogue owns the reach assessment. The responsible author or reviewer decides the remedy for each use. The release authority alone can change an issued product under its own grant. A claim of complete reach requires an independent [review population](../../../02-What/01-Stratbox/03-Operation-contracts/35-Checking-the-reach-of-a-revision.md#1-what-population-is-covered). Agreement of a reference list with its inverse cannot reveal an omitted book.

### LLD-SBX-A01-000060#R01

Freeze the review window, population evidence, permitted viewers, effective rules, transitions and original [selection records](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r04). Reconcile issued contents, retained analyses, decisions, deliveries and later quotations with the coverage agreement. Classify each intended unit as inspectable, inaccessible, outside the agreement or still to be examined. Keep the distinction between an empty verified population and unknown scope.

Identify a use by product and edition, actual fragment or decision, owner, audience and time. Bind the exact assertion, direction, unit, period, precision, coverage, promised form and method. For text requiring interpretation obtain confirmation or keep the larger passage in scope. Select the matching [baseline](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/32-Which-uses-depend-on-a-release.md#3-which-earlier-state-is-the-reference) separately.

| Decision | Compare with | On inadequate evidence |
| --- | --- | --- |
| Source change | Last adequate observation of that scope | Preserve the unobserved interval |
| Analytical change | Last qualified answer to that question | A later failed reading leaves standing unresolved |
| Correction for a recipient | Actual issued fragment received by that recipient | Reconstruct the copy or hold the remedy |
| Outstanding task notice | Last communicated disposition for that task and audience | Keep any unproved communication outstanding |

## 2. Establish reach

### LLD-SBX-A01-000060#R02

From every expected use recover operands, signed roles, qualifying checks, controls, mappings, method versions, evidence claims, populations, rejected alternatives and relevant absences. For each changed premise recover dependent uses, including periods outside the displayed window. Add a roster or rule dependency for an open competition so that a newly eligible entrant can change a leader even without a previous row. Reconcile both directions against the independent frame. A missing edge is a question for the actual fragment and decision, not proof of independence.

Start at all changed facts. Traverse consumer references with a queue keyed by fact, version, use, transition and affected property. Record each visited key and all contributing edges, including return edges. Continue until no unvisited keys remain. A cycle terminates discovery but cannot justify itself. Hold conclusions that rely on circular evidence. Use the [signed change rule](01-LLD-SBX-A01-000030-Quarter-revision-attribution.md#lld-sbx-a01-000030r03) for cumulative windows where applicable. When the contribution cancels, keep any change of evidence, membership, control, meaning or form.

**BOUNDED_OPEN.** The review owner can choose full examination or selective review. Exclude an expected use only with proof that no affected input or omitted alternative can change a protected property for that use. If reach is uncertain, widen to an independently bounded family or to the whole verified frame. Otherwise limit the conclusion. Count discovery, maintenance, recovery, computation and confirmation before claiming savings.

## 3. Decide per transition

### LLD-SBX-A01-000060#R03

For each reader initialize the last assessed reading at the verified opening. Apply each transition once to its direct predecessor. Carry forward unaffected fields. For a full comparison compute every reading afresh. For a selective comparison take the union of affected uses and examine each once. Retain the reason for every exclusion. Update evidence even where the tracked fields do not change.

In the [worked history](../../../02-What/01-Stratbox/05-Product-and-release-obligations/28-Reviewing-a-sequence-of-corrections.md#1-what-does-each-reader-follow) use exact hundredths of a billion for all input values. Let A = June − March. R tracks A − B and presence of C. N tracks the national amount if comparable and otherwise a distinct hold. F tracks the fixed forecast less A. For each signed gap g in hundredths retain its sign in {negative, zero, positive} **before** computing the integer magnitude floor((|g| + 50) / 100). Round the nonnegative national amount the same way when comparable. Retain the unrounded amount in the evidence.

For each assessed use compare the complete tuple with its immediately preceding assessment. Any tracked change opens one review. Record that assessment even if no review opens. A carried use retains its previous tuple. Keep occurrence changes separately. Another reader tracking exact values or a threshold needs its own projection. Never substitute this example's rounding agreement for a different one.

### LLD-SBX-A01-000060#R04

Associate each review with the use, transition, rule revision, reason, owner, evidence and current status. Keep a proposed response, confirmation, hold, decision and actual communication distinguishable. Present access and authority to decide or deliver are separate. A recalculation creates a candidate at most. A lost commitment response requires inquiry about the original action.

For a finite dependency graph allow O(v + e) visits per transition for v applicable keys and e relationships plus the cost of evaluating selected claims. A full reference over r readers and t steps examines r × t cases. On a time, depth, work or size boundary retain the last complete transition, the current partial frontier, rule and evidence versions, dispositions already recorded and unexamined remainder where permitted. On return verify the versions and rights. Resume from a supported boundary without double counting. If coverage was lost, reconstruct from the last established state or limit the answer to supported present readings. A reporting checkpoint conveys no decision authority.

## 4. Distinguishing checks

### LLD-SBX-A01-000060#V01

Use [the complete history](../../../02-What/01-Stratbox/05-Product-and-release-obligations/28-Reviewing-a-sequence-of-corrections.md#2-which-transitions-require-review) through step 12. Expect 11 positive review decisions and 25 negative ones, with R six, N three and F two positive. Under [the eight possible relationships](../../../02-What/01-Stratbox/03-Operation-contracts/35-Checking-the-reach-of-a-revision.md#3-can-the-earlier-test-expose-an-omission) the selected work comprises eight, three and five assessments respectively. Compare each actual pair of reader and step, including the negative cases. A magnitude-only test misses the move from +0.01 to −0.01 at step 7. Both round to magnitude zero. Refresh both input references at step 10 even though their changes offset.

### LLD-SBX-A01-000060#V02

Independently remove each subset of the eight relationships. Through step 12 four choices agree with the reference because June changed only with March. At step 13 June alone moves. R and F need review, N does not. Only the complete choice survives. Repeat after suppressing the record of step 4, then restoring the original amount at step 5. The present value may agree but the intermediate recipient's position is unknown. A complete-history answer must fail.
