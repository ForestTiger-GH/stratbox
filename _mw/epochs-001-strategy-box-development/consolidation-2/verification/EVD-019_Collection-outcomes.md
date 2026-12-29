# Can an unresolved effect disappear from the aggregate?

Work 10, boundary challenge between E and O for SYN-001. Bind SYN-061 §§3–5 and 8, SYN-062 §§3–5, SYN-063 §§5–6 and SYN-064 §3 at `add4e6bf281b8f1326a2ddf6608a78b92f35199d`. Use the source cut in sources/SRC-003 and 005. The two additional comparison passages are IN-0073 70–76, 147–170 and IN-0072 66–88, 147–162, 792 and 808. Their shared diagnostic example poses a question about keeping the reason for an unsuccessful use when the aggregate is successful. This control does not anticipate the verdict on the two studies.

## 1. Three different purposes

A caller selects three issues. The first yields usable records. The second yields a report of invalid data. The third may already have reached its destination but its reply is lost. Contrast all three required, any usable subset of at least one, and an explanation of what happened. Even a complete explanation need supply only one usable dataset. For the subset, distinguish the question of what may be calculated now from whether any external work remains unresolved.

At S `8dd5bc5f7c5713098bc08dd3e28b17742758e59e`, under src/stratbox/core/execution, acceptance/uses.py 43–79 separates usable and reported results. An active case can suspend judgment, a diagnostic or report can spoil a claim to analytical acceptance, and an unknown effect can make the member unknown. In graph/engine.py 623–681 a diagnostic collection can retain a resolved value even for an unsuccessful member. Failure to resolve the value follows a different path. In graph/members.py 48–79 the outcome retains ordinal, stages, references and bounded diagnostic identities. A diagnostic can still tell the reader something valuable. An accepted stage in the surrounding history alone cannot establish the success of this member.

Compare tests/core_target/test_output_obligations_and_generations.py 42–70. Six combinations pair a reported failure or unknown with three collection purposes. A successfully assembled diagnostic report still shows the original member outcome. Neither analytical collection can meet the minimum of one on that item alone. In test_execution_origin_review.py 143–166 a successful early number with a failed late duty is excluded while an independent number can satisfy a threshold of one. The example changes the late duty between check, effect and completion. Neither fixture settles the following mixed comparison.

## 2. Compare final predicates at a common input

Hold the terminal member statuses fixed on entry to the final comparisons. Take n positive, no cancellation, admission exception, active child, lost journal or additional scope failure. All members count toward an all-required goal. Assume successful extraction and binding of a result for each usable member and no result counted for any other. Use S for succeeded, P for partial, F for failed and U for unknown within this table only. The first two are usable in state/transitions.py 36–49.

* A. Collect with every item required and a minimum of one. Any U gives U. Otherwise F defeats the set. Among usable sets P survives and only all S gives S.
* B. Collect an eligible subset with minimum one. At graph/engine.py 654–679, no unusable item enters the required failures for this purpose. Zero usable items gives F. Otherwise P gives P and the remainder gives S. Every U can still have an individual entry.
* C. Map an eligible subset. At graph/engine.py 753–776 and 816–834 one result is enough for the positive-size subset predicate. The subsequent status choice first checks for any U. Without U the final predicate is the same as B under the given assumptions.

The specified comparison concerns **the aggregate returned by those branches**. It does not claim that a particular caller reaches every vector, that the two ways of collecting use identical member tests or that the final request or publication shares the local result. For example actions/cascades/analysis/_recipe.py 47–76 under src/stratbox uses a minimum of zero on optional members and separately requires building and publishing. That call is not a witness for B's minimum of one. An unknown upstream obligation can matter independently of the local member list.

## 3. Exhaustive comparison and counterexamples

I enumerated every ordered vector from length one to five. For three members the full comparison is as follows.

| A | B | C | Vectors |
| --- | --- | --- | ---: |
| S | S | S | 1 |
| P | P | P | 7 |
| F | F | F | 1 |
| F | S | S | 6 |
| F | P | P | 12 |
| U | F | U | 7 |
| U | S | U | 12 |
| U | P | U | 18 |

Of the 64 vectors, 37 distinguish B from C. Count all 4^n vectors less the 3^n without U. Among the differences remove the 2^n − 1 vectors containing only F and U with at least one U. The remaining 4^n − 3^n − 2^n + 1 allow a usable subset with at least one unresolved member. For lengths one to five the latter counts are 0, 4, 30, 160 and 780. With no U and at least one F plus one usable item, both subset predicates separate from A. Their count is 3^n − 2^n − 1, equal to 18 at length three.

A single aggregate success and a single usable number are consistent with both (S,F,F) and (S,F,U) under B. Retaining just the count and aggregate cannot tell a reader whether an inquiry about a past effect remains necessary. The member record can settle this difference. Conversely C's U alone cannot tell a reader whether a usable result exists. The difference matters before any decision to repeat, especially if repeating could cause an additional effect.

**Count the right unit after grouping.** Exclude U. Put four members in two groups of two. In each group report whether at least one member was usable. Across all 81 S,P,F vectors there are 24 with exactly two usable members. The pair lies in one group in eight cases and spans both in sixteen. A two-group requirement rejects the first eight even though a two-member threshold holds. The other sixteen can still leave two original obligations outstanding. In larger groups of equal size m there are 2 × C(m,2) × 4 concentrated pairs and m² × 4 split pairs, with all other members failed. For m = 3 these counts are 24 and 36. If P is unacceptable for a particular numerical use, re-evaluate the members first.

The strongest rival conclusions are valid in different scopes. An independently usable subset can answer a limited analytical request. An operator can still need to treat the whole run as unresolved. An explicitly required account of every outcome can succeed despite failed data. Reopen for changes in original use, scope, grouping, thresholds, missing results, admission, unknown effects, result visibility or the obligations of the next reader. These are static controls and conditional arithmetic only. There was no execution, empirical frequency estimate or current-behavior admission.
