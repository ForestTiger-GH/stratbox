# LLD-SBX-A01-002400 · Components and missing counterparts

**Knowing the balance movement can identify a combination of missing movements.** This proposed [component inquiry](../../../02-What/01-Stratbox/01-Statistical-objects/44-Economic-links-between-indicators.md#2-which-figure-helps-explain-it) follows the [documented account](../../../03-How/01-Stratbox/01-Discovery-and-preparation/32-Finding-an-economic-connection.md) in either direction. A constraint survives even where no individual amount can be recovered.

[Direct dependencies](122-Counterpart-roles-dependencies.md#lld-sbx-a01-002400) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M05](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m05) · [R03](#lld-sbx-a01-002400r03). Identifies the constraint supported by the known roles and remaining amounts.
- Contributes [ARC-SBX-A01-000120#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000120m01) · [R01](#lld-sbx-a01-002400r01). Supplies each operand occurrence in a personal definition.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R02](#lld-sbx-a01-002400r02). Qualifies the measurement correspondence of the known roles.
- Contributes [ARC-SBX-A01-000110#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m03) · [R02](#lld-sbx-a01-002400r02). Establishes the complete or partial component account.
- Contributes [ARC-SBX-A01-000420#M02](../../../04-Architecture/03-Engine/05-Host-layout/01-Application-entry-and-continuity.md#arc-sbx-a01-000420m02) · [R03](#lld-sbx-a01-002400r03). Limits a returned application explanation by what the constraint reveals.

## Contents

1. Locate actual roles.
2. Resolve the identity.
3. Recover the counterpart and its uses.
4. Distinguish a missing term from zero.

## 1. Locate actual roles

### LLD-SBX-A01-002400#I01

**FIXED.** The connection owner reports the part, weight, operand or counterpart supported at an actual position. The definition owner establishes the expression and the source owner establishes the account. A reverse lookup may identify a use without calculating it.

### LLD-SBX-A01-002400#R01

Take the [resolved quantity](119-LLD-SBX-A01-002390-Equivalent-quantities.md#lld-sbx-a01-002390r01), direction of inquiry, period, allowed inventory and definitions, account convention and desired effect. For each admitted computation identify its edition, output position and the ordered occurrences of each input with role, transformation, coefficient if any, effective period, polarity and population. Resolve personal names against the selected edition before following them.

For a component query select the occurrences belonging to the chosen output. For a uses query look for every eligible occurrence resolving to that input, including a lagged use at a later result date. Retain repeated roles even if one read serves all of them. A cached reverse index needs the same definition and exposure scope as its forward entries.

## 2. Resolve the identity

### LLD-SBX-A01-002400#R02

Classify the proposed relation before arithmetic. A definition establishes generation from operands. A reported total with a declared exhaustive disjoint population permits a partition check. An incomplete list supports identified roles and an unassigned part only within the stated identity. A statistical estimate needs its estimator and scope. None of the latter three proves an exact formula solely by matching a few results.

Bind signs, units, timing and measurement precision throughout. For a declared additive identity take the independent full amount less the signed known terms under the [account check](65-LLD-SBX-A01-001850-Amount-reconciliation.md#lld-sbx-a01-001850r03). A conflict with the asserted conditions remains a conflict. For a ratio, recover an unknown by inversion only when the original domain, scale, remaining terms and uniqueness are established. A displayed zero ratio gives no automatic divisor.

## 3. Recover the counterpart and its uses

### LLD-SBX-A01-002400#R03

For a balance use the [movement convention](81-LLD-SBX-A01-001930-Stock-flow-evidence.md#lld-sbx-a01-001930r02). Aggregate only the known signed terms, then state the relation on all unknowns. For one remaining term with nonzero exact coefficient divide the remaining amount by that coefficient and check domain and evidence. For several terms return the joint constraint and any separately proved bounds. A unique amount inferred conditionally stays identified as derived. Do not select one feasible decomposition by convenience.

To propose an alternative explanation include its missing evidence. If a necessary term is restricted, apply the same disclosure decision to the derived constraint. Omission of the term's name can still reveal its value.

### LLD-SBX-A01-002400#R04

**BOUNDED_OPEN.** Traverse a declared depth or the full finite applicable closure. Preserve occurrence edges even when revisiting an already expanded definition. Use [active path checks](../04-Plan-and-value-lifetime/31-LLD-SBX-A01-002020-Reference-order.md#lld-sbx-a01-002020r02) on formula dependencies. A supported inverse link is no instruction to evaluate a cycle. Bound edges, distinct nodes, expanded periods and retained explanations. On interruption return the verified uses within their actual extent and keep completeness open. Reject a mixed revision if a definition changes during traversal.

## 4. Distinguish a missing term from zero

### LLD-SBX-A01-002400#V01

With opening loans 100, new lending 20 and close 95 suppose repayment R and other net additions H are the only unobserved roles. Then R − H = 25. Both (25, 0) and (30, 5) satisfy it. Establish H = 0 separately before returning 25 as the unique derived repayment.

### LLD-SBX-A01-002400#V02

If March appears as a current numerator and as April's previous base, its correction reaches both outputs. A reverse index keyed only by output month misses one. A component used twice with opposite signs still has two uses even where its net contribution is zero.
