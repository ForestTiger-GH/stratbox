# Reading position after a refresh

**Keeping the same scroll value can put a different sentence at the top.** Even preserving the same entry can lose the qualification that matters. First decide whether the reader wants to continue at a particular passage, keep it somewhere in view or follow the newest activity.

The example below fixes the words and varies the space above them. It then changes the layout inside the entry and finally the evidence itself. The dimensions are invented. The counts compare rules under stated conditions, without any assumption about the frequency of those conditions in use.

## Contents

1. Locate a qualification in a short history.
2. Compare five ways to return.
3. Check what happens when the same message wraps.
4. Distinguish an interrupted return from a change of subject.

## 1. The sentence that qualifies a figure

An analyst is checking attempt 17, an earlier June comparison. Its first line says *Difference +10*. The next begins *Valid for the first edition*. The reader wants to compare this qualification with a later correction.

Measure all distances down from the start of the history. Use the same unit throughout. A position at the upper edge is visible and one at the lower edge is outside.

| Part of the history | Height | Start before the refresh |
| --- | ---: | ---: |
| Earlier request | 90 | 0 |
| Earlier response | 120 | 90 |
| Entry for attempt 17 | 60 | 210 |
| Later material | 240 | 270 |

The view is 150 units high and starts at 240. The first point of the qualification lies 30 units into the entry, exactly at the top. We track this point. Seeing it need not mean the whole sentence fits.

Each of the first two heights can shrink by 30, stay the same or grow by 30. An older item of height 60 can appear before them. The 3 × 3 × 2 = 18 combinations leave the subject and everything inside it unchanged. The shift of the qualification is the sum of the two height changes and any insertion.

| Shift | −60 | −30 | 0 | 30 | 60 | 90 | 120 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Without insertion | 1 | 2 | 3 | 2 | 1 | 0 | 0 |
| With insertion | 0 | 0 | 1 | 2 | 3 | 2 | 1 |
| Total | 1 | 2 | 4 | 4 | 4 | 2 | 1 |

If the request grows by 30 and nothing else changes, the view still starts inside attempt 17 at 240. The qualification has moved to 270. If the request shrinks by 30 instead, the entry now ends exactly at 240. The first visible point belongs to the later material.

## 2. Compare the return rules

Let the adjustment be how far the top moves down from 240. Subtract the adjustment from the shift to find the distance d of the qualification from the new top. A negative d places the point above the view.

- The exact point is at the top when d = 0.
- The top lies in the same entry when −30 < d ≤ 30. The entry begins 30 units before the point and ends 30 after it.
- The point is visible when 0 ≤ d < 150.

All five rules below fit within the available scroll range in all 18 cases. The last column gives the largest absolute distance between the point and the top, in the same units as the heights.

| Return rule | Exact point at top | Top in same entry | Point visible | Largest distance |
| --- | ---: | ---: | ---: | ---: |
| Keep 240 | 4 | 8 | 15 | 120 |
| Always move down 30 | 4 | 8 | 11 | 90 |
| Add the height of the insertion alone | 6 | 10 | 12 | 60 |
| Locate the entry and move 30 into it | 18 | 18 | 18 | 0 |
| Follow the new end | 0 | 0 | 0 | 120 |

For the first rule the top remains in the entry only at shifts 0 and 30. The point is visible at every nonnegative shift. For the third rule the insertion cancels out. In each half of the example there are three zero sums, two sums of 30 and one of 60. All six put the point in view. Only the first five put the top inside the entry.

**A smaller worst error can hide the sentence more often.** A constant adjustment must accommodate both −60 and 120. At least one extreme is at least 90 units away. Their midpoint, 30, attains this bound. Yet it moves the point above the top in the four cases with zero shift, reducing visibility from 15 cases to 11. The choice of loss changes the preferred answer.

Following the end puts the top at the new total height minus 150. The point is 30 + 240 = 270 units from the end, so it is always 120 above the new top. That rule is an excellent match for a different task, watching the latest activity. A count of new entries cannot tell us whether the reader changed tasks.

## 3. A wider window and a narrower message

Locating the entry costs a lookup and requires an unambiguous match after the layout settles. Preserving 30 units inside it works only while the passage stays there.

Consider a long message whose allowed width is the whole part of 84% of the available space below 640 units and 72% from 640 up to 899. For this example no other limit binds. At 639 the allowance is 536. At 640 it falls to 460.

Place two words of width 245 each with a gap of 10 before the qualification. The pair needs 500 units on one line. Under ordinary wrapping at the gap, it fits in 536 and breaks into two lines in 460. With a line height of 30 the qualification now begins 60 units into the same message. A stored offset of 30 leads to the second word.

A more precise return can use the passage itself and a position within the visible area. That costs a way to distinguish repeated text and to map it to the new layout. When the exact position is unreachable near a boundary, a visible passage may suffice. A reader comparing two adjacent values may need both in view. If the passage has been edited, first establish what the new words mean.

## 4. After the reader changes direction

Imagine that the reader asks to see the newest activity, then selects the qualification again while the first movement is pending. A delayed request to reach the bottom can still finish last. The final coordinate records where the display ended. The latest deliberate selection is better evidence of where this reader wanted to go.

Compare two static alternatives. One keeps the passage and announces later activity separately. The other follows the end and offers a return to the last identified passage. The first can obscure a new warning. The second can interrupt a comparison. Remove motion entirely and check whether the active subject, pending request and actual destination are still distinguishable.

A recovered note about the first edition still qualifies attempt 17. Attempt 18 might have the same title, the same words or even the same amount. If a replacement has an uncertain identity, show the uncertainty in the reading. If access has expired, stop before exposing the old passage. A remembered position cannot supply permission or establish which edition a reader previously saw.

## Related reading

- [Text and selection against changing backgrounds](../01-Analytical-interaction/08-Text-and-selection-against-changing-backgrounds.md) separates focus from selection.
- [Delayed feedback and local history](01-Delayed-feedback-and-local-history.md) follows an answer after two changes of focus.
- [Coverage of a bounded view](02-Coverage-of-a-bounded-view.md) examines a missing entry even when a page appears complete.
- [What a progress indicator measures](08-What-a-progress-indicator-measures.md) tests the other attempt's claim about completion.
- [Reading figures and their qualifications together](../01-Analytical-interaction/10-Reading-figures-and-their-qualifications-together.md) finds every position that shows the complete comparison.
