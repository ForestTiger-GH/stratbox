# Evidence for completion and for another pass

Work 10, analytical controls for the comparison of SYN-066 and 067 with EVD-019. Freeze these accounts, SYN-001, sources/SRC-003 through 005 and the indicated product and client comparisons at `99cf08f6910074b88f634a0ef0ae557a7920c992`. S is `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`, package paths start at src/stratbox. Distinguish a direct reading of a local predicate from a constructed experiment on mathematical alternatives. No program, product test, publisher request or performance trial.

## 1. Delivery after one optional result becomes uncertain

At S core/publication/delivery.py 237–300, apart from terminal replay and error exits, let confirmation require coverage of A and B. C is optional. Give each member one of confirmed, rejected, unknown and unattempted. Take the marker option off initially. Assume valid attribution, exact scope, a closed expectation and observation, no other members, alternatives or conflicts. By shared/data/expectations/evaluation.py 11–61, coverage is complete exactly when both required members are confirmed. If that test passes, confirmation takes precedence. Otherwise any unknown gives unknown, then any confirmed or unattempted gives partial, else rejected. In particular partial need not imply even one positive write.

I enumerated all 4³ vectors. Four confirm, 36 remain unknown, 23 are partial and one is rejected. Of 64 there are 37 with at least one unknown, and the sole vector with both required confirmations and optional uncertainty counts as confirmed. Interchanging which of B and C is required changes six aggregate answers. Hold A confirmed, choose exactly one of B and C confirmed and give the other any of its three remaining states. This accounts for all six.

Now require a marker, considered only when coverage is complete. Replace each of the four covered cases by three, one for each marker outcome of confirmed, rejected and unknown. The remaining 60 stay unchanged. These 72 conditional leaves classify as 4 confirmed, 41 unknown, 26 partial and one rejected. The lost marker reply adds four unknown cases. A rejected marker with C unknown adds one more. A change to the threshold, order of tests, proof of occurrence, effect guarantees or handling of exceptions alters this population. In particular checking for any unknown before confirmation changes the optional-uncertainty row.

An empty submitted confirmation list cannot disprove the actual effects used by this comparison. Conversely contradictory submitted evidence can cause rejection before the comparison. The call that prepares an absent marker may cause a new physical effect. A client permitted only to ask about existing effects cannot infer permission to perform this operation. Compare repository tests/integration/standard_routes/test_product_delivery.py 267–346, SYN-066 §4 and SYN-067 §1.

## 2. Bounded work and durable progress

At S core/storage/source_state/sqlite_retention.py 22–40, 42–131 and 137–150, pin the stream, through-position, disposition, protection and eligibility. Current pointers can consume capacity before any result is processed. The cost of the next result includes its links and representations. Only a whole group can move. A group that cannot fit stops the ordered result loop. With no earlier progress and a positive remaining limit below its size the capacity error precedes later observations. With earlier progress other classes can use spare slots. Transactional failure can erase apparent progress. The count of logical records, movement between tiers, storage bytes and free pages answer different questions.

Restrict to a fixed ordered sequence of eligible groups, an empty new batch each pass, positive sizes, no competing items or transaction failure and a capacity of B records per pass with no carryover. Take the longest prefix that fits. This minimizes passes among procedures keeping the order and moving whole groups. After one pass any rival is at most as far. If that holds after k passes, a rival advancing further than this procedure in pass k + 1 would have to fit all the additional groups from our boundary and possibly others within B. That contradicts the longest prefix. A group larger than B prevents completion under these rules.

Take three groups of size two and three of size four. Count indistinguishable sizes once, giving twenty orders. Enumerate the three positions for the larger groups and scan until the next addition would exceed B, then start a new pass.

| Capacity | Orders by required pass count |
| ---: | --- |
| 4 or 5 | 16 take five, four take six |
| 6 or 7 | Eight take three, twelve take four |
| 8 or 9 | All twenty take three |
| 10 | All twenty take two |

At six, three passes require three batches totaling six each. Every four must pair with a two, giving two orientations per pair and eight orders. An extra slot is unusable with even sizes. As a second check I compared the greedy result with the minimum over every legal final cut for each prefix of each ordered list with one through six groups of sizes one through six. All 55,986 lists agree at capacity six.

**Slack can coexist with growing backlog.** Starting empty, admit five new groups of four every four intervals, with one service pass each interval at capacity six. For example admit two groups then one, one and one. The input is twenty records against a nominal twenty-four. At most one group per pass fits, so at least one more group waits after each cycle. With these arrivals that lower bound is attained. Raising the capacity to seven changes nothing. At eight the burst of two can be served in one pass. A nominal rate or a successful short exercise alone cannot establish sustained progress. A separate archive that receives every retired record can still fill even if this queue stays empty. Compare SYN-066 §5, SYN-067 §§4 and 6 and repository tests/core_target/test_source_state_retention.py 28–98.

## 3. What did this reply settle?

At S core/effects/evidence.py 82–115 and 138–233 compare scope, intent, aliases, outcome, payload and admissible observation channel. Compare execution.py 91–144 with reconciliation.py 8–53 and core/notifications/dispatch.py 54–117. Admission of evidence from the original call and reconciliation of an earlier occurrence are different operations. A guarantee binding a reply to this exact request can supply an association absent from the message itself. Simply writing the requested identity onto an unrelated reply cannot do so. Inconsistent aliases or a contradictory payload can defeat reliance despite apparent confirmation. Compare tests/core_target/test_effect_evidence.py 17–60 and 75–127, IN-0072 435–447, SYN-066 §4 and SYN-067 §3.

**Constructed check.** Suppose a provider guarantees one authentic distinct response per intent and the three replies form the entire population. For each reply an independent witness restricts it to a nonempty subset of A, B and C. Assume there are no other constraints. Determine every compatible one-to-one assignment, then intersect the assignments at each position. Count a binding as established only with at least one assignment. Within this finite model require the same intent at that position in every assignment.

For each of 7³ ordered triples of subsets I compared the six permutations of the three letters with the permitted sets at the three positions. The numbers of triples admitting zero through six assignments are respectively 96, 150, 69, 18, 9, 0 and 1. One missing edge rules out at least two permutations, so five is impossible. Of the 96 inconsistent triples, 18 still have all letters somewhere. The difference is independently checkable. Each of three choices of vanished letter leaves 3³ triples. Each single-letter triple was counted twice, hence 78 miss a letter. Of the 247 consistent triples, 150 force all three positions, 63 force exactly one and 34 force none. Forcing two forces the last one too.

| Candidate sets for the three replies | Assignments | Consequence |
| --- | --- | --- |
| AB, B, BC | ABC | Even the ambiguous first report can be located. |
| AB, AB, ABC | ABC, BAC | Only the last is bound to C. |
| AB, BC, AC | ABC, BCA | There is no forced association. |
| A, A, BC | None | Every letter occurs but the first two require the same occurrence. |

The effect status can be invariant across assignments even if attribution of a particular record is impossible. Three confirmed handoffs still leave the final recipients' actions unknown. A duplicate, omission, late older reply, wrong provider scope, contradictory witness or incomplete list removes a premise. An independent exact witness can settle a single request without attempting the population argument. No proposed assignment rule authorizes a write or establishes any actual provider contract.
