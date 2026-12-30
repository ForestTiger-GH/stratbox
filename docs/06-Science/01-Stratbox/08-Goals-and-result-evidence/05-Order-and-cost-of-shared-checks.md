# Order and cost of shared checks

**Two analysts can agree on the source, the method and every answer, yet still need to run one check twice.** The deciding question is which event must come first. Reading two saved findings in reverse order is easy. Performing the checks in both orders takes extra work.

Consider a review of a fixed quarterly table before a new release. Each analyst has specified a sequence of inspections. The following results give exact bounds for successful checks under stated conditions. They say nothing about elapsed time or the capabilities of a particular service.

## Contents

1. Decide whether the promise concerns performance or consultation.
2. Count the checks two requests can share.
3. Compare the shortest order with the cheapest.
4. Test three or more requests together.
5. Resume after an interruption or a withdrawal.

## 1. Which event has to come first?

Let X check that all regions are present and Y check the stated unit against the source heading. Both checks can be made from the same frozen report. One reviewer requires X followed by Y. Another requires Y followed by X.

If the instructions concern **consultation**, the reviewers can each open two eligible saved findings in the preferred order. This assumes continuing permission and sufficient evidence of the original checks. If the instructions concern **performance**, a single X and a single Y would each have to finish before the other starts. Three checks suffice. In XYX the first reviewer uses the first two and the second uses the last two. They share Y.

For the counting argument, take one sequence of completed checks. The requests are known at the start. Within a request each occurrence must finish before the next starts. Between requests, one occurrence may satisfy both wherever the label agrees. Every check succeeds, repetitions are permitted and there is no other constraint. The label fixes the input edition, scope, procedure and evidence required for the use.

This last assumption does real work. A check before a correction and a check of the revised table are different even when both pass. Two opinions required to be independent cannot be supplied by one event. If X determines which cells Y can inspect, the order in which the answers are displayed cannot remove that dependency.

## 2. How much work can two requests share?

Write each request as a string of labels. A request is satisfied if its labels can be picked out in order from the performed checks, skipping any intervening ones. Distinct positions in a single request need distinct events. XX and X require at least two performances even though there is only one label.

For requests of lengths *m* and *n*, mark the events used by both. Reading just the marks gives a subsequence common to the two requests. No schedule can save more events than the length *L* of the longest such subsequence.

Conversely, choose any common subsequence and mark its positions in both requests. Perform the two runs of unmarked checks before the first mark, then perform the marked check once. Repeat between successive marks and finish both remaining runs. Each request keeps its order. Choosing a longest match therefore gives the exact minimum **m + n − L**. With no common label the two full runs are necessary.

One way to check the range of this result is to take two orders of the same five distinct inspections. Call the first ABCDE and list the 120 permutations for the second. For each permutation try the 32 subsets of ABCDE. Keep a subset if its letters appear in the same relative order in the permutation. Subtract the size of the largest retained subset from ten.

| Minimum performances | 5 | 6 | 7 | 8 | 9 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Relative orders | 1 | 16 | 61 | 41 | 1 |

The reverse order still permits sharing one check. The counts describe possible orders. They give no evidence about which orders people request most often.

## 3. When a fifth check costs less

Let A check the heading, B check the dates and C reconcile all regional amounts to the published total. The requests are ABC and CAB. They can share A and B in that order. Sharing C instead places it after A and B for the first analyst and before them for the second, so neither of those other checks can also be shared.

Suppose each A or B costs one unit of work and each C costs seven. Costs add, even across requests, and an event used twice is paid for once.

| Choice | Performed checks | Count | Cost |
| --- | --- | ---: | ---: |
| Separate runs | ABCCAB | 6 | 18 |
| Share A and B | CABC | 4 | 16 |
| Share C | ABCAB | 5 | 11 |

Only AB can be shared as a pair. That forces one C before it and one C after it. A limit of four performances therefore forces the cost of 16. With room for five, the extra A and B save one expensive C. If C costs two, both orders cost six. Below two, the shorter order wins for positive costs.

The proof in section 2 also gives the least cost. Start from the cost of both full requests and subtract the greatest total weight of any common subsequence. Every shared position saves its own fixed positive cost, and the same construction realizes those savings. If opening the report once changes the cost of later checks, a fixed weight per label needs fresh justification. A second worker may change the finishing time even with exactly the same total work.

## 4. A conflict invisible in pairs

Add Z, a check of the reporting date. Now the three requests are XY, YZ and ZX. Each pair allows one performance per letter. For instance, XYZ serves the first two. All three together require X before Y before Z before X. With one performance per letter the last condition is impossible.

Permit a repeat. XYZX serves all three, so four is the minimum. The other shortest orders are YZXY and ZXYZ. To see why the list is complete, exactly one letter must repeat. If it is X, the single Y must precede the single Z. One X must come before Y and another after Z. Rotating the labels gives the other two cases.

For any proposed grouping of occurrences, first establish that the members of each group really can share one event. Draw an arrow from each group to the group that must follow it at the next step of a request. An arrow back to the same group already rules out that grouping.

A cycle would require an event to finish before it starts. In a finite diagram without a cycle, some group has no incoming arrow. Otherwise following predecessors would eventually revisit a group. Perform a group with no incoming arrow, remove it and repeat. This constructs a legal order when the arrows are the only remaining restrictions. It tests a proposed grouping. Another grouping can require fewer events or cost less.

## 5. What work survives a stop?

Suppose the three requests have started with X. The analyst who asked for XY now withdraws. YZ and ZX remain. The completed X cannot serve the last position in ZX because Z has yet to occur. The remaining order YZX takes three checks. Four will have been performed in total. Had the withdrawal arrived before work began, YZX alone would have sufficed.

Change only the withdrawing analyst. If ZX is withdrawn after that first X, the surviving requests XY and YZ can finish with YZ. That uses three checks in total, provided the first completion still qualifies and can be established. A saved number without evidence of when the check ran may answer a consultation question while leaving that first step unproved.

On return, establish which requests survived, which events finished in the required order, which uses they satisfied and whether the same inputs and permissions still apply. Count already incurred costs separately from the remaining choice. An unconfirmed write has its own outcome to establish. Even a complete sequence of successful inspections tells neither who may issue the new release nor who received it.

## Related reading

[Establish whether the input can be shared](02-Conditions-for-a-shared-read.md) · [Test alternatives under joint constraints](03-Alternative-routes-and-joint-constraints.md) · [Compare costs over repeated uses](../05-Reproducibility-and-cost/01-Equivalent-work-and-reuse.md)
