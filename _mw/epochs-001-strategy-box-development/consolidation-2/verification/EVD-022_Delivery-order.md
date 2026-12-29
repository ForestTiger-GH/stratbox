# Which selection can be recovered from all the distinct inputs?

Work 10, analytical comparison for V and O at `500052a7567ff315e5cc126bb0bc746e2f691793` with the IN-0065 use in SRC-068 and SYN-068 §3 in this change. Bind S `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`, SYN-011, SYN-061 §7 and SYN-065 §2. Distinguish the question from narrowing a set of positions. Here keep every distinct input for one position.

## 1. Three different selections

At S under src/stratbox, take one rolling slot and prefix with an original carrier per edition, a common issue comparison key, eligible revisions 1 and 2, no tie in revision or order. The first carrier A returns after B. Compare requests for this same slot.

- core/storage/space/store.py 578–624 and deliveries.py 43–80 in that directory distinguish observations from indexed deliveries. Equivalent observations next to one another may be coalesced. Rebuilds and extractions alone do not supply a new carrier delivery. A later actual carrier delivery can restore A to first preference.
- sdk/space/access.py 210–286 uses delivery precedence before revision and build for an unpinned request in this case. With a snapshot, the eligible set is restricted to its keys and delivery order is not used. If the set contains both, the higher revision B wins. An exact FileRef read bypasses this election. Keep the candidate inventory, integrity, route and all other filters fixed.
- The snapshot in store.py 735–787 is an ordered set by key with metadata. Its serialized order can change its identity. Reversing the same two allowed keys cannot change this particular election. Explicit metadata could record the prior decision. A list of keys alone cannot. A failed verification can prevent selection altogether.

The same current bytes could support a different obligation. A strict pin to B survives the return. A question about the current publisher edition needs a publisher basis. A calendar-partitioned choice across issues can give the issue precedence. Nothing here proves that a specific call path admits every illustrative sequence.

## 2. Compare two orders on the same histories

Model n positive observations from m possible carriers. Every distinct carrier acquires the next revision number at first appearance. Every later appearance of it reuses that revision. One policy takes the last observation. Another takes the largest revision in the set. Assume no missing observation or extra metadata. Even consecutive equivalent observations are counted in the input history. Compressing each consecutive run to one preserves both choices. It need not preserve counts or timing.

For a fixed prefix of n − 1 observations with k distinct carriers, consider appending one more. Any new carrier becomes both choices. Among the k old ones, only the one introduced last gives agreement. The other k − 1 produce disagreement. With an empty prefix every possible first observation agrees.

Let U(t,k) count length t sequences using all of a specified set of k carriers. Direct counting by exclusion gives the sum from j = 0 to k of (−1)^j × C(k,j) × (k − j)^t, with U(0,0) = 1. For histories ending with k distinct carriers the counts are therefore

- disagreement, C(m,k) × (k − 1) × U(n − 1,k)
- agreement, C(m,k) × [U(n − 1,k) + k × U(n − 1,k − 1)].

The two terms for agreement respectively repeat the most recently introduced carrier or introduce a new one. The per-prefix count of disagreeing extensions is k − 1 regardless of prefix length. Dividing by k a second time would undercount.

I enumerated every ordered history with m = 2, 3 and 4 for n from 1 to 8. For each history retain the first occurrence order, remove adjacent repeats in a second pass, compare the last observation with the highest revision and group the winners by ordered list. Both formulas agree for every k from 1 to m. Here are all lengths for three carriers.

| Observations | Agreement | Disagreement |
| ---: | ---: | ---: |
| 1 | 3 | 0 |
| 2 | 9 | 0 |
| 3 | 21 | 6 |
| 4 | 51 | 30 |
| 5 | 129 | 114 |
| 6 | 339 | 390 |
| 7 | 921 | 1,266 |
| 8 | 2,571 | 3,990 |

At six observations there are 90 differences using two carriers and 300 using three. Check directly on five observations. For each of three pairs there are 2^5 − 2 prefixes with both letters. For all three letters there are 3^5 − 3 × 2^5 + 3 = 150 prefixes. The two populations give one and two conflicting extensions per prefix respectively. These are counts of possible histories without a probability model.

## 3. What can another reader prove?

With n known and a list of k distinct keys in order of introduction, n = k fixes the latest observation. If n > k, append repetitions of the last introduced key until one position remains. Any of the k keys can be last. At m = 3 and n = 6 there are three singleton lists, six two-key lists and six three-key lists. Each of the latter twelve admits disagreement even with the same introduction order and total number of observations. If every observation must change the key, that construction may fail. For example two alternating keys with a known first key and length determine the last.

A verified last key with a cut and its eligibility can establish the answer for that cut without reconstructing the order. It may leave a question about an earlier cut open. An ordered change sequence can suffice for head selection by position. Proof of a missed poll, time of receipt or complete publisher population needs its own evidence. Reopen for changes in equivalence, issue authority, delivery or revision order, snapshot metadata, repeated-key eligibility, observation loss or requested use. No runtime, correction or storage policy follows.
