# LLD-SBX-A01-002470 · Economic lag and actual information lead

**A January observation published after February's result may be a useful retrospective companion.** This proposed [lead decision](../../../02-What/01-Stratbox/01-Statistical-objects/48-Lead-lag-and-release-time.md#1-what-does-the-sign-of-a-lag-mean) checks [which information was actually usable](../../../03-How/01-Stratbox/04-Integration-and-calculation/49-Checking-lags-against-release-time.md) before describing a lead.

[Direct dependencies](136-Effective-lead-dependencies.md#lld-sbx-a01-002470) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R03](#lld-sbx-a01-002470r03). Decides which pairs support the stated timing and comparison.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R01](#lld-sbx-a01-002470r01). Establishes correspondence of the real periods in each direction.
- Contributes [ARC-SBX-A01-000040#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m02) · [R02](#lld-sbx-a01-002470r02). Supplies the edition available at each decision instant.

## Contents

1. Specify a signed shift.
2. Resolve when the inputs could be used.
3. Distinguish common targets from information leads.
4. Reverse the argument.

## 1. Specify a signed shift

### LLD-SBX-A01-002470#I01

**FIXED.** The pair owner decides time alignment and availability at the stated origin. A lag describes economic positions. Its sign supplies no evidence about the sign of a coefficient, the time the result was known or a causal direction.

### LLD-SBX-A01-002470#R01

Bind candidate X, target Y, frequency and calendar, integer lag k, intended direction, transformation, effective periods, decision instant per target, target release or other protected event and the strictness of both time comparisons. Use an ordinal on the agreed [period sequence](03-LLD-SBX-A01-001540-Comparison-bounds.md#lld-sbx-a01-001540r02). For Y at t take X at t − k. Positive k places X earlier. Retain the actual period bounds. For sessions count the stated scheduled sessions. A duration in days and a specified number of sessions are different rules.

To exchange the two series while preserving the original pairs, exchange the positions and use −k with the corresponding translated bounds. Check both resulting lists of actual positions including exclusions. Reapplying the original positive k or the same unshifted target limits may select a different population.

## 2. Resolve when the inputs could be used

### LLD-SBX-A01-002470#R02

For each input separately recover first applicable publication, eligible edition, actual access, transformation readiness, selection and fit decisions, current right to inspect the evidence and any other required availability event. Trace through controls, imputations and estimates to the actual dependency history. With exact instants and all conditions required, the latest necessary readiness controls. A deadline also needs evidence of the result's own timely completion if claiming an actual decision.

With intervals of possible times prove the bound for all allowed orders. For a strict lead the latest possible readiness before the earliest possible event suffices. Prove an opposite order before declaring it late. Otherwise retain unresolved ordering and any more precise joint evidence. Equal printed dates do not settle an intraday order. An announced schedule alone cannot prove availability.

## 3. Distinguish common targets from information leads

### LLD-SBX-A01-002470#R03

For a historical predictive claim compare inputs and protected choices with the decision cutoff, then the required decision with the specified target event. The eventual outcome may be read later for evaluation. Exclude its later values from prediction inputs. Keep the affected pair eligible for a separately commissioned retrospective comparison if it satisfies that comparison's scope. A lag of zero can meet the information test when X is released earlier in the period.

For a finite lag family construct all intended supports on the same target clock, then use [the common target intersection](133-LLD-SBX-A01-002460-Paired-support.md#lld-sbx-a01-002460r03) for like-for-like contrasts. Preserve each full range, excluded target, transformed predecessor and information decision. A largest coefficient among them is a selection even when the candidate lags were all declared in advance.

### LLD-SBX-A01-002470#R04

**BOUNDED_OPEN.** The analyst fixes one offset or a finite family and the intended claim before scoring. Bound expansion by target and offset counts plus actual history. A late release, revision or change in ordering reopens all affected origins. Failure to establish the historical lead cannot be cured by running the same calculation today. A direct timing answer does not start a search.

## 4. Reverse the argument

### LLD-SBX-A01-002470#V01

January X and February Y give k = 1. X released on 20 March cannot support a decision before Y's 5 March release. Both may be read on 21 March. Reversing the same recorded pair gives k = −1. A coefficient of −0.8 keeps its negative sign on that exact reversal.

### LLD-SBX-A01-002470#V02

On periods 1–144 and offsets 0–6 the first common target is 7. Targets 7–96 contribute 90 points to each complete arm and 103–144 contribute 42. A missing candidate at 100 affects second-block targets 103–106 across lags three through six. Holding the target-only data complete, common second-block support falls to 38.
