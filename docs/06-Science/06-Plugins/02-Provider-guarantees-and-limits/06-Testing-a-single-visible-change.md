# Did all five files change at once?

**A confirmed delivery and five correct files can coexist with evidence that the files became visible in stages.** Under the assumptions below, the timing of reads requires at least two separate changes. It even tells us which files had to change together if there were exactly two. One file remains undecided.

The question concerns a provider's promise to readers of five names at a destination. A transfer might fulfil a narrower promise, such as storing one package, while the files extracted from it change separately. Identify the view covered by the promise before using the test.

## Contents

1. Distinguish a correct final edition from a single change.
2. Recover the possible time of each change.
3. Find the fewest changes consistent with the reads.
4. Ask how much evidence would have to be wrong.
5. Check clock assumptions and the limits of a positive result.

## 1. One correction and five files

An analyst compares second-quarter lending with a benchmark of 150 million. Under one comparable cumulative basis, March and June totals of 100 and 260 million give 160 million for the quarter. A verified correction increases March to 130 million. June remains 260 million on the corrected basis. The quarter falls to 130 million and the comparison changes from 10 million above the benchmark to 20 million below it.

The provider replaces five files. A contains the March total, B the quarter, C the difference, D the briefing sentence and E the source note. All five have distinguishable old and new contents. At the end, every file agrees with the corrected edition. The recipient confirms the delivery.

Suppose the additional promise is an **atomic change** at these five names. There must be a single instant before which all five return the old edition and after which all five return the new one. Each read samples the current contents of its name at one instant during the call. A reader who starts before the change and finishes afterwards can collect a mixture even under this promise.

Stronger evidence would be a completed read of the new total **before** the start of a call that still returned the old briefing. We can test that possibility without knowing the precise instant at which either read sampled its file.

## 2. What the call times imply

Use a common continuous clock in seconds. Each change occurs strictly between 0 and 10. Each name changes once, from old to new. There are no other writes, cached results, pinned earlier editions or missing names. A call samples strictly after its start and strictly before its finish. No sample coincides with a change. Several files may change together. For overlapping calls, any such sampling times consistent with the returned contents are possible. Separate calls need not sample together.

Two calls per name return the old and new contents respectively. An entry such as (1, 3) means the call started at 1 and finished at 3. Parentheses in the last column exclude both endpoints.

| File | Call returning old | Call returning new | Possible time of change |
| --- | --- | --- | --- |
| A · March total | (1, 3) | (2, 4) | (1, 4) |
| B · Quarter | (2, 4) | (3, 6) | (2, 6) |
| C · Difference | (4, 6) | (5, 7) | (4, 7) |
| D · Briefing | (6, 8) | (7, 9) | (6, 9) |
| E · Source note | (3, 6) | (4, 7) | (3, 7) |

The old read of A must have sampled before A changed. The change must therefore be later than **the start** of that call, 1. A could already have changed by the time the call finished. The new read requires the change to precede **the finish** of that call, 4. A change at 3.5 works. The first call can sample at 2.5 and the second at 3.75. Treating a call's start or finish as its exact observation time could wrongly rule this out.

With any finite number of calls, start with the allowed delivery window. For each file raise the lower bound to the latest start among its old reads and lower the upper bound to the earliest finish among its new reads, keeping the original bounds if tighter. A missing kind of read adds no restriction.

These constraints suffice. For any change strictly between the bounds, each old call has some time inside it before the change and each new call has some time after it. Choose a sample in each of those parts. Each part has positive length, so finitely many exact ties can be avoided.

If a file's lower bound reaches or exceeds its upper bound, investigate that file first. For example, a new copy of A returned by 4 and an old copy of **A** from a call starting at 6 contradict the one-way change for A itself. Giving the other files more change times cannot fix it.

## 3. How many different times are necessary?

A single change is possible if the latest lower bound is strictly earlier than the earliest upper bound. Here that would require a time after 6 for D and before 4 for A. This rules out one change. Even B and D alone rule it out. Their windows touch at 6 but neither includes it.

