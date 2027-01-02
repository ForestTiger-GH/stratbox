# LLD-SBX-A01-001600 · Monthly revisions and a fixed peer

**One revision of the shared close moves the preceding and following flows in opposite directions.** This proposed [revision assessment](../../../02-What/01-Stratbox/01-Statistical-objects/24-Monthly-change-from-cumulative-totals.md#3-what-can-one-correction-do) checks [direction and relative position](../../../03-How/01-Stratbox/04-Integration-and-calculation/31-Comparing-months-from-cumulative-closes.md) with one value per affected occurrence. The fixed peer is a test of comparison, independent of the membership needed for a population rank.

[Direct dependencies](16-Monthly-growth-revisions-dependencies.md#lld-sbx-a01-001600) for this design on the same edition.

**Physical realization**

- Decides [ARC-SBX-A01-000110#M01](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m01) · [R02](#lld-sbx-a01-001600r02). Calculates the actual effects of changed cumulative terms.
- Contributes [ARC-SBX-A01-000040#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000040m04) · [R01](#lld-sbx-a01-001600r01). Recovers prior uses including the two adjacent contributions.
- Contributes [ARC-SBX-A01-000020#M03](../../../04-Architecture/01-Stratbox/05-Repository-architecture/02-Statistical-contracts-and-source-owners.md#arc-sbx-a01-000020m03) · [R04](#lld-sbx-a01-001600r04). Matches the comparative observation and the effective deadline.
- Contributes [ARC-SBX-A01-000110#M04](../../../04-Architecture/01-Stratbox/05-Repository-architecture/03-Methods-models-and-execution.md#arc-sbx-a01-000110m04) · [R04](#lld-sbx-a01-001600r04). Determines exact relative placement against the qualified fixed peer.

## Contents

1. Reopen the affected support.
2. Propagate signed corrections.
3. Test one joint set of possibilities.
4. Compare a fixed peer before rounding.

## 1. Locate affected uses

### LLD-SBX-A01-001600#I01

**FIXED.** The evaluator computes both amounts on each complete admissible basis. The catalogue supplies the affected comparison history. Two uses of one observation cannot take independent corrections.

### LLD-SBX-A01-001600#R01

Resolve the earlier [opening pairs](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r02) including all shared occurrences, actual resets, statuses, controls and version choices. Follow a changed occurrence through [its actual consumers](../05-Selective-recomputation/05-LLD-SBX-A01-000060-Correction-impact.md#lld-sbx-a01-000060r02) including its own cumulative quotations, both neighbouring months, more distant windows and obligations to check a full history. Preserve the old decision, information cutoff and any unresolved reach.

Requalify the new chosen population and dates. Require evidence that a later close still includes the newly selected prefix. Without this, keep both earlier and revised occurrences but hold the affected extraction on the changed basis. A changed reset rebuilds the pairing before calculation. A printed endpoint alone cannot authorize reuse.

## 2. Compare two coherent versions

### LLD-SBX-A01-001600#R02

Within one cycle let A, B and C denote signed corrections to cumulative a, b and c. For earlier monthly amount d and later m the corrections are B − A and C − B. Their difference changes by A + C − 2B. Across a reset use the actual opening terms separately. With an unchanged zero for the new cycle the later flow changes by C. A revision of the old closing b then affects the first flow alone.

On each edition recompute the [actual monthly result](13-LLD-SBX-A01-001590-Adjacent-flows.md#lld-sbx-a01-001590r03). Check both amount domains, denominator and any threshold afresh. A changed base can move the relative result while the later amount stays fixed. A common shift of all three observations of a shared pair cancels in the amounts. It still changes the cited evidence. Never apply the common shift to an established reset zero.

## 3. Establish robust decisions

### LLD-SBX-A01-001600#R03

**BOUNDED_OPEN.** Use a fixed pair of editions or a specified set of joint corrections. For finite alternatives enumerate assignments to unique occurrences, filter by the evidenced joint constraints and bind the same assignment everywhere it is used. Retain the reason for any exclusion. An unresolved factual constraint is no basis to discard an adverse case. If the set is empty report the contradiction.

Evaluate each remaining case in exact units. Keep the signs of m − d, growth eligibility and peer outcomes separately. A conclusion holds across the set only if every admissible case supports it. An undefined denominator defeats an unconditional growth claim. A witnessed disagreement can settle nonuniformity before complete enumeration. It cannot determine final counts. Bound the product of alternatives before expansion, integer lengths and time. On interruption report examined assignments, known witnesses and unresolved extent. Assign no probabilities from case counts.

## 4. Evaluate a fixed comparison

### LLD-SBX-A01-001600#R04

For a fixed qualified peer growth p/q percent with q positive and an eligible positive d, compare 100q(m − d) with pd by exact cross multiplication. Verify common economic support and deadlines. A fixed peer of −5% reduces this test to comparing 20m and 19d. Classify lower, equal and higher separately from the sign of growth. A full rank needs its own peer set, eligibility, ties and uncertainty.

### LLD-SBX-A01-001600#V01

For 100, 140 and 178 the amounts are 40 and 38. Change the middle to 138 on a confirmed coherent basis. The new amounts are 38 and 40. Movement changes from −2 to +2 and growth to 100/19 percent. Change only the original first close to 101 instead. The later amount stays 38 and the earlier becomes 39. The decline of 100/39 percent still beats −5%.

### LLD-SBX-A01-001600#V02

Independently add −1, 0 or 1 to each original close. The following counts are exhaustive over 27 admitted triples.

| Movement | Below −5% | Equal | Above −5% |
| --- | ---: | ---: | ---: |
| Fall | 12 | 3 | 5 |
| Flat | 0 | 0 | 4 |
| Rise | 0 | 0 | 3 |

Restrict the changes to one common shift. Exactly three choices remain and every one ties the peer. Allowing a different middle correction in the second subtraction instead expands the independent example to 81 assignments, 54 of which violate identity.
