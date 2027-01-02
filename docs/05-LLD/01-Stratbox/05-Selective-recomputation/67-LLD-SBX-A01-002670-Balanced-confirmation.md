# LLD-SBX-A01-002670 · Repeating a selected sign on balanced moves

**Allowing a survivor to replace a selected winner adds exactly 88,008 successes in this control.** This proposed [finite check](../../../02-What/01-Stratbox/03-Operation-contracts/26-Confirming-a-selected-relationship.md#3-how-does-changing-the-winner-affect-the-count) tests [two different repeat conditions](../../../03-How/01-Stratbox/08-Recipient-verification/20-Confirming-a-selected-relationship.md) on the same pair of panels.

[Direct dependencies](68-Balanced-confirmation-dependencies.md#lld-sbx-a01-002670) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000140#M02](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m02) · [R03](#lld-sbx-a01-002670r03). Determines which panel pairs satisfy the actual repeat rule.
- Contributes [ARC-SBX-A01-000140#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m01) · [R01](#lld-sbx-a01-002670r01). Identifies the six paired moves with unchanged role order.
- Contributes [ARC-SBX-A01-000140#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000140m04) · [R02](#lld-sbx-a01-002670r02). Supplies the signed coefficient for every tested match.

## Contents

1. Construct the controlled population.
2. Count the early matches.
3. Count the later successes.
4. Inspect the excess cases.

## 1. Construct the controlled population

### LLD-SBX-A01-002670#I01

**FIXED.** The selection owner checks the declared challenge event against a complete artificial population. All assumptions below define the test. The resulting probabilities describe this control alone. No operational search, prior claim or protected outcome is altered.

### LLD-SBX-A01-002670#R01

Use six ordered moves in each of two independent blocks. In each block fix a target of three rises and three falls. Represent a rise by +1 and a fall by −1. Choose three labelled candidate histories independently and uniformly from all ways to place three rises in six positions. Keep the candidate order fixed across blocks. The two targets may differ provided each is fixed and balanced.

Generate each history once by its ordered triple of distinct rise positions in increasing order. There are 6 × 5 × 4 divided by 3 × 2 × 1, or 20 possibilities. The three roles allow repetitions. Each panel therefore has 8,000 possible assignments. Require full membership and equal weights for this example.

## 2. Count the early matches

### LLD-SBX-A01-002670#R02

All means are zero and each square sum is six. At d mismatched positions the product sum is 6 − 2d. The [linear coefficient](../03-Period-and-unit-rules/141-LLD-SBX-A01-002500-Linear-association.md#lld-sbx-a01-002500r03) is one for exact agreement and minus one for complete reversal. There are two qualifying histories out of 20 for an absolute perfect match, with one for each sign. Record the sign of each earlier match.

For exactly m early matches choose their labels, two qualifying histories per match and any of eighteen remaining histories per other label. The counts for m = 0, 1, 2 and 3 are 5,832, 1,944, 216 and 8. Their sum recovers all 8,000 first panels. At zero matches no winner was selected. Preserve that abstention in the full denominator.

## 3. Count the later successes

### LLD-SBX-A01-002670#R03

When m is positive select the first early match by the fixed order. Only one later history repeats its original sign perfectly for the later target. Both other labels are free, giving 400 later successes per first panel. For any earlier match to survive, subtract the later assignments in which all m fail to repeat their own sign. The result is 8,000 − 19^m × 20^(3 − m).

| Earlier matches | Fixed successes over both panels | Any earlier match survives | Added successes |
| ---: | ---: | ---: | ---: |
| 0 | 0 | 0 | 0 |
| 1 | 777,600 | 777,600 | 0 |
| 2 | 86,400 | 168,480 | 82,080 |
| 3 | 3,200 | 9,128 | 5,928 |

The original event implies survival. Every added success therefore represents failure of the fixed choice. Total fixed successes are 867,200 and any-survivor successes are 955,208 over 64 million ordered panel pairs. Conditional on an original selection use 2,168 × 8,000 as denominator instead. The fixed conditional success probability is exactly 1/20.

### LLD-SBX-A01-002670#R04

**BOUNDED_OPEN.** Count by grouping or enumerate the finite panel pairs. For direct enumeration compare each later sign only with a qualifying earlier match of the same label. Record any impossible case where fixed success fails to imply survival. Match all four rows and the total before accepting the check. A partial traversal must retain its uncovered assignments. A new selection order based on later signs or a new candidate dependence invalidates this control.

## 4. Inspect the excess cases

### LLD-SBX-A01-002670#V01

With two earlier matches each first panel allows 400 fixed and 780 any-survivor successes. The 380 additional assignments consist of 19 failures for the first, one matching pattern for the second and 20 free choices for the remaining label.

### LLD-SBX-A01-002670#V02

An earlier negative match followed by a positive perfect match fails the required sign. Accepting either later sign would double the fixed conditional probability and answer another question. An original nonwinner cannot become an earlier survivor.
