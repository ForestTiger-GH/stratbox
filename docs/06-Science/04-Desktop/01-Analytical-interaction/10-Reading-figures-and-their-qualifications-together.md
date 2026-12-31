# Reading figures and their qualifications together

An analyst checks two monthly balances and the amount that entered the total when coverage changed. Every pair of figures fits on the screen. Every repeated figure agrees. The analyst calculates a fall of 2 million. **The portfolio grew by 2 million in every edition the analyst actually consulted.**

Two questions explain the discrepancy. Can the three figures be seen together? Do they belong to the same comparison? The example uses invented balances and a simple scrolling document. It also shows when two separate readings are sufficient.

## Contents

1. Calculate the change for the same group of branches.
2. Locate the three figures in a five-line view.
3. Determine when checking pairs is enough.
4. Trace a reversal through three editions.
5. Choose the evidence required for the review.

## 1. The change for the original branches

A monthly report contains these lines. All balances are exact, in millions of the same currency, at the end of the month.

| Document line | Meaning | Amount |
| --- | --- | ---: |
| 10 | May loans at the original branches | 98 |
| 11 | June loans at all branches now covered | 104 |
| 12 | Of the June total, loans at branches added to coverage in June | 8 |

Assume the original branches remain in scope. The additional branches are disjoint from them. There are no other changes of definition or allocation.

On the figures shown, the total rose by 104 − 98 = 6. The original branches account for 104 − 8 = 96 in June. **Their balance fell by 2.** An addition of 4 instead of 8 would give a rise of 2 for the same branches. The line that explains coverage can decide the sign. Neither change measures the volume of new lending during June.

## 2. Which lines fit?

The document has 22 lines. The view holds five whole lines at a time. Number its slots from 1 at the top to 5 at the bottom. A floating toolbar covers slot 3 across the full width. It stays there while the document scrolls underneath it. Assume each figure and its full label occupy one line. There is no second copy on screen.

Let *t* be the document line in slot 1, even if that slot is covered. The legal values are 1 through 18. With slot 3 covered, a reader sees *t*, *t* + 1, *t* + 3 and *t* + 4.

| Top line | Slot 1 | Slot 2 | Slot 3 | Slot 4 | Slot 5 | Visible part of the comparison |
| ---: | ---: | ---: | --- | ---: | ---: | --- |
| 10 | 10 | 11 | Covered | 13 | 14 | May and June totals |
| 9 | 9 | 10 | Covered | 12 | 13 | May total and addition |
| 8 | 8 | 9 | Covered | 11 | 12 | June total and addition |

All three pairs can be checked. The longest uninterrupted space is two lines. **There is no position with all three consecutive lines visible**, even though four slots are clear.

Move the control to slot 1. Exactly the same area is covered. Now slots 2 through 5 form a continuous space. The three lines fit with the top at 8 or 9. If the last label wraps onto line 13, only 9 works. If a fixed footer also covers slot 5, even that position fails. These calculations concern the new line numbers after wrapping. If an earlier paragraph changes height too, locate the entries again first.

## 3. When pair checks suffice

Start with one uninterrupted band of visible slots, from *p* through *q* inclusive. A required passage occupies consecutive document lines *a* through *b*. The passage fits in full for any legal top *t* in this range.

**b − q + 1 ≤ t ≤ a − p + 1**

The first bound keeps the end of the passage above or at the last usable slot. The second keeps the start at or below the first usable slot. Restrict this interval to legal scroll positions. A long label or a passage near the document boundary can have no feasible position. For instance, if slot 1 is covered, line 1 can never move down to slot 2 without space to scroll above the document.

For the wrapped example, slots 2 through 5 are usable. The first amount on line 10 permits tops 6 through 9. Line 11 permits 7 through 10. The full qualification on lines 12–13 permits 9 through 11. Only 9 belongs to all three intervals.

**With one fixed band, individually feasible passages that fit in every pair also fit together.** Take the largest lower bound and the smallest upper bound. If they came from the same passage, that passage already fits. Otherwise the two passages supplying them have a common position by assumption. In either case the largest lower bound is at most the smallest upper bound. Any legal top between them works for all the passages.