Two times suffice. Change A and B at 3.5, then C and D at 6.5. The source note E can change at **either** time. Each choice permits all ten calls and the same final confirmation.

If there were exactly two times, the pairs above are forced. A must precede D. B cannot join D, and C cannot join A. This leaves just two groupings.

| First change | Second change | Which version of the note accompanies the first change? |
| --- | --- | --- |
| A, B, E | C, D | New |
| A, B | C, D, E | Old |

There is no evidence here that the provider used the minimum. For example, change A, B, E, C and D at 2, 3, 4, 5 and 7 respectively. Every change fits its own window and all five times differ.

### A minimum for any number of files

Take a finite set of nonempty open windows under the same assumptions. Allow any subset of the files to change together.

1. Find the earliest end among the remaining windows. Call it *b*.
2. Group all remaining windows that start strictly before *b*. Choose one time between the latest start of this group and *b*, for example their midpoint.
3. Remove the group and repeat until no windows remain.

Every member of the group ends at or after *b*, so the chosen time fits all of them. To see why fewer times are impossible, keep one window ending at *b* as a witness each round. The next round contains only windows starting at or after *b*. The witness windows are therefore pairwise disjoint. Each needs its own time. The construction uses exactly that many.

The procedure supplies one possible grouping. In the example it assigns E to the first group. The second row of the table shows why that assignment alone cannot tell an investigator when the note changed.

## 4. Could one faulty file history explain the disagreement?

Suppose the timing evidence for one file may be wholly unreliable. Allow that file to change at any time in the delivery window, keeping all other evidence fixed. Could the provider still have changed everything at once?

No. A and C have disjoint windows, as do B and D. Removing one file's timing evidence leaves at least one of these two contradictions. Removing two can suffice. Set aside A and D. The remaining windows for B, C and E all contain 5.

In general, count how many windows contain each candidate instant. If the largest count is *m* among *n* files, at least *n − m* file histories must be set aside to admit one change. At the best instant the *m* compatible histories can all be kept, which proves the bound is attainable under this error model. For open windows it suffices to check a point between each consecutive pair of distinct endpoints. At an endpoint, any window containing it also contains nearby points on both sides.

Here the largest count is three. At 3.5 the three files are A, B and E. At 5 they are B, C and E. At 6.5 they are C, D and E. This test neither identifies a faulty file nor authorises discarding any record. A single faulty clock can affect several histories together.

## 5. What can change the conclusion?

A common offset applied to the entire timeline preserves every overlap. Now suppose A and B were timed by one clock, C and D by another, and E by a reference clock. Allow each of the first two clocks its own constant correction of up to two seconds in either direction. Keep the delivery window on the reference clock.

Add two seconds to all calls for A and B and subtract two from all calls for C and D. The five change windows become (3, 6), (4, 8), (2, 5), (4, 7) and (3, 7). They all contain 4.5. A single change is now possible. Zero corrections are also allowed, so a single change remains unproven. Applying these opposite corrections to readings from one clock would be invalid.

Even perfect clocks cannot turn compatibility into proof. With those corrected windows all five changes could be at 4.5, or at five different instants strictly between 4 and 5. A single observation of the full edition after delivery cannot separate the histories. More tightly timed reads can reveal a contradiction. They also cost calls and can affect timing. A finite sample with no contradiction leaves other histories untested.

Check whether the calls read the promised view. An earlier selection, a delayed replica, an unchanged file, a second writer, rollback, rounded times or a required common snapshot can invalidate the reasoning. In particular, a reader pinned to an earlier edition can legitimately return old content after another reader has seen new content. If those alternatives remain open, the evidence challenges the combined assumptions. It does not by itself identify a failing component.

## Related reading

[Reading an edition during replacement](../../01-Stratbox/06-Release-and-receipt-evidence/02-Reading-an-edition-during-replacement.md) · [A transfer with a lost reply](01-Replacement-after-an-interrupted-transfer.md) · [Attribution of acknowledgements](05-Attribution-of-acknowledgements.md) · [Eligibility at the time of use](../01-Substitutability-and-trust/03-Eligibility-at-the-time-of-use.md)
