# Comparing orders of observation and change

Producer checks for Work 10 on the change of authority, effective instruction and edition. Start with the controls in SYN-017 §§1–2 and SYN-018 §§2–3. The models below add exact assumptions under which the order of observation changes the answer. They describe allowable histories. Frequencies of events in an installation are unknown.

## 1. Can the reader obtain a combination that was never present?

Let k fixed roles each have two distinct, complete members. One writer replaces the roles in order 1 through k. One reader reads each once, in permutation r. Each event completes at one instant and observes the last completed write of that role, or its old member. Exclude failures and other writes. Compare the vector of the reader's actual contents, in role order, with the instantaneous states of the whole set.

The writer passes through k + 1 states. The reader can obtain any of them by doing all reads at the corresponding stage. For each desired vector scan r for a request for the new member of i followed by a request for the old member of j where j is smaller than i. Such a pair is impossible. By the time the new i is observed, j has already changed. Conversely, if no such pair occurs, serve old requests without writing and advance the writer just far enough for each new request. No preceding advance can have overwritten the requested old member. Finish the remaining writes. This gives a schedule for every remaining vector.

Independent check by finite enumeration. For each permutation of the read order, choose every subset of k of the 2k event positions for the writes. Fill those positions in writer order. Fill the rest in reader order and record old or new by role. Compare the distinct vectors reached with the pair test on all binary vectors. Check that the entire instantaneous set is present. For one simultaneous switch, separately permit a cut before, within or after the read order. The reader resolves the designation again at each read.

| k | Schedules per read order with individual writes | Distinct vectors in opposite order | Distinct vectors in equal order | Distinct vectors for one switch and repeated resolution at fixed read order |
| ---: | ---: | ---: | ---: | ---: |
| 0 | 1 | 1 | 1 | 1 |
| 1 | 2 | 2 | 2 | 2 |
| 2 | 6 | 3 | 4 | 3 |
| 3 | 20 | 4 | 8 | 4 |
| 4 | 70 | 5 | 16 | 5 |
| 5 | 252 | 6 | 32 | 6 |
| 6 | 924 | 7 | 64 | 7 |

All 697,335 schedules agreed with the pair test. For four roles the intermediate permutations also permit counts 6, 7, 8, 9, 10 and 12. Old, new, old, new in forward order is reachable with individual writes yet absent from the instantaneous states. It is also impossible for a forward read across just one simultaneous switch. Selecting once and retaining access to that immutable edition yields two possible complete vectors for positive k. Missing access, missing members, equal bytes or a change in the set of roles invalidates a premise.

## 2. Can two observations of the same designation justify a new act?

Let three distinct, eligible editions be available to one slot, initially empty. Each unused edition can be selected once, by publication if empty and replacement otherwise. Each previously selected edition can be withdrawn once. Withdrawing the one now designated empties the slot. Withdrawing a former edition leaves the designation unchanged. Every accepted change advances one generation. Exclude conflicting writers, storage failures, generation reuse and changes of lineage.

Extend the empty history by every legal next action until exhausted. Count even unfinished histories once. In each, compare the final designation with that after every strict prefix, including the empty prefix. Of 271 histories there are 1,299 such pairs. In 309 both observations are empty and in 60 they designate the same edition. Every one of these 369 pairs has a different generation. A test of designation equality gives the wrong answer for a condition of no intervening transition in all 369 cases. It can give the right answer for a rule deliberately limited to present occupancy. No count establishes the eligibility of another proposed edition.

The direct comparison at S is `src/stratbox/shared/data/product_lifecycle/publication.py` 14–58 and `src/stratbox/core/storage/evidence/products.py` 367–382, 413–425 and 460–534. Compare the expectations at `tests/core_target/products/test_publication_ledger.py` 86–127. The enumeration projects onto occupancy, history and withdrawal only. It omits validation, evidence availability, budgets, failure and authority. Exact intent lookup is a separate historical question, outside this enumeration.

## 3. When does a filter lose a notice?

Take one linked notice followed by n launches each contributing four newer events outside the notice class. Preserve all events, distinct identities and strict time order. Looking at the newest c events before filtering keeps the notice just when 4n is less than c. Filtering by class first and then taking c retains it for every positive c here. Checked the first procedure by constructing the suffix and comparing with n less than the ceiling of c divided by four for all 22,500 positive pairs through 150. At c equal to 100 the change is between 24 and 25 launches. One added unlinked notice can enter the suffix while never joining the earlier case. See SYN-017 §2 for why these hypotheses matter.

All checks used independent arithmetic or abstract histories. No project component, workflow or test was run. Altering the transition rule, reading population, rights, order, granularity of replacement or survival of evidence reopens the corresponding result.

## 4. Can each pair share while the group cannot?

Give each of three named goals any nonempty subset of three distinct admissible input occurrences. Hold qualifications fixed. Assume one read of an occurrence suffices for all assigned uses and every group with that common occurrence can share. Each goal needs just one occurrence and no further coupling applies.

For each of the 343 ordered triples of subsets, enumerate all 27 assignments of one occurrence per goal. Reject a choice outside a goal's subset. Minimize the number of distinct occurrences used by the remaining assignments. Compare with the rule that a common member permits one read, a shared pair without a common member permits two, and three disjoint sets require three. The assignment minimum matched for all triples. Counts by minimum are 169, 168 and 6. Six of the 168 cases have three individually shareable pairs. They are the permutations of AB, BC, AC. With two occurrences a pairwise overlap of three nonempty sets always has a common member. A singleton forces its member into the other sets, and in the absence of singletons both members are common.

These are minima under stated demands, without memory, order, independence or additional rights constraints. One mandatory joint edition can make the two-read alternative inadmissible. Two fresh performances or a grant restricted to one caller can break the initial sharing rule. The different two-demand example in SRC-020 C4 checks logical uses under withdrawal, without proving any savings for this construction.
