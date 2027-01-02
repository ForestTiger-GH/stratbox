# LLD-SBX-A01-000170 · Pinned selection across engines

**Resolve the edition once and keep the actual observations with the question.** A second engine may use a different local representation. It must still account for every selected role, state and occurrence. A correct sum alone cannot establish equivalence.

The proposed Universe read decision covers [cross-engine access](../../../03-How/01-Stratbox/04-Integration-and-calculation/08-Reading-one-Universe-edition-across-engines.md) and [comparison with a supplied selection](../../../03-How/01-Stratbox/04-Integration-and-calculation/09-Comparing-a-supplied-and-an-integrated-selection.md). It can operate against a retained immutable edition without authority to replace it.

[Direct dependencies](08-Pinned-Universe-selection-dependencies.md#lld-sbx-a01-000170) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000190#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m02) · [R01](#lld-sbx-a01-000170r01). Pins membership and order once, validates returned evidence and decides comparability across readers.
- Contributes [ARC-SBX-A01-000190#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/04-Editions-products-and-adapters.md#arc-sbx-a01-000190m04) · [R04](#lld-sbx-a01-000170r04). Keeps the selected version stable across pages under the declared adapter contract.

## Contents

1. Bind the logical request and choose an eligible reader.
2. Decide which contributions count.
3. Prove continuity through a page or engine change.
4. Challenge the calculation and a narrow projection.

## 1. Bind once

### LLD-SBX-A01-000170#I01

**FIXED.** The Universe owner decides the logical answer. A representation stores data, an engine evaluates a read and a caller decides the use. Preserve the differences between them even if one process performs all three functions. A reader must signal an unsupported use before returning an apparently complete answer.

### LLD-SBX-A01-000170#R01

Resolve a fixed edition or a permitted selection rule once. For a shared designation bind the [actual decision and body](../06-Edition-commit-and-recovery/03-LLD-SBX-A01-000160-Universe-publication.md#lld-sbx-a01-000160r03). For a supplied independent table retain its own qualified identity. Freeze purpose, participant and visibility, as-of event and cutoff, definition versions, expected positions, orientation, multiplicity, ordering, origin and uncertainty terms, predicates, method, unit and precision, required controls, evidence, work limits and allowed effects. Identify exactly which property is requested, such as a transcription, an economic calculation, a fully harmonised fact or a quotation from a particular issue.

Require the [representation](../06-Edition-commit-and-recovery/01-LLD-SBX-A01-000150-Universe-admission.md#lld-sbx-a01-000150r04) to support that property over its whole evidence scope. A temporary alignment can support a bounded comparison. A complete integrated value may lack the exact printed wording. A request to read a retained original still requires evidence of readback. A newly requested latest edition is a separate selection.

**BOUNDED_OPEN.** The caller may require one reader or allow the operator to choose among authorized engines. Before cost comparison require accessible evidence, exact value and state semantics, intermediate width, full coverage, ordering, continuity, controls and applicable resource terms including temporary material, result size and transport. Hold a missing mandatory reader. An alternative needs independent eligibility and permission for any transfer. Re-evaluate the same contract on fallback.

## 2. Establish equivalence

### LLD-SBX-A01-000170#R02

Resolve governing replacement scope, competitors, exclusions and evidence of absence before narrowing to visible records. For a full replacement of X and Y omitting Y, filtering to Y first can restore an obsolete 60. An amendment to X alone may retain 60 under the [inheritance conditions](../01-Issue-and-revision-selection/01-LLD-SBX-A01-000040-Issue-eligibility.md#lld-sbx-a01-000040r03). Capture all material competitors through the required boundary, including later pages. Limit an incomplete search to a narrower supported finding.

Match expected to returned and returned to expected by full typed position, role, occurrence and multiplicity. Include missing, suppressed, disputed, excluded and unsupported states with their actual qualifications. Require labelled evidence for any substitution. A component cannot stand in for a requested total by numerical agreement. Demonstrate [actual interval and time correspondence](03-LLD-SBX-A01-000130-Operand-correspondence.md#lld-sbx-a01-000130r02). A November overlap admits a year-to-date interval. Containment in November excludes it. Full-month identity also excludes a shorter interval. A November flow calculated from cumulative observations additionally requires the October close.

### LLD-SBX-A01-000170#R03

For each retained operand compare meaning, actual date, unit, native precision, conversion and correction basis. Resolve material notes and checks outside the selected rows. A permitted validated finding can supply a control where the contract permits reliance. Record that distinction from repeating the control. Require the exact numerical operation, sign treatment, intermediate range, tie and rounding stage. Check intermediate and individual returned quantities before accepting a combined result. Reject an unsupported non-finite value or unresolved convention. Preserve evidence differences even if two selections support the same calculation.

Return equivalence only for the stated property when every relevant position and control passes. Require the exact issue for a historical citation. A separately admissible quotation can survive an unresolved uniqueness test. Report differences and permitted narrower conclusions. Widen a projection only with a new authorized evidence and cost basis.

## 3. Continue a fixed traversal

### LLD-SBX-A01-000170#R04

Choose one traversal strategy before the first page.

| Required property | Continuation evidence |
| --- | --- |
| Ordered result | Complete order with specified comparison of typed values, missing states and a unique stable occurrence key as final tie breaker. Alternatively retain the exact full sequence fixed for this traversal. |
| Order immaterial | Independent expected multiset of typed identities and multiplicities with a verified consumed submultiset |

Bind the continuation to the actual edition, frozen selection, current visibility requirements, representation guarantees, order or multiset and the last confirmed extent. A cursor local to one engine is only a locator. Validate its binding before reuse. Recheck live authority on every protected page. An incompatible grant requires a separately permitted restart or refusal.

For a total order resume strictly after the last confirmed full key. Verify each returned key against the next expected member. For a retained sequence compare each position directly. For a multiset debit a remaining occurrence only after validating identity, state and evidence. Reject a negative count. On loss during a page keep the previous confirmed boundary and discard provisional debits. A changed page size or reader can continue only with proof that the same remaining selection is obtained. Otherwise restart the affected traversal without appending to the earlier prefix. No arbitrary new offset qualifies.

### LLD-SBX-A01-000170#R05

Close the read only after every required member and control has been reconciled, no unexpected or unresolved material remains for that claim and the reader has established exhaustion. A page limit alone supplies no end proof. Return qualified scope, evidence, actual engine, result, restrictions and any unresolved extent. On interruption preserve only the authorized confirmed part and its terms. A lost session cannot revive its grant.

For n contributions an ordered comparison of two streams uses O(n) visits once both are in a common order. Independent sorting needs O(n log(n + 2)) key comparisons. A retained sequence or multiset requires space proportional to its distinct entries and multiplicities or an equally reliable external reference. Bound pages, evidence work and bytes. A repeated cursor without progress or unprovable coverage terminates the attempt as incomplete. Reopen for changed rules, reader capabilities, grants or order.

## 4. Distinguishing checks

### LLD-SBX-A01-000170#V01

Use monthly totals 10, 12 and 8 million with pairs (6, 4), (7, 5), (3, 5). Replacing February's total by 7 and 5 gives the expected sum of 30 but fails the specified total role. Summing all nine gives 60. Test exact signed division of 5 and −5 by two. Require 2.5 and −2.5 individually. Truncation to 2 and −2 preserves zero and must fail.

### LLD-SBX-A01-000170#V02

Read A and B of four equal displayed values. Switch to an order A, C, B, D. Skipping two entries gives B and D. Reject repeated B and missing C. Retain the proven original order and read C and D to complete the ordered answer. For an unordered request the remaining multiset can accept D then C. Withdraw access before the next page. Neither branch may disclose it merely because the edition remains pinned.
