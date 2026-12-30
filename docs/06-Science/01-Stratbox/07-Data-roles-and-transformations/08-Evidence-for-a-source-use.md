# Which source supplied the amount?

**A list of the right files can support two different accounts of a calculation.** Even a record of every pair of series, issue and role can leave the actual contribution uncertain. A correction can then change either the sum or just the check on that sum.

Consider an analyst reopening a two-month total. The examples below use invented publications, exact amounts and explicitly limited sets of possibilities. They show which extra facts resolve a dispute, including one case in which the amount can be recovered while the applicable instruction remains unknown.

## Contents

1. Trace one correction through two possible calculations.
2. Test the strength of a match on several fields.
3. Recover the missing relation from counts and one known use.
4. Read a scale when two instructions are visible.
5. Decide what to retain and what to reconsider.

## 1. One correction, two calculations

Two series, A and B, report the same kind of monthly flow for the same population. Each has one January issue and one February issue. The analyst used one figure per month in the total and the other to check agreement. Either source was eligible in either month. All four figures read 12 million. The total is 24 million and both comparisons agree.

A colleague recovers the exact files and three complete summaries. Each series occurs in each month once. Each series contributes once and checks once. Each month has one contribution and one check. Here are two histories that fit every entry in every summary.

| Series and issue | History L | History R |
| --- | --- | --- |
| A, January | Contribution | Check |
| A, February | Check | Contribution |
| B, January | Check | Contribution |
| B, February | Contribution | Check |

A revises January from 12 to 15 million. Reapply the original assignments to the new figures. In L the new sum is 15 + 12 = **27 million**. In R it remains 12 + 12 = **24 million**. January now fails the agreement check by 3 million in both histories. If agreement is required for release, neither new sum is ready to issue. The earlier calculation on its original evidence still gave 24.

The missing fact is a **joint use**. Did A's January issue contribute to this result? Knowing that A contributed somewhere, that January had a contribution and that A supplied a January figure supports either answer. Even a record showing that a reader opened the January file fits both histories.

## 2. How strong is a match?

Suppose a reviewer wants to establish the presence of the triple (A, January, contribution). First set aside the rule of one contribution and one check per month. Consider any subset of the eight possible triples from two series, two issues and two roles. Each triple can occur at most once. Assume the record is complete for this calculation and every recorded use is genuine. There are 2⁸ = 256 subsets, including the empty one.

| Acceptance test | Subsets that pass | What still fits the test? |
| --- | ---: | --- |
| Each requested field occurs somewhere | 218 | Only a check for A in January and a contribution from B in February |
| Each of the three requested pairs occurs somewhere | 144 | History R |
| The specific triple occurs | 128 | History L, possibly with further uses |
| The specific triple occurs and all uses match it | 1 | Only that triple |

To verify the first count, 16 subsets omit A entirely because only four triples remain available. The same count holds for omitting January or the contributing role. Omitting two requested fields leaves two available triples and four subsets. Omitting all three leaves one possible triple and two subsets. Hence 256 − 3 × 16 + 3 × 4 − 2 = 218.

Exactly half the subsets contain the requested triple. With it missing, three other triples are compulsory to pass all the pair checks. They are A's January check, A's February contribution and B's January contribution. The other four triples are free. This gives another 2⁴ = 16 passes and explains the count of 144. The numbers describe possible arrangements. They give no estimate of the frequency of mistakes in a collection.

The strongest test in the table would reject a perfectly valid two-month calculation. When **one use** must meet several conditions, test them together. When **two uses** are required, test each assignment and the relationship between them. For the monthly sum, two entries for January cannot supply February. For a comparison of revisions, a second reference to the same revision cannot establish a second, distinct revision.

## 3. What complete pair counts can recover

A summary that says how often **each** pair occurred is stronger than the three yes-or-no questions in section 2. For the binary model it almost reconstructs the whole history. The exception is exactly the two arrangements in section 1.

For each possible triple write 1 if it occurred and 0 otherwise. Take two histories with equal pair counts and subtract their entries at each triple. Fix A and January. The differences at contribution and check must sum to zero, since both histories have the same count for A in January. The same rule holds when fixing any other pair.

