# Text and selection against changing backgrounds

**Both names can be easy to read while the selection is almost invisible.** One comparison concerns the letters against the row. Another concerns the row against its surroundings. A third question is whether the distinguishing mark actually identifies the subject of the next action.

Consider an analyst looking at two attempts to calculate the same quarter. This article uses an invented display and explicit numerical tests to isolate the three questions. The tests describe nominal colours. They establish neither accessibility of a particular display nor the authority to perform an action.

## Contents

1. Identify what the next action would affect.
2. Compare the label, the fill and the adjacent surface.
3. Find out when a single mark cannot work.
4. Repeat the check with colour and movement removed.

## 1. Two attempts with the same title

Both entries say *June comparison*. Attempt 17 used the first edition. Attempt 18 is checking a correction. The details still describe 17. Keyboard focus has moved to 18. A button at the bottom would start a fresh calculation with the current parameters.

| Question | Evidence that would answer it | What can mislead |
| --- | --- | --- |
| Which attempt am I inspecting? | The selected entry and details agree on attempt and edition. | An outline follows focus as the reader moves down the list. |
| Where will a keyboard action go? | The focused control and the action assigned to it are identifiable. | A filled row continues to show the earlier selection. |
| Which attempt would a cancellation concern? | The cancellation control names or unambiguously refers to one accepted attempt. | A moving indicator is visible on the neighbouring row. |
| Can I act on it now? | A current decision for this actor, action and subject. | A previously available control remains on screen. |

The distinction depends on the interaction. A list can make every focus change select an item. A reader can then use one mark for both states while that rule holds. Try moving focus into the details or removing the selected row. If the two states can now differ, a single unexplained mark leaves the reader guessing.

Even a perfectly distinct badge can lose identity. Suppose 64 authors have the same initial and eight badge colours are used eight times each. There are 64 × 63 / 2 = 2,016 unordered pairs. Of these, 8 × 8 × 7 / 2 = 224 agree on both cues. The collision count concerns that encoding alone. A full name can separate many pairs. For repeated work by one author, even the full name leaves the attempt unresolved.

## 2. Three comparisons on one row

Take luminance as a number from 0 for black to 1 for white. All values here are already on a linear scale. For a pair of opaque surfaces divide the larger luminance plus 0.05 by the smaller plus 0.05. Assume this exercise calls for at least 4.5 for ordinary text and 3 for a mark used alone to distinguish a state. Compare before rounding.

Use a label at 0.15, a selected fill at 0.85 and a surrounding panel at 1.

| Pair | Calculation | Finding under these assumptions |
| --- | --- | --- |
| Label on the panel | 1.05 / 0.20 = 5.25 | The unselected name passes. |
| Label on the fill | 0.90 / 0.20 = 4.50 | The selected name just passes. |
| Fill against the panel | 1.05 / 0.90 ≈ 1.17 | The fill alone fails as the selection mark. |

Change only the fill to 0.8492. The selected label now gives 0.8992 / 0.20 = 4.496. Reporting 4.50 to two places would conceal the failed comparison. A darker fill might improve separation from the panel while making the lettering harder to distinguish.

A text value, a background value and a border value therefore need their actual neighbours. The combination can change again under focus, emphasis, an overlay or a substituted theme. A transparent layer requires the resulting surface before the comparison. A list of colour names or a successful preview on white supplies no such result.

## 3. Can one outline cover every background?

Suppose a single opaque mark can appear against black, white or a grey surface of luminance 0.18. Its own luminance is x. The threshold is 3 against each possible neighbour.

- Against black, (x + 0.05) / 0.05 must reach 3, so x must be at least 0.10.
- Against white, 1.05 / (x + 0.05) must reach 3, so x can be at most 0.30.
- Against grey, a darker mark needs x at most 0.23 / 3 − 0.05, about 0.0267. A lighter one needs x at least 3 × 0.23 − 0.05 = 0.64.

The first two conditions leave the interval from 0.10 to 0.30. The third excludes that entire interval. Testing only the two extremes would miss the failure.

**Even the best compromise falls short.** Add 0.05 to all luminances. The three backgrounds become 0.05, 0.23 and 1.05. A mark between adjacent values a and b has ratios y / a and b / y, where y = x + 0.05. The third background is farther away in ratio. The two nearest ratios multiply to b / a. Their smaller value is largest when they are equal, at y = √(ab).

In the lower gap the best minimum is √(0.23 / 0.05) ≈ 2.145. In the upper gap it is √(1.05 / 0.23) ≈ 2.137. The two gaps exhaust the available range. The problem is the demand for a single value across all three contexts.

Separate light and dark marks can fit different surfaces. They require a reliable choice of context. A two-part edge needs enough visible space and a fresh check of the actual adjacencies. An explicit *Selected* label can carry the distinction in words. It also needs space and sufficient contrast.

## 4. A static reading

Remove colour and motion. In the example, try reading *Selected · attempt 17 · first edition* in the details and *Attempt 18 · correction under review* in the second row. Move focus to the second row and then out of the list. Check which control is focused and which attempt the details still describe. Compare a preview of a running indicator with a report that names an accepted job.

Repeat with longer labels and larger text. A marker can survive while the edition disappears beyond the visible area. A spoken description can name the row while leaving out selection. Check the effective output, including keyboard navigation, clipping and the order in which changes are announced. A calculation over nominal values cannot answer those questions.

A shared set of names for selection, focus and warning can make these checks easier across clients. It still needs a rule for each combination, including a system override. Independent native controls can fit their local environment better, at the cost of checking the same distinctions separately. A setting that follows the system and an explicit choice of today's colours can look identical until the system changes. Test that transition and a return to a readable choice before drawing a conclusion about restoration.

If the selected edition is no longer available, a remembered label can explain the earlier view. It cannot confer current access or transfer a pending action to another attempt.

## Related reading

- [Selection and the scope of a preview](01-Selection-and-preview-scope.md) follows the meaning of a cell through a change in layout.
- [Restored choices and effective settings](03-Restored-choices-and-effective-settings.md) distinguishes a preference from what takes effect.
- [Reading position after a refresh](../02-Feedback-and-error-recovery/07-Reading-position-after-a-refresh.md) asks whether the qualification is still in view.
- [Delayed notices and current permission](../../05-Mobile/02-Constrained-participation/01-Delayed-notices-and-current-permission.md) follows a decision after access changes.
