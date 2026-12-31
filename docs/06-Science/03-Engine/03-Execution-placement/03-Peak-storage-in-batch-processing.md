# Peak storage in batch processing

**A final result of 17 units can require 18, 19 or 33 units of working space.** The answer depends on the order in which the inputs contribute and when their last readers let them go. A count of workers cannot settle this question. All three figures are possible with a single worker.

Consider an execution environment assembling a package from several retained inputs. This article derives a minimum for a serial model and shows when an additional reader, an enforced order or a failed operation defeats the estimate. The same analysis applies to an unattended local run and a hosted one under the same storage assumptions.

## Contents

1. Define the storage pool and the release event.
2. Compare two orders on four inputs.
3. Derive a minimum by exchanging adjacent steps.
4. Account for other readers and finalization.
5. Diagnose a stalled or failed operation.

## 1. Occupied space and releasable space

All inputs are already present in one limited pool. An operation reads one member at a time and appends its contribution to one growing result. A member must finish contributing before its input can be released. The final step adds a fixed amount for the package as a whole.

Let L be the occupied space at the start of a step. The contribution adds b units, including any member overhead. Finishing that step releases a units. Assume b and a are nonnegative, the new output grows monotonically, and no other work changes occupancy.

| Moment | Live space in the pool |
| --- | ---: |
| Entry | L |
| Contribution complete, input still held | L + b |
| After release | L + b − a |

For an input of size seven that another reader needs through finalization, **a is zero**. Its seven units were included at entry and remain occupied. A different input of the same size might release all seven. If the pool holds one physical copy shared by two references, counting the size on release of each reference would give it back twice.

The model counts storage held simultaneously. An overwrite can consume write allowance with no net increase. A verification pass can reread every byte while retaining only a small buffer. A copy sent to another pool can reduce local pressure and increase it elsewhere. Write volume, memory use, transferred bytes and the space considered here need separate measurements.

## 2. Two serial orders

All sizes below use the same unit, for example MiB. The four inputs occupy 16 units in total. Assume immediate release after each contribution for now. A final step adds one unit.

| Member | Input | Contribution | Net change |
| --- | ---: | ---: | ---: |
| A | 7 | 3 | −4 |
| B | 4 | 6 | +2 |
| C | 3 | 2 | −1 |
| D | 2 | 5 | +3 |

The contributions sum to 16. The finished package occupies 17. Compare the input order with an order chosen to reduce the peak.

| Step | First order | Before release | After release | Second order | Before release | After release |
| --- | --- | ---: | ---: | --- | ---: | ---: |
| 1 | A | 19 | 12 | C | 18 | 15 |
| 2 | B | 18 | 14 | A | 18 | 11 |
| 3 | C | 16 | 13 | B | 17 | 13 |
| 4 | D | 18 | 16 | D | 18 | 16 |
| Finish | Add one | 17 | 17 | Add one | 17 | 17 |

With capacity 18 there is exactly **one feasible order**. Only C can start. At 15 only A now fits. If D goes next the live space after its release will be 14, leaving B to ask for 20. So B must go third. A budget of 17 could hold the final package but could never start.

All 24 orders can be checked by selecting each first member in turn, each remaining second and both orders of the last pair. Keep the largest pre-release figure and include finalization.

| Peak | 18 | 19 | 20 | 21 | 22 | 23 | 24 | 25 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Orders | 1 | 3 | 3 | 4 | 5 | 3 | 3 | 2 |

## 3. An order with minimum peak

Suppose any order is permissible and each member's addition and release are fixed independently of its position. Divide the members into two groups.

1. Process members with b ≤ a first, in increasing order of addition b.
2. Process members with b > a next, in decreasing order of release a.

Ties within a group can go either way. This gives an optimum, which other orders can share. Sorting by the largest released input first would start the example with A and miss the feasible order.

**Proof.** For adjacent members i then j the extra space above their common entry level reaches

$$
\max(b_i,\ b_i-a_i+b_j).
$$

Swapping them leaves the level after both steps unchanged. It suffices to show that correcting an adjacent inversion cannot increase the maximum over those two steps.

- When i leaves occupancy unchanged or smaller and j increases it, the displayed maximum is at most the larger of the two additions. Starting with j needs at least that much because its increase is still present when i contributes.
- When both leave occupancy unchanged or smaller and the first addition is the smaller one, the displayed maximum is at most the second addition. Reversing them needs at least that amount immediately.
- When both increase occupancy and i releases at least as much as j, the reversed order needs the addition of i plus the positive net growth of j. That exceeds the first term above and is at least the second term because i releases at least as much.

A succession of adjacent corrections puts any starting sequence into the stated order. Earlier occupancy, later occupancy and the final addition are unaffected at each exchange. The largest value anywhere in the sequence therefore cannot increase.

## 4. A reader outlives the calculation

Keep the initial inputs and package unchanged. Now another operation holds one or more original inputs **until after** the final addition. Count the corresponding releases as zero. Reapplying the rule and checking all 24 orders gives the following results.

| Inputs still held | One optimal order | Minimum peak | Orders attaining it |
| --- | --- | ---: | ---: |
| None | C A B D | 18 | 1 |
| A | C B D A | 24 | 5 |
| B | C A D B | 21 | 5 |
| C | A B D C | 20 | 1 |
| D | C A B D | 19 | 3 |
| All | Any | 33 | 24 |

For A alone the contributions in order C B D A reach 18, 21, 22 and 23 before release. At finalization the seven units of A and the 17 of the package must coexist. This proves 24 is necessary even before looking for a schedule that reaches it. For C alone the same lower bound is 20. With every input held there are no intermediate releases and every order reaches 16 + 17.

If the extra reader leaves midway, its departure can change the best remaining order. If release requires a second verification pass over all originals, the all-held case may be the only admissible one. When a specified package order affects the promised contents, substituting a cheaper physical order may change the result. Including an extra rearrangement step would require accounting for its own space.

## 5. Space after a failed operation

Suppose four units are occupied under a ceiling of eight. A request to shrink the live object to two has been issued. A new allocation needs five. Before release, four plus five exceeds the ceiling. After confirmed shrink and return of the space, two plus five fits. A failed operation can also have changed the size before reporting failure. Without a trusted new measurement, spending the expected saving can overcommit the pool.

Return to the first step of order A B C D under a ceiling of 18. The job needs one more unit to finish A. If the only release that could help is the release of A itself, waiting cannot create progress. An independent reader finishing elsewhere in the pool might release space. Reordering can help only if the work already done and the outcome promised permit it.

The calculation ceases to be a complete bound when there are overlapping writes, temporary copies, variable compression, rounding to allocation units, reserved capacity, retries or competing users. A supposedly small operation can also have a later reader that materializes the entire result in memory. An operator investigating a failure needs the pool, the time of peak occupancy, the holders at that instant and the events able to release space. Final package size alone answers none of those questions.

## Related reading

[Placement and capacity](01-Placement-and-capacity.md) · [Resource occupancy after withdrawal](02-Resource-occupancy-after-withdrawal.md)

[Space for pending replies](08-Space-for-pending-replies.md) examines a choice of order when the contributions are still unknown and later decisions can depend on earlier answers.
