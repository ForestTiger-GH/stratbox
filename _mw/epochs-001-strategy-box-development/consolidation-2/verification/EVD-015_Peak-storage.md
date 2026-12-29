# Peak space when a group must finish together

Work 10, analytical comparison for SYN-001 O and H. At `9265709ed4dfd425a74040bbf396aee1b4b9f7d2` bind sources/SRC-003 and 005, IN-0078 350–394 and IN-0077 475–539. Two accounts of a shared proposal distinguish temporary storage from retained inputs, transient readers from owners, and a complete result from a delta. Compare the capacity and withdrawal readings under Science, Engine 03, at DEC-029. Their occupancy and time bounds do not specify a simultaneous storage maximum. This control asks which conditional conclusion is possible before any storage or packaging mechanism is chosen.

## 1. Grounds for a comparison

At S under src/stratbox, core/storage/staged_values.py 53–158 admits a set of references before dropping earlier ownership. Removal waits for the last owner and reader. Growth checks the live total directly. A request over the limit raises a failure rather than waiting on another output. At 190–206 an overwrite can still incur a temporary byte charge. At 230–255 the store reserves growth and defers the benefit of a proposed shrink. If the operation fails after mutation a size observation can reconcile it. Failure to obtain that evidence can prolong the reservation. At 257–287 sealing requires reading the whole content. None of these predicates alone proves durability.

Compare tests/core_target/test_staged_ownership.py 46–111 and test_staged_truncate.py 23–84. They exercise lifetime, an additional reader, an output budget, two 1,024-byte objects under a 1,500-byte ceiling and failure around changes in size. These are authored expectations. For a live object of four with a ceiling of eight a second allocation of five cannot rely on a requested shrink to two. If shrink completes and the space is available to this pool, the same request now fits. The return status of the shrink and the resulting capacity are separately relevant.

## 2. A serial model

Assume every original is present at the start. Read each once in some order. A member must finish contributing b units to a single growing output before a units can be released. The output grows monotonically by exactly b, including any member overhead. A final step adds f more units. A member still required by another reader until after completion contributes zero to a, although its size remains in the initial total. Count only live storage in this pool. Ignore other growth, concurrency, reservations beyond actual occupancy, alignment, retries and failure. Assume independent member costs and that every proposed order is eligible.

At a live level L a member needs L + b and leaves L + b − a. For adjacent members i and j the peak above the entry level is max(bi, bi − ai + bj). Swapping the pair leaves all later entry levels unchanged. An exchange argument gives a minimum peak.

- Put the members with b ≤ a first. Across the two groups the forward peak is at most the larger addition. The reverse order with a growing member first needs at least that much.
- Within the first group sort by increasing b. For bi ≤ bj the forward peak is at most bj. The reverse peak is at least bj.
- Within the growing group sort by decreasing a. For ai ≥ aj the forward second term is at most bj − aj + bi and its first term is smaller than that quantity. Reversal requires at least that amount.

These weak comparisons imply an optimum by adjacent exchanges, possibly shared by several orders. The fixed final addition changes no comparison. Dependence on earlier compression, a mandated order, another reader leaving midway or changing occupancy elsewhere removes this proof. A change of physical order that alters a promised product is outside the admissible comparison even if it would save space.

## 3. Checks against all orders

Take four members A through D with initial sizes and additions (7,3), (4,6), (3,2), (2,5). Start at 16 and add one at the end. On release immediately after each contribution, C A B D requires 18, 18, 17, 18 and finally 17. Starting with any other member exceeds 18. After C only A keeps the peak at 18. After C A, doing D before B would demand 20 at B. With input order A B C D the peak is 19. Among all 24 orders peaks from 18 through 25 occur 1, 3, 3, 4, 5, 3, 3 and 2 times. The final result size of 17 and the initial 16 are both insufficient reservations.

| Remain occupied until final completion | Example minimizing order | Minimum peak | Orders attaining minimum out of 24 |
| --- | --- | ---: | ---: |
| None | C A B D | 18 | 1 |
| A | C B D A | 24 | 5 |
| B | C A D B | 21 | 5 |
| C | A B D C | 20 | 1 |
| D | C A B D | 19 | 3 |
| All | Any | 33 | 24 |

I also enumerated all ordered triples of pairs of sizes from one to four with a binary hold decision per member, f = 1. Across 16³ × 8 = 32,768 inputs I compared the ordering rule with every one of six orders. There were no mismatches in minimum. Maximum less minimum ranged from zero to six with counts 8,312, 6,804, 8,370, 7,302, 1,440, 462 and 78. The exchange argument supports the general result within the model.

At capacity 18 an unsuccessful order can require space released only if the blocked step actually finishes. Waiting on the same group cannot help then. A truly independent reader departing can change this case. Charging all writes, retaining all original members for verification or allowing temporary copies elsewhere changes the resource question. A bound on temporary bytes cannot establish an admissible source, a correct archive, a recovered receipt or end-to-end memory safety. Reopen for changes to order, resource, cost function, sharing, persistence or delivery duties. No program execution or measurement.
