# LLD-SBX-A01-002510 · Ranks on the surviving pairs

**Ties share the positions they occupy in the used sample.** This proposed [rank decision](../../../02-What/01-Stratbox/01-Statistical-objects/46-Correlation-of-levels-changes-and-ranks.md#3-how-does-ranking-change-the-question) computes [Spearman correlation](../../../03-How/01-Stratbox/04-Integration-and-calculation/47-Calculating-linear-and-rank-correlations.md) after resolving exclusions. A peer's competition rank cannot supply this ordering.

[Direct dependencies](144-Rank-association-dependencies.md#lld-sbx-a01-002510) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002510r02). Determines tie groups and the rank of every surviving occurrence.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R01](#lld-sbx-a01-002510r01). Supplies exact identities and the common mask before either ordering.

## Contents

1. Identify equality for ranking.
2. Assign both sets of ranks.
3. Rejoin and calculate.
4. Remove a member of a tie.

## 1. Identify equality for ranking

### LLD-SBX-A01-002510#I01

**FIXED.** The coefficient owner builds one ranking per variable on exactly the same qualified pairs. The identity used to rejoin the ranks is the original pair occurrence. Each member of a tie receives the same rank regardless of storage order.

### LLD-SBX-A01-002510#R01

Take the [committed comparison scope](139-LLD-SBX-A01-002490-Association-request.md#lld-sbx-a01-002490r03) with n actual pairs. Complete eligibility checks and exclusions on both sides first. Distinguish a coefficient on the reported values from an assertion about the ordering of unrounded values. For exact rational values compare by signed cross multiplication on positive denominators. A display tie, storage position or arbitrary tolerance cannot establish equality.

Where precision leaves several possible orders, retain the alternatives and treat each tie configuration consistently with the joint evidence. Supply an exact rank claim only if the result is established across the admissible configurations. A deliberate grouping into measurement bands is a separate declared transformation.

## 2. Assign both sets of ranks

### LLD-SBX-A01-002510#R02

For each side sort the included occurrences by ascending value. Equal values occupy consecutive one-based positions i to j. Give every member doubled rank i + j. Skip to j + 1 and continue until the last occupied position n. A singleton gets 2i. Check that the doubled ranks sum to n(n + 1) and that each occurrence appears exactly once on that side. The sum follows because every block shares twice the arithmetic mean of its occupied positions.

For a new sample repeat both rankings, including when a point is missing only from the opposite series. Distinguish removal of a tie member from removal of an entire block. A retained rank on the larger population is a different variable.

## 3. Rejoin and calculate

### LLD-SBX-A01-002510#R03

Join the two doubled ranks on exact pair identity. Require a bijection against the included roster before summing products. Apply [the centred linear calculation](141-LLD-SBX-A01-002500-Linear-association.md#lld-sbx-a01-002500r02) to those paired ranks. The positive factor two cancels. Return the unitless coefficient with tie blocks and support. An all-tied side has no variation. Keep a required linear comparator on the same positions, including where the linear and rank findings differ.

If one series increases strictly with the other without ties, their ranks coincide and the coefficient is one for n at least two. This result imposes no straight-line relation on the levels. Do not use the untied shortcut based on squared rank differences when ties exist.

### LLD-SBX-A01-002510#R04

**BOUNDED_OPEN.** Use an ordered traversal or equivalent grouped counts with original occurrence recovery. Two ordinary sorts take order n log(n + 1) comparisons. Bound retained keys, precision, feasible tie orders and temporary storage. If one sort stops, the other completed ordering cannot stand for a correlation. Resume under the identical sample or rank both anew. A change to a tie or exclusion can affect positions outside the changed block.

## 4. Remove a member of a tie

### LLD-SBX-A01-002510#V01

For values (8, 8, 12, 14), doubled ranks are (3, 3, 6, 8). Remove the second pair because its partner is unavailable. The surviving doubled ranks become (2, 4, 6). Reusing (3, 6, 8) against (2, 4, 6) gives a coefficient below one where a fresh ranking gives one.

### LLD-SBX-A01-002510#V02

For (1, 2, 3) and (1, 4, 9) rank correlation is one. The centred level sums are 2, 98/3 and 8, giving a linear coefficient 8/√(196/3), below one. Sorting a descending second variable independently and discarding the pair keys would fabricate agreement.