With several bands, work out the possible tops for a passage in each band and combine those alternatives. Keep only the tops that work for every required passage. The middle control in section 2 leaves a different gap for each required line.

| Line | Possible tops |
| ---: | --- |
| 10 | 6, 7, 9, 10 |
| 11 | 7, 8, 10, 11 |
| 12 | 8, 9, 11, 12 |

The gap in each set matters. Replacing the set by its lowest and highest values would falsely admit 8, 9 and 10 as common positions.

There is no fixed group size that makes this shortcut safe for all split views. Consider *n* consecutive required lines, with *n* at least two. Give the window 2n − 1 slots. Cover slot n. Leave at least *n* − 1 extra document lines on either side. To show any proper subset, put one omitted line behind the control. Every other required line fits above or below it. Yet neither band can contain all *n* consecutive lines. Even checking every group of *n* − 1 misses the obstruction.

## 4. A change of sign between visits

Return to the three positions in section 2. The report can be revised between visits. Each visit uses one complete edition. Suppose the analyst sees only the indicated pair and has no reliable edition identifier.

| Visit and top | May | June | Added in June | Figures seen | Change for original branches in that edition |
| --- | ---: | ---: | ---: | --- | ---: |
| First, 10 | 98 | 104 | 4 | May 98, June 104 | 104 − 4 − 98 = +2 |
| Second, 9 | 98 | 108 | 8 | May 98, addition 8 | 108 − 8 − 98 = +2 |
| Third, 8 | 94 | 104 | 8 | June 104, addition 8 | 104 − 8 − 94 = +2 |

May agrees between the first and second visits. June agrees between the first and third. The addition agrees between the second and third. All the visible pairs are also exactly what the analyst would have seen by staying on the single edition in section 1.

That single edition gives −2. Each of the three editions here gives +2. The visible pairs alone leave the direction open. Scrolling back once more can repeat the problem if a further revision is possible.

## 5. Evidence for the review

If the question is whether the analyst can reconstruct the change, **two readings of one established edition suffice**. With the middle control in place, take the top to 10 and then 8. The first view supplies the two totals. The second supplies the June total and the addition. The repeated total is a useful check. Evidence linking both readings to the same edition is what excludes the three-visit example.

A retained, authorized copy of the complete issue can supply that link. So can evidence that the relevant facts stayed fixed throughout the readings. If the task calls for all terms to be visible at once, use the common-position test separately. Even a single screen can combine fields refreshed at different times.

| Review question | What to check |
| --- | --- |
| Can I read the derivation together? | Include the labels, unit, period, scope and required figures. Recalculate their positions after a change of width, text size or overlays. |
| Can I check it across views? | Establish the same issue or unchanged relevant facts. Keep the correspondence between amounts and labels across the visits. |
| Can I rely on a shorter extract? | A qualified change alone may answer a request for the result. Checking the subtraction independently needs the underlying amounts. |
| Can I act on the result now? | Identify the intended action, the actual subject, the applicable edition and current permission. An earlier review may concern a different request. |

A frozen heading can keep the issue visible while costing a line of space. A separate detail view can reveal a long qualification while hiding the amount. An equivalent spoken or exported account has its own order and access conditions. The slot calculation applies only to the stated fixed layout. It cannot establish what a person noticed or understood.

## Related reading

- [Selection and the scope of a preview](01-Selection-and-preview-scope.md) follows the meaning of a cell through a change in layout.
- [Reading position after a refresh](../02-Feedback-and-error-recovery/07-Reading-position-after-a-refresh.md) locates a particular sentence after earlier material moves.
- [Account counts across a change of definition](../../01-Stratbox/03-Comparability-and-geography/07-Account-counts-across-a-definition-change.md) examines a change in coverage when a required count is missing.
- [Reading an edition during replacement](../../01-Stratbox/06-Release-and-receipt-evidence/02-Reading-an-edition-during-replacement.md) tests whether several retrieved reports belong together.
- [Resuming a decision from a compact record](../../05-Mobile/02-Constrained-participation/02-Resuming-a-decision.md) distinguishes a historical answer from a fresh decision.
