# LLD-SBX-A01-000040 · Selecting an issue at an information boundary

**Choose the evidence event first, then the eligible issue.** A March reading discovered in August can belong to a March series without having been usable for a July forecast. This proposed catalogue decision answers [one information question](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md#3-what-could-have-been-known) at a time under the [issue selection procedure](../../../03-How/01-Stratbox/01-Discovery-and-preparation/15-Selecting-an-issue-at-a-cutoff.md).

The caller supplies the requested use and scope. The catalogue determines how far the evidence supports an issue choice. An analyst can retain a narrower historical reading even when no current winner can be proved.

[Direct dependencies](02-Issue-eligibility-dependencies.md#lld-sbx-a01-000040) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R04](#lld-sbx-a01-000040r04). Selects an eligible edition under the requested information rule, including unresolved competitors and earlier saved evidence.
- Contributes [ARC-SBX-A01-000040#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m01) · [R01](#lld-sbx-a01-000040r01). Fixes the occurrence and publisher independently of subsequent availability.

## Contents

1. Bind source occurrences to the event being tested.
2. Apply time, entitlement and coverage gates.
3. Reconstruct replacements and limited changes.
4. Choose the supported result and test for a race.

## 1. Bind the question

### LLD-SBX-A01-000040#I01

**FIXED.** The publisher and issue catalogue owns the supported selection. Only a competent issuer can establish a publisher transition. A retrieval establishes an encounter. Only a separate decision record can establish actual use. Preserve all three even when one time and one file happen to describe them.

### LLD-SBX-A01-000040#R01

Freeze the [source occurrence](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/04-Issue-selection-and-historical-use.md#1-which-issue-was-selected) by publisher and capacity, family, issue, release stage, revision, material identity, part, observation and supporting passage. Keep encounters distinct by observing party, channel, attempted interval, outcome and retained evidence. Multiple encodings count as alternatives only with demonstrated equivalence for this use. A set of required companions is complete only if the expected membership is independently known and every required part is qualified on the same release basis.

The request fixes a population, relevant positions, event kind, channel, participant or audience, cutoff and equality rule, time basis, freshness, selection policy and required evidence. Preserve actual measurement interval, native date, comparison boundary and displayed period individually. The latter three cannot replace the first. Hold a missing comparison rule. An issue request can refer to an exact revision even if its display label is shared.

## 2. Establish the eligible set

### LLD-SBX-A01-000040#R02

Check present permission to inspect and return the evidence. A permitted historical judgment additionally requires historical eligibility. Evaluate every input and required mapping, control or method under the selected event kind.

| Event | Positive evidence |
| --- | --- |
| Public | Demonstrated publication on the named channel |
| Accessible | Applicable entitlement and demonstrated availability to this participant |
| Observed | Attributable encounter with the identified content |
| Usable | Permitted evidence and completed qualification for the requested purpose |
| Used | Actual decision binding these inputs |

Convert the supported event times to a set of possible instants on the declared time basis. Use an exact instant when known. A day without a time spans local midnight inclusive to the next local midnight exclusive. Preserve ambiguity in zone conversion and distinguish event time from the later recording of evidence. A missing time is unresolved. For an inclusive boundary c the timely set is t ≤ c. For an exclusive one use t < c. Intersect with the declared freshness interval if applicable.

- A nonempty possibility set wholly inside the timely set passes.
- A nonempty set disjoint from it fails.
- Partial overlap leaves eligibility unresolved. Empty inconsistent evidence requires reconciliation.

Apply all prerequisites, using a known disqualification before uncertainty. A later source can prove that an earlier event occurred. A later correction is itself a separate event. For actual use require a direct association with the decision. Eligibility alone cannot produce that association.

## 3. Apply the issuer order

### LLD-SBX-A01-000040#R03

For each [governing transition](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/31-Replacements-amendments-and-returns.md#1-what-does-the-new-material-replace) bind operation, authority, effective scope, period, stage, predecessor, ordering proof and affected fields. Reject a cycle as an inconsistent order for the affected use. Process verified predecessors before successors. Unordered operations may commute only where their affected fields, inherited values and qualification controls are independent. If two orders could produce different supported readings, preserve that uncertainty. Never break a tie by receipt time.

| Operation | State for the next selection |
| --- | --- |
| Full replacement | Use its established population and coverage. Absence of a member requires successful inspection and interpretation of all relevant parts. A missing sheet cannot demonstrate absence. |
| Amendment | Require the named base. Apply authorized field replacements and explicit removals. Inherit other fields only under an effective inheritance rule. Preserve the source of each retained field. |
| Withdrawal | Suspend current reliance on the affected scope at the effective boundary. Keep earlier historical evidence according to its rights. Failed retrieval has no such effect. |
| Reinstatement | Require a new competent decision establishing restored standing. Retain every intervening transition and resulting use. |

Check content compatibility separately. Authority to retain June after a March amendment leaves the new earlier-subtotal assertion to the [quarter input decision](../03-Period-and-unit-rules/01-LLD-SBX-A01-000010-Quarterly-increment.md#lld-sbx-a01-000010r01). No inference about the amended prefix follows from the continued presence of June.

## 4. Return only established standing

### LLD-SBX-A01-000040#R04

**BOUNDED_OPEN.** The caller chooses a named release, the last eligible one under a specified precedence rule, or a historical reconstruction. For a named selection test that exact release. For a latest claim, eliminate ineligible candidates and those demonstrably dominated by eligible ones within the specified scope. Require one surviving eligible identity or proven equivalent representation, no unresolved rival able to change the decision, and evidence covering the population. Otherwise identify the permitted alternatives, uncovered scope and missing proof. Restrict any narrower affirmative reading to the specific material established.

For a historical reconstruction preserve the applicable issuer state at the information boundary and distinguish later proof from later content. Freeze the selected input set, question, qualification, excluded rivals and reasons, controls and observed governing revision. Validate that revision again before answering a current question. If displaced, return a changed-premise result requiring renewed selection. An explicitly fixed earlier request stays fixed. Do not retry indefinitely during continuous changes. On interruption discard the unfinished choice. No local decision writes a corrected edition.

A predecessor traversal over v transitions and e dependencies uses O(v + e) visits with indexed adjacency and a remaining-predecessor counter. An explicit comparison of n eligible candidates uses at most n(n − 1) directed tests plus the cost of checking supporting material. Stop at the agreed bound on work and evidence inspection. Incomplete coverage permits no unqualified latest claim. Reopen for changed coverage, order, channel rights or timing evidence.

### LLD-SBX-A01-000040#V01

Take C = 60. An issue that omits C can establish absence under a fully interpreted replacement or retain 60 under a proven A-only amendment. Remove the inheritance rule. The current value becomes unresolved. Replay P at 09:00, Q at noon and P at 17:00. Three appearances survive. No reinstatement follows without a competent transition.

### LLD-SBX-A01-000040#V02

For a noon cutoff test exact noon, a day-only event and a first encounter at 13:00. With inclusion expect timely, unresolved and late for the encounter question. With exclusion the first becomes late. Supply direct evidence of publication at 10:00. This can change the answer about publication while leaving the observed event late. Withdraw today's inspection right. A historical entitlement cannot release the old evidence now.
