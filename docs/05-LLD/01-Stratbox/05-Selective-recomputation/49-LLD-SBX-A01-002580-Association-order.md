# LLD-SBX-A01-002580 · Ordering competing associations

**Two observations at −0.72 and +0.72 tie under an absolute comparison.** This proposed [selection decision](../../../02-What/01-Stratbox/03-Operation-contracts/25-Searching-for-related-indicators.md#3-which-result-may-rank-first) orders [eligible alternatives](../../../03-How/01-Stratbox/01-Discovery-and-preparation/33-Searching-for-related-indicators.md) without losing the sign, sample or extent of the competition.

[Direct dependencies](50-Association-order-dependencies.md#lld-sbx-a01-002580) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02) · [R03](#lld-sbx-a01-002580r03). Establishes the supported leading set and any representative choice.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R01](#lld-sbx-a01-002580r01). Provides the eligible comparison support and omitted positions.
- Contributes [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002580r02). Supplies the signed coefficient and its precision for ordering.

## Contents

1. Apply qualification before ordering.
2. Recover the best supported value.
3. Report the tie and its cost in evidence.
4. Change the criterion.

## 1. Apply qualification before ordering

### LLD-SBX-A01-002580#I01

**FIXED.** The selection owner ranks only the declared competitors on their agreed measurement basis. A preferred representative of a tie does not acquire a unique statistical lead. No score inherits priority from an earlier display position.

### LLD-SBX-A01-002580#R01

Take the fixed [choice and comparison rules](47-LLD-SBX-A01-002570-Search-positions.md#lld-sbx-a01-002570r01). Require actual comparable sample, information cutoff, precision, coverage, minimum count and any declared variation, freshness, economic or review conditions. For a common-support comparison retain the [actual intersection](../03-Period-and-unit-rules/133-LLD-SBX-A01-002460-Paired-support.md#lld-sbx-a01-002460r03) before evaluating any score. If another required competitor can alter that intersection, earlier scores remain provisional for the family.

Apply the specified materiality rule and sign convention. Resolve stability or incremental information on evidence for those separate criteria. If such a prerequisite is missing, keep the position unassessed. A high absolute value cannot stand in for that missing premise. Never combine popularity, shared construction and statistical significance as substitutes for the commissioned ordering.

## 2. Recover the best supported value

### LLD-SBX-A01-002580#R02

For an exploratory absolute order compare the [exact magnitudes](../03-Period-and-unit-rules/145-LLD-SBX-A01-002520-Correlation-precision.md#lld-sbx-a01-002520r01) of the supported coefficients. Keep sign, method, period and actual pair set with each result. A directional order uses its own specified orientation. For a rule requiring the same nonzero direction in two blocks, test both signs first and then take the lesser of their two magnitudes. Both blocks participate in selection.

On exact scores scan the eligible positions. A strictly larger score replaces the current leading set. Equality adds the position to it. A smaller score cannot remove a leader. For an ordered list group all exact ties before applying any representative preference. The statistical position is one plus the number strictly ahead. Preserve the denominator and the scope supplying it.

## 3. Report the tie and its cost in evidence

### LLD-SBX-A01-002580#R03

For uncertain scores compare only defensible joint possibilities. A candidate is a certain leader if no competitor can exceed it on any admissible assignment in which the full comparison is defined and eligibility is settled for the claim. A unique lead additionally requires exclusion of every tie and unresolved rival. Where membership can change, include that possibility too. Retain the range of possible leaders or report an unresolved order.

**BOUNDED_OPEN.** If the reader needs one illustration, choose among established ties by the prior secondary order. For example, prefer a larger number of originally supported positions beyond the common sample, then the first persistent identifier in a fixed canonical order. Label the tie, the basis for this choice and the other permitted leaders. A page limit cannot silently turn a tie into a unique result.

### LLD-SBX-A01-002580#R04

Bound comparisons, saved tie sets and feasible orderings. With exact fixed scores a leading set takes one pass plus retention of every current tie. A single representative without equality accounting cannot support uniqueness. On interruption restrict the result to the assessed extent unless the outstanding alternatives are covered by a proof. Preserve every later block already used in scoring as consumed evidence.

## 4. Change the criterion

### LLD-SBX-A01-002580#V01

For values −0.72, +0.72, +0.68 on identical dates, the first two lead jointly on absolute value. If their original supported counts are 60 and 64, the second is the example under the coverage preference. The third is behind two competitors.

### LLD-SBX-A01-002580#V02

Scores (+0.90, +0.30) and (−0.65, −0.62) give the second candidate priority on the smaller same-sign magnitude. Choosing on the first block alone favours the first. The second block cannot then be described as fresh confirmation of the two-block winner.
