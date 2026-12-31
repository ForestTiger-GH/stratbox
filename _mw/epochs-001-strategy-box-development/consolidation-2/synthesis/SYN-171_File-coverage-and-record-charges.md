# Does a larger review allowance preserve earlier evidence?

**Work 12 on SYN-001 O.** At 1fca0601dd018c6a9ae7948bd4daaf701c5a112b resolve the scope of SYN-170 §4 and synthesis/EVD-050 §4 for readers comparing a limited scan of retained files. Use the actual comparison and debit in core/runtime/lifecycle:134–156, core/processing/evidence:72–100,158–172 and core/storage/streams:10–24 under src/stratbox. VRF-198 §4 checks the particular two-port arithmetic. These are one origin. Compare the different questions in Stratbox Science 05/01 §§1,3–5, 05/04 §§1,5, 05/06 §§1–3, 08/01 §§3–6, 08/04 §§1–5 and 08/05 §§2–5. Form a bounded implication of the arithmetic for Science, with no change to the SDK guide or assumption about a live installation.

## 1. Which sets are comparable?

The work budget does not count the same things as the desired answer. Hold fixed the selected order, obligation per body, evidence cut, permissions, actual matching distinct bodies, costs and one attempted inspection of each. Exclude extra proof routes, cancellation, repeated references, unusable inputs and any run stopping before all per-file records are read. Only an insufficient share can skip a body. This leaves an explicit cost rule. Pay a specified record charge before each comparison. With m files left and R remaining after the charge, admit a body of size s when R ≥ m(s + 1). On a match debit s. Otherwise spend zero on the body. The next comparison uses the resulting balance, after its own record. All quantities are integer units. Use a first charge of zero by measuring after the first record. A check of an unchanged file still does not select a qualified economic observation or settle an external effect.

Increasing the first allowance can change which body is read. For sizes 100 and 196 with record costs already paid, compare 201 and 202. The first budget pays for only the second file and the next for only the first. Equal counts are compatible with disjoint evidence. If port A is compulsory and B supplies a related check, two equal counts have different consequences. A decision about the full set needs the identities and their obligations.

## 2. A change of count

With sizes 100,98,196 and later record charges 6,1, budget 302 skips 100 and checks both others, ending at 1. At 303 the reader checks 100. It then faces 197 with two left and 196 with one left. Neither suffices. At 304 the second returns. At 401 the last is still one short. At 402 all pass.

Why six matters here. For three positive sizes and a one-unit increase to change two successful reads into just one, the smaller budget must win both later positions. The larger one must first pay for size x at its exact threshold 3(x + 1), creating an advantage of x − 1 for the smaller pass. The second body must cost at most x − 2 to leave any advantage at the last comparison. To skip it the larger pass must have a share at most x − 2 after the next charge d. The condition floor((2x + 3 − d)/2) ≤ x − 2 gives d ≥ 6. The example attains six. The same algebra works at x ≥ 3 with sizes x, x − 2 and 2x − 4, later charges 6 and 1. The share of total cost due to records can be arbitrarily small. The larger budget meets the first threshold on a one-unit increase.

For two passes reaching all n ≥ 2 comparisons the first different result has to favor the larger budget. At most n − 1 later positions can favor the smaller one. The largest possible net fall is n − 2. For size n first and n − 1 files of size one, charge n(n − 1) + 1 before the second body and one before each later body. At n(n + 1) − 1 the first file is skipped and the second comparison starts with 2(n − 1). Each small file fits exactly at its share of two, paying one and leaving one unit for the next record where needed. At n(n + 1) the first file consumes n. The next comparison starts with n − 1. Every small file faces a share of one and fails. Both lists reach the end. Use this as a sharp bound for the model. The number of feasible source candidates in a given service and their metadata sizes are separate questions.

## 3. When a fall is impossible

If all records are paid in advance, the remaining per-file share cannot go down along either individual pass. In fact the same holds for any later record charge of at most one. For a share q at m remaining the pass has at least mq. Reading a file takes at most q − 1. Skipping it takes zero. Before the next comparison the reader therefore retains at least (m − 1)q even after the next unit charge whenever q is positive.

Compare adjacent budgets. At the first disagreement the richer pass pays s and the other skips. A unit size brings them level. Otherwise the payer falls behind by s − 1, less than its new minimum share. Common steps preserve the difference. At another disagreement the side now behind can only skip a file at least as large as its share. The other pays that amount, overtakes in expenditure and falls behind in balance by less than the size just paid. Its future shares are again larger than the deficit. Continue until the runs agree or finish. The differing wins alternate, beginning on the richer side. With no subsequent charges this proves a gain of zero or one and monotone counts across all larger budgets. With charges at most one keep the comparison within completed traversals. Identity changes can survive this restriction.

## 4. A complete inspection

For every position add all body costs strictly before it, record costs through it and the current size plus one multiplied by the number remaining including itself. The maximum is necessary for complete coverage and sufficient by induction. After prepayment sorting sizes in increasing order minimizes this threshold when the order is free. Exchanging an earlier size a for the smaller size b immediately following it changes the two terms relative to the prefix to m(b + 1) and b + (m − 1)(a + 1). Neither exceeds the original m(a + 1). Later prefixes are unchanged.

If each later charge is at least one, nondecreasing body sizes also suffice for the lowest possible complete threshold, the sum of all charges and sizes plus one. Future charges supply at least m − 1 units beyond the remaining body costs, which are at least m times the current size. The last comparison forces the bound. Mixing large and zero later charges can break the sorting rule. Sizes 2,1,2 at later charges 5,0 need 11. Reordering to 1,2,2 with the same charges at the same positions needs 12. None of these order comparisons permits changing the meaning of an ordered archive.

## 5. Evidence and limits

Check all ordered positive size vectors through length N with entries at most S. Independently let each later record cost range from zero to D. Use budgets 1 through n(S + 1) + (n − 1)D + 1 inclusive per length. Mark a visit with nonpositive post-record balance unfinished. Compare the prefix threshold with complete coverage for every budget. Compare counts and membership only between adjacent finished passes.

| N, S, D | Cost lists | Budgets | Finished pairs | Pairs losing at least one earlier body | Pairs with smaller counts |
| --- | ---: | ---: | ---: | ---: | ---: |
| 6,7,0 | 137,256 | 6,542,592 | 6,405,336 | 102,860 | 0 |
| 5,4,1 | 18,724 | 545,688 | 490,852 | 6,758 | 0 |
| 3,12,8 | 141,276 | 7,883,736 | 6,498,516 | 94,144 | 262 |

No threshold mismatch. In the last set the losses of count divide into 53,54,155 for second charges 6,7,8. Sorting made the threshold worse on 196 of those cost lists. These finite checks use the stated comparison alone and give no frequencies for actual calls.

Work 10 joins O to E and V. Compare requested lists with verified identities before attributing any exclusion to a publisher or any improvement to a changed allowance. Different limits can reverse the apparent loss of one component in a calculation. Coverage of a fixed complete list, agreement of individual evidence and cost of obtaining it answer different questions. Preserve the existing obligations, admissibility and charge definitions. Return only the cost comparison to Science. Reopen for changed sharing, payment order, proof equivalence, audit horizon, adaptive order or failure assumptions.
