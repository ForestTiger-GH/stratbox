# LLD-SBX-A01-000050 · Succession of accepted calculations

**Find competitors in both directions. Accept a different result only in the forward direction.** In this proposed design two calculations can each replace the same predecessor. Losing confidence in one branch does not give a reader on that branch authority to switch to the other.

Use the [succession conditions](../../../02-What/01-Stratbox/04-Data-identity-and-reuse/35-Replacing-an-accepted-calculation.md#1-what-can-one-calculation-replace) and the [procedure for competing calculations](../../../03-How/01-Stratbox/07-Monitoring-and-recovery/13-Resolving-competing-calculations.md) for one accepted analytical result. The decision concerns the permitted use of a calculation. The publisher's issue sequence and the issue of a revised workbook are separate decisions.

[Direct dependencies](04-Calculation-succession-dependencies.md#lld-sbx-a01-000050) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-000050r02). Resolves standing over the directed history of accepted selections. A read of competing branches cannot issue a replacement.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R04](#lld-sbx-a01-000050r04). Identifies the uses requiring review when standing changes.

## Contents

1. Decide which links belong to the question.
2. Recover the family and establish its direction.
3. Bound uncertainty across missing links.
4. Exercise branching, interrupted and dependent uses.

## 1. Establish relevant replacements

### LLD-SBX-A01-000050#I01

**FIXED.** The catalogue decides current standing for a particular accepted result s, purpose, time and information boundary. Each candidate carries its own immutable acceptance identity, support and current fitness. A directed edge a → b requires competent evidence that b supersedes a for that use. Neither equal digits, execution order nor a publisher's decision alone supplies an edge.

### LLD-SBX-A01-000050#R01

Freeze the inspection scope and rights. Validate the original acceptance, evidence dates and selected issue under the [information boundary](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r02). Compare subject, population, actual measurement period, quantity, unit, scale, definition, method, selection policy and purpose. Require the exact intended question after any authorized lossless conversion. A monthly average and a closing balance belong to different families.

For each proposed edge recover the earlier decision, effective direction and time, applicable authority, simultaneous validity of the grounds for the change and any scope restriction. Follow the proposed successor's positive support dependencies to exhaustion with visited identities. If its justification requires the displaced answer to remain valid, reject the circular justification. A historical quotation alone is not such reliance. Missing proof keeps the link unresolved. A pending action or lost response requires permitted inquiry on the original proposal and predecessor. Do not retry the change based on age.

## 2. Compare a complete history

### LLD-SBX-A01-000050#R02

Build incoming and outgoing lists of established applicable replacements. Start a work list with s. For each new identity inspect both lists. Insert a neighbor once, retaining the actual edge direction. Intersect the use and time restrictions at each link with the fixed question. A partial overlap supports only a newly delimited question. Reconcile this family against an independent population of applicable decisions and the permitted inspection boundary. Treat unbounded omissions under R03.

Count incoming links within the recovered family. Repeatedly remove vertices with no remaining incoming links and subtract their outgoing contributions. If any survive, hold the affected ordering for a cycle. Preserve the original adjacency for deciding endpoints. A terminal result has no applicable outgoing change. Classify each terminal as fit, proven unsuitable or unresolved for **present** use. An inaccessible record cannot be classified as unsuitable just because it is inaccessible.

| Condition in order | Answer |
| --- | --- |
| At least two confirmed fit ends | Competing outcomes, subject to allowed disclosure |
| Fewer than two fit and any unresolved end | Unique outcome unproved |
| All ends known unsuitable | No supported replacement |
| Exactly one fit end, equal to s | Selected result remains fit |
| Exactly one different fit end | Follow only forward links from s. Accept that end if reached. Otherwise report no established successor for this selection. |

A nonempty finite acyclic family always has an end. A reported family without one signals a failed premise. For v results and e edges the family, cycle and direction passes take O(v + e) time and space with adjacency lists, apart from edge qualification and evidence retrieval. Marking a result visited never discards another incoming justification.

## 3. Bound missing evidence

### LLD-SBX-A01-000050#R03

For unresolved links or fitness, obtain an independently bounded list of alternatives, compatibility constraints and exclusions. Explicitly include a possible missing predecessor. Without a defensible bound return only what is established and hold a general claim. For each admissible completion run R02 **from the selected result again**. An edge can bring a new competitor into the family or remove a former terminal. An admissible inconsistent order blocks an affirmative finding. If no completion satisfies the established evidence, return conflicting premises.

**BOUNDED_OPEN.** The reviewer may enumerate completions or supply an equivalent proof that all yield the same answer and, for a replacement, the same accepted identity. A single supported counterexample is enough to defeat uniqueness. With k independent undecided links and f unknown binary fitness choices the direct search has at most 2^(k + f) assignments before constraints. Cap assignments, evidence work and time under the declared allowance. On exhaustion or interruption keep the inspected scope and unresolved questions without claiming agreement. A permitted restart must bind the same evidence, assumptions and rights again. Never expose a protected competitor through a count or reason.

### LLD-SBX-A01-000050#R04

Return the selected identity, eligible history, direction proof or obstacle, supporting terms and dependent claims due for review within scope. The result changes no accepted record. Recheck a changed authority or decision history before acting. A worksheet based on 100 plus 10 remains a worksheet showing 110. A supported successor of 105 can justify considering 115. A new calculation, acceptance and release each require separate evidence.

## 4. Distinguishing checks

### LLD-SBX-A01-000050#V01

Let A = 100, B = 105 and C = 103, with A → B and A → C. With B and C both fit, either reader faces competition. With B fit and C known stale, B can answer a reader of A. A reader of C cannot reach B. Add C → B and B becomes available to both. Add B → A as well and the order fails. Instead start again and replace B by fit D while C stays fit. A reader of B must discover C via the incoming edge from A.

### LLD-SBX-A01-000050#V02

Keep A → B. Make A → C and C → B optional, in that order. Take B and C fit when terminal. From A the two-bit assignments 00, 01 and 11 support B. Assignment 10 gives a dispute. Testing only the smallest and largest histories misses it. Restrict the evidence to C → B established and leave A → C uncertain. Both remaining histories support B. Preserve that unresolved link in the account.