Start at A, January, contribution. Changing just the series, month or role flips the sign of the difference. One can reach every entry by such changes.

- If the initial difference is zero, every difference is zero. The histories are identical.
- If the initial difference is 1, all eight differences are forced to be 1 or −1. A difference of 1 requires an entry of 1 in the first history and 0 in the second. A difference of −1 reverses them. This gives L and R exactly.
- Starting at −1 exchanges their names.

So the 256 possible histories yield 255 distinct lists of complete pair counts. For the disputed list, **one reliable statement about one actual use** settles all eight entries. For example, a retained calculation showing A's January issue as the first summand selects L.

This shortcut assumes complete counts for all three kinds of pair, two choices per field, binary use and one identified calculation. With repeated uses a difference of 1 could arise from 2 and 1 as well as 1 and 0. With three series a zero sum along a line can leave two unknown entries. Keep the actual assignments when those assumptions cannot be recovered.

## 4. Which scale applies?

In a separate example the analyst knows which file supplied a summand. Its source gives an exact amount as the numeral 12. An older layout takes the scale from the top of the sheet and a newer layout takes it from a lower heading. Both instructions can be present because the other one applies to a different block. A mark identifies the layout. The only possible scales are units and thousands of the same currency.

If the upper instruction says units and the lower says thousands, an unread mark leaves **12 or 12,000** possible. Choosing the first readable heading could give the wrong amount. If both say thousands, the amount is 12,000 under both layouts. The analyst can quote the amount on those assumptions and still be unable to cite the governing heading.

Each of the three fields has two possible readings or can be unread. The 27 descriptions fall into three groups.

| Evidence available | Descriptions | What follows |
| --- | ---: | --- |
| Mark read and selected scale read | 2 × 2 × 3 = 12 | Both the amount and its governing heading are known. The unused scale can be in any state. |
| Mark unread, both scales read and equal | 2 | Only the amount is settled. |
| All other descriptions | 13 | Both amounts remain possible. |

For the last row, six descriptions have a known mark and an unread selected scale. The other seven have an unknown mark and lack two equal known scales. Each allows at least one choice yielding units and another yielding thousands.

**How many fields must a reviewer inspect?** Assume that every requested field can be read accurately from the same edition for one unit of effort. Read the mark and then the heading it selects. Two inspections always suffice. One cannot suffice in general. A mark alone gives no scale, and a single heading might apply to the other block.

A fixed list of two fields chosen before seeing either answer cannot guarantee the amount. Omit the mark and the two scales might differ. Omit either heading and the mark might point to it. A fixed list therefore needs three fields. This saving in inspected fields can disappear in elapsed time if all three are available in one transfer and the second visit takes longer.

The argument assumes exactly two applicable layouts and truthful observations. An unknown third convention defeats the list. Two binding declarations of different layouts for the same issue leave a conflict. Treating a conflict as a missing mark could make a damaged issue appear acceptable merely because the printed scales agree.

## 5. What follows the table

A stable table name, date and scale can identify a compact set of observations. If every amount has the same scale, the name or a shared definition can convey it once. If scales differ between blocks, the reader needs their association with the blocks. A uniform new name after a merge can destroy that distinction.

A file can contribute to one calculation and check another. Its role belongs with the particular calculation and its inputs. An identified contribution can be recorded separately from the rows. A common rule can also suffice when its application to the exact inputs is established and exceptions are recoverable. A preferred source in a catalogue alone cannot establish what an earlier analyst did.

After a correction, trace the first changed use. A changed summand calls for recomputation. A changed check can reopen release even when the sum stands. A changed layout rule can require rereading the original before either step. Where the relation is lost, retain the alternatives and their consequences. A recipient allowed to see only the total may need a qualified confirmation from someone able to inspect the inputs.

## Related reading

- [Compact records and table identity](07-Compact-records-and-table-identity.md)
- [Evidence for using a table in another calculation](01-Evidence-for-another-calculation.md)
- [Conditions for a shared read](../08-Goals-and-result-evidence/02-Conditions-for-a-shared-read.md)
- [Evidence for the selected treatment](../10-Methodology-and-evidence/02-Evidence-for-the-selected-treatment.md)
