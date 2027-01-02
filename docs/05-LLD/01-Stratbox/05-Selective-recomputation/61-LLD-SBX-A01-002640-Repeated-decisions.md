# LLD-SBX-A01-002640 · Several claims and repeated opportunities

**A monthly error probability does not determine the risk of a false statement during a year.** This proposed [family decision](../../../02-What/01-Stratbox/01-Statistical-objects/49-Uncertainty-after-a-search.md#4-what-changes-under-repeated-review) keeps the [error criterion and repetition rule](../../../03-How/01-Stratbox/08-Recipient-verification/19-Checking-uncertainty-after-a-search.md) with every assessment.

[Direct dependencies](62-Repeated-decisions-dependencies.md#lld-sbx-a01-002640) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M06](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m06) · [R02](#lld-sbx-a01-002640r02). Decides which family error claim is justified by the procedure and its assumptions.
- Contributes [ARC-SBX-A01-000140#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02) · [R01](#lld-sbx-a01-002640r01). Supplies the selection history and influential earlier opportunities.

## Contents

1. Identify the set of decisions.
2. Choose the error criterion.
3. Accumulate opportunities over time.
4. Compare three dependence patterns.

## 1. Identify the set of decisions

### LLD-SBX-A01-002640#I01

**FIXED.** The uncertainty owner qualifies the guarantee for its declared family, assumptions and procedure. A reader can inspect the probability of at least one error separately from the expected proportion of false discoveries. Neither quantity automatically applies to one chosen name.

### LLD-SBX-A01-002640#R01

Specify the reporting horizon, claims, nulls, admissible look times, effective family at each look, denominator, eligibility conditions, changes to the selection algorithm, dependence assumptions and desired protection level. Retain all opportunities to announce an event including suppressed or abandoned looks that could have changed the decision. Repeating an exact calculation for the same irrevocable decision creates work. Changing a rule after inspection creates another inferential opportunity.

Require valid input probabilities for the individual questions actually tested, respecting prior selection and the conditional information assumed by the procedure. A valid test of a global absence alone cannot supply an individual probability per selected peer.

## 2. Choose the error criterion

### LLD-SBX-A01-002640#R02

In a given realization let R count declared discoveries and V the false ones. If R is positive the false share is V/R. Otherwise define it as zero. The expected share concerns the full decision procedure. The event V ≥ 1 uses a different summary. For a finite justified model weight the share and the event indicator separately over complete outcomes. Do not divide their expected counts to obtain the expected share.

For one explicit conservative procedure take a fixed list of m hypotheses with m positive and valid individual upper-tail probabilities. Set nonnegative fixed allowances αᵢ with sum at most α. Reject at position i only when its input probability is at most αᵢ. For every true null the rejection probability is at most its allowance. Summing over the true nulls bounds the probability of any false rejection by α regardless of dependence. Since the false share never exceeds the indicator of any false rejection, that also bounds its expectation. This procedure can sacrifice power. A different procedure needs its own justification.

## 3. Accumulate opportunities over time

### LLD-SBX-A01-002640#R03

For a repeated family specify whether the bound is per look or over all looks. Use the actual joint model for a combined probability. For independent events of probabilities pᵢ the probability of at least one is 1 − ∏(1 − pᵢ). With marginal probabilities alone retain lower bound max pᵢ and upper bound min(1, sum pᵢ). A change in the family or a choice to stop after success requires coverage by the specified rule.

For adaptive allocation require conditions supporting each error bound given its actual decision history and a bound on total allowances over every allowed path. Otherwise leave the combined guarantee unestablished. A fresh calendar month alone cannot erase the earlier inspections.

### LLD-SBX-A01-002640#R04

**BOUNDED_OPEN.** Use a fixed family or a justified sequential rule. Retain actual looks, allowances consumed, unreviewed changes and the decision still open. Bound the look count, family expansion and evidence. A failed look remains in the history. On loss of the earlier accounting do not restart with the entire allowance. Reassess the scope before extending any statement.

## 4. Compare three dependence patterns

### LLD-SBX-A01-002640#V01

With equal probability report one false discovery alone or nine correct discoveries. The expected false share is one half. The ratio of expected counts is one tenth. A third outcome of no discoveries would contribute zero to the share and to the error indicator.

### LLD-SBX-A01-002640#V02

For twelve events with marginal probability 0.05, identical events give 0.05, independence gives 1 − 0.95¹² or about 0.45964, and disjoint events give 0.60. All three are compatible with the specified marginals.
