# Can an incomplete correction history force one answer?

**Work 12 on SYN-001 V.** At d118efb96b44e030c69398046b214c31b4a78b61 combine SYN-172 §3 and SYN-173 §§1–3. The first is a conditional reading of the present evidence calls, the second preserves the material distinction between a revision, a decision, a value and its rendering. Compare coverage/SRC-199 keys 12:227–351, 17:153–181,247–280,482–520 and 23:551–643 with IN-0039:831–881,1270–1291, IN-0053:297–325 and Stratbox Science 02/01 §§1,2,5, 02/05 §§1–4, 02/06 §§2–6, 05/02 §§1,4,5. The code and the cases written against it have related origins. Test the implications of one comparison rule independent of whether the service accepts a partial inquiry.

## 1. The question and the closed history

Take a finite set of occurrences for one analytical question and one horizon. Every link means the later choice is established as a replacement for the earlier choice in this scope. The direction is that of replacement, independent of recording time. The chain is composable and acyclic. A source change, another computation of the same number, earlier publication or a dependency edge alone supplies no link. Previous evidence remains suitable for asking the question. Exclude permission failures, invalid bases, unqualified scopes and revocations from this comparison. Ask for a different occurrence.

Consider the family connected to the selected occurrence by links in either direction. A terminal has no outgoing replacement. Each terminal is current, known unsuitable for present selection or unresolved on separate grounds. Require a single current terminal in the family, no unresolved terminal and a directed path from the selection to that current terminal. Counting only forward paths would ignore an unresolved competition on another branch. Searching the family without testing direction can pick a sibling. A request to find any usable branch or only a local descendant is a different task. Conclusions about a latest replacement do not select an answer for a historical decision.

If all terminals are current, there is agreement throughout a family exactly when every pair of immediate replacements of one occurrence has a common forward descendant, possibly one of the pair. One terminal implies this because every path can be extended to a terminal. Conversely process later choices first. If each child has just one terminal reachable from it, any two children sharing a descendant share a terminal. Induction assigns one terminal to every occurrence and both ends of each link agree. Connectivity propagates this to the family. With some stale terminals the condition is stronger than needed for a particular request. A cycle without an exit can pass the local pair test vacuously.

## 2. Uncertain links

Let L contain established links and U contain these and all possible links, on the same known finite list. U is acyclic and every intermediate subset containing L is a possible history. Assign each occurrence a fixed rating for use if terminal. With A to B established and A to C and C to B independently possible, both extreme histories select B for A when B and C qualify. The history adding only A to C leaves two current terminals. Treating every possible correction as confirmed can hide the missing decision.

A distinct T is forced for S exactly when all of the following hold.

1. L contains a directed path from S to T.
2. T would be current and has no outgoing link even in U.
3. For each other current or unresolved candidate V with no outgoing link in L, remove its outgoing links from U and check undirected membership of S's family. V must then be outside.

The smallest and largest histories force the first two conditions. A failed membership check gives a possible counterexample containing all links except those out of V. Conversely any actual rival terminal has no established outgoing link and its connection to S uses no edge out of V. That connection survives in the corresponding check. This proves both directions. An optional C to B alone cannot make C a rival. With the link C is no longer terminal. Without it C can be disconnected. Each search can mark each occurrence once and inspect each link twice, so at most a linear number of such searches suffices. One cannot infer a closed U from a missing lookup or a truncated page. Where histories are correlated, satisfying the three conditions is sufficient if the same bounds contain every permitted history. A failed condition can then have an impossible witness.

## 3. Finite comparison

For each number n of positions 1 through 5, use one fixed order and all arrows from a smaller to a larger position, each absent, optional or established. Rate all n positions independently with the three terminal ratings, including positions which never become terminal. Query each start. The order only enumerates acyclic possibilities. In every completed graph construct both reachability relations by successively permitting each position as an intermediate. For the start select the sole eligible terminal in its connected family only when no unresolved terminal remains, a positive length forward path exists and the terminal differs from the start. Compare the two extrema, the answer for every subset of optional links and the three-condition test. Stop looking for a guarantee on the first failure.

| Positions | Lower and upper pairs | Rated starts | Same named answer at both extremes | Same at every completion | False guarantees from extremes |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 1 | 1 | 3 | 0 | 0 | 0 |
| 2 | 3 | 54 | 3 | 3 | 0 |
| 3 | 27 | 2,187 | 177 | 171 | 6 |
| 4 | 729 | 236,196 | 20,628 | 18,336 | 2,292 |
| 5 | 59,049 | 71,744,535 | 6,196,974 | 5,089,410 | 1,107,564 |

No discrepancy with the three conditions. At the structural level compare all possible family terminals against the deletion checks and all universally reachable terminals except the start against paths in L ending at terminals of U. No difference. This check visits all 1,052,741 triples of lower, completed and upper graphs over the five lengths. These are comparison cases, with repetitions of irrelevant ratings, not frequencies for actual corrections.

**Work 10 result.** E still needs the actual delivery and evidence of the supplied workbook. M needs the original quantity and affected formula. O and H need the selected permission and occurrence for a new act. In a report formed by adding 10 to the originally selected 100, a replacement input of 105 can justify revisiting 110. It cannot establish that the consuming report has a successor of 115. A new measurement rule, changed basis, imperfect graph bound, noncomposable scope, changing terminal classification, historical question or independent admission rule reopens the corresponding inference. Preserve the current conservative treatment of incomplete searches. No runtime promise or target design.
