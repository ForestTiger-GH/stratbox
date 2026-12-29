# Conditions for a shared read

**Each pair of requests can have a suitable report in common while the three together have none.** An analyst deciding whether to read once needs a choice that meets every participating request at the same time. Even with that choice, a separate check can still require a second calculation.

The examples use a fixed population of eligible inputs. The results describe logical requirements and minimum read counts under the stated assumptions. They give no estimate of elapsed time.

## Contents

1. Identify what the caller has left open.
2. Find a common input or prove that none exists.
3. Check the right to read, retain and disclose.
4. Distinguish shared work from independent work.
5. Reassess the work after withdrawal.

## 1. The caller's choice

Suppose March and June cumulative disbursements are 100 and 260 million respectively, measured on the same basis from the start of the year. A previously checked difference gives 160 million. The source also reports that figure for the quarter directly.

| Instruction | What may answer it, with continuing permission and the required evidence |
| --- | --- |
| I1 · Give the eligible quarterly amount | Either the direct observation or a permitted derivation, if both qualify for this use. |
| I2 · Give the difference of the cumulative amounts | The earlier verified calculation can suffice if the selected inputs and method still qualify. The direct figure alone cannot establish the derivation. |
| I3 · Repeat that calculation for today's review | Evidence of a fresh performance on the specified inputs. Yesterday's answer can serve as a comparison. |
| I4 · Obtain a separate check against the issuer's discrete series | The direct observation on an independently established matching basis. Repeating the subtraction alone leaves this comparison open. |

An apparent choice can narrow before any optimization. Suppose a reader may use a supplied workbook or a retained table. The first is a more expensive read, but the second refers to a different population. Comparing only the cheaper route with itself cannot expose the difference.

Consider a rule that checks agreement among all candidates of the best eligible priority and then minimizes work among them. If both candidates have the best priority and declare different populations, the rule reports a conflict. Lower the priority of the cheaper table. The workbook can now win without a conflict among its peers. Neither population changed. The rule has resolved which evidence to consider. Accuracy of each declared population remains an independent question. A search that stops before comparing the candidates gives still less evidence.

## 2. Three readers and three issues

Let A, B and C be distinct issues. Each can answer the same narrowly defined historical question for some readers. Differences in their permitted information dates or review conditions give the following eligible sets. Each reader needs one issue. For now a single read can serve any number of permitted readers, with no constraint between their final selections.

| Goal | Eligible issues | If paired with the next goal |
| --- | --- | --- |
| G1 | A or B | G1 and G2 can use B. |
| G2 | B or C | G2 and G3 can use C. |
| G3 | A or C | G3 and G1 can use A. |

One read cannot serve all three. A fails G2, B fails G3 and C fails G1. Two suffice. Read B for G1 and G2, then A for G3. Since a single read is impossible, two is the minimum. If the combined report requires one common issue, that same plan fails. No number of reads of these issues can satisfy the joint condition. If G3 also admits B, one read of B can suffice.

For a general collection of independent goals under these assumptions, the minimum is the size of the smallest set of issues containing at least one eligible choice for each goal. Every solution reads such a set. Conversely, assign each goal to a qualifying member of the chosen set and read each of those members once. This argument requires a fixed set of eligible inputs. A mandate to obtain new evidence, limited sharing rights or loss of the input before use can defeat the construction.

### 2.1. How often can a pairwise check miss the conflict in this model?

For three named goals and three named issues there are seven nonempty sets per goal, or 343 ordered triples. For any one issue, four sets contain it. For two specified issues, two sets contain both. Only one set contains all three. Counting triples with some common issue gives 3 × 4³ − 3 × 2³ + 1 = **169**. Subtracting the double counts also removed the triple intersection once too often, hence the last addition.

Six assignments require three reads. They give the three distinct singletons to the three goals in all possible orders. The remaining 168 permit two reads and require at least two. Of those, exactly six allow every pair to share. A singleton would force its member into both other sets. A full set would preserve the intersection of the other two. Thus only three distinct two-member sets can produce this failure. Their six orders all work. These are counts of possibilities. There is no reason to assume equal frequencies in a workload.

## 3. Restrictions on the operation

The phrase “use retained records only” can constrain the stores searched or the operands used. Hold a request fixed with one supplied workbook and no suitable record in the selected store.

- A restriction on **lookup** can permit that workbook as a direct input. No other store need be searched. Its content, attribution, availability at the cutoff and permitted uses still require checks.
- A restriction on **admitted operands** can require every input to be an already qualified record. The workbook then fails even if the caller put the bytes directly into the request.

Sharing another user's read cannot extend the second permission. Also distinguish the right to read a complete workbook from permission to return two selected series or to retain the original. A workbook can carry a third sheet that neither reader may retain. Saving it for the first goal can then exceed the grant even when both returned series are permitted.

A common read may be admissible but impractical. Three separate operations visiting 7, 14 and 14 cells make 35 visits. If the first set is contained in the second and the third equals the second, a shared read needs only 14 distinct cells. This saves 21 visits under a once-per-cell rule. A larger live table or a delay until all checks complete can still make the first result arrive later.

## 4. Independence of the work

Two result labels can point to the same difference of 260 and 100. If both ask for I2, one derivation with two uses can suffice. If each asks for a distinct fresh performance, assigning two labels to a single execution cannot supply the second event. Two genuine executions of the same formula on the same misclassified series can in turn agree at 160. Neither checks the classification independently.

Choose the comparison by the fault of interest. For a suspected arithmetic error, recompute under a separately checked rule. For a suspected cumulative reset, inspect the definition and source interval. For a disputed issue, recover which publication each calculation actually used. The cost and independence of these checks differ.

## 5. Withdrawal and surviving obligations

Suppose two outputs both point directly to one calculation and there are no other users. Withdrawing one reduces the outstanding uses from two to one. The name attached to the calculation can still be that of the withdrawn request. Withdrawing the last removes the stated demand. A worker might already have finished, or a request to stop might still be pending.

Now ask for principal, overdue debt and their ratio. Allow the overdue figure only after checking that it lies between zero and principal. Withdrawing the displayed principal leaves two uses for it, as the upper bound and the denominator. Withdraw the ratio as well and the upper-bound check still needs principal. Cancelling both columns of a display cannot justify skipping a check on a result someone else still needs.

An already written copy has its own history. Even after the last withdrawal, the copy can remain. Continued retention and authority to delete it each need a separate basis. Establish the disposition of each effect separately.

## Related reading

[Judge completion of a request](01-Completion-of-a-request.md) · [Check whether an input can be reused](../07-Data-roles-and-transformations/01-Evidence-for-another-calculation.md) · [Compare costs over repeated uses](../05-Reproducibility-and-cost/01-Equivalent-work-and-reuse.md)
