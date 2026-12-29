# Reading progress across devices

A person opens an assessment on a phone and later sees a reply on a tablet. A correction lies between those items. **The reply can be visible while the correction has never been displayed to that person.** A useful statement of progress specifies both the history to which it refers and what happened to each item.

The examples concern one participant using two intermittently connected devices. They assume no particular client or notification service. The numerical comparison holds only for one fixed ordered list of eligible items.

## Contents

1. Determine which claim a progress indicator supports.
2. Combine observations from two devices.
3. Count the cases in which a single position loses information.
4. Distinguish a hidden event from a missed delivery.
5. Reassess a correction after a permission change.

## 1. Different meanings of progress

Consider an original assessment at position one, a correction at two and a comment at three. The comment might quote an old amount, independently reach the new answer or simply request more detail. Its appearance supplies little evidence about how the correction reached this reader.

| Observation | Supported conclusion | Remaining question |
| --- | --- | --- |
| The source history was examined through three. | A scan covered a stated interval, given evidence of continuity. | Which items were eligible for this person? |
| A correction was eligible. | The selection rule included it at the relevant cutoff. | Was a delivery prepared or attempted? |
| Delivery was confirmed. | A named recipient endpoint or service accepted a particular item under its receipt terms. | Was the content displayed? |
| The content was exposed. | The relevant version was displayed under a stated visibility test on a device associated with this participant. | Was it understood? |
| The item was dismissed. | The specified attention rule was satisfied, perhaps by a bulk action. | Was the content even opened? |
| The participant acknowledged the correction. | There is a specific human act concerning that version, if the identity and subject are established. | Was a separate decision requested? |
| The participant answered a request. | A particular response was given. | Did the responsible authority accept it for the current subject? |

Opening a list that shows titles only is exposure to the titles. Bringing a screen to the foreground while a stale copy is visible is evidence about that copy. Neither supplies exposure to the corrected figures. A shared unread flag also has limited scope. Two people can have four distinct combinations of exposure to one item. A single bit can distinguish only two states.

## 2. A continuous prefix and isolated sightings

Let A and B be the positions exposed on the phone and tablet. Define p(A) as the greatest k such that every item from one through k appears in A. An empty set or a gap at one gives zero. The question is how much of the beginning has been exposed across the two devices, in either order. The answer is p(A ∪ B).

- With A = {1, 3} and B empty, the greatest position is three but the continuous prefix ends at one. The correction is missing.
- With A = {1, 3} and B = {2}, the individual prefix lengths are one and zero. Together the devices cover all three.
- Replace A by {1} in the second example. The two individual prefix lengths are unchanged. The combined prefix now ends at two.

The two prefix lengths alone cannot distinguish the last two histories. Their maximum is a lower bound because everything in either prefix is in the union. The greatest position ever displayed is an upper bound. An empty union has both bounds zero.

A compact position suffices if each device truly exposes a complete prefix of the same stable list with no gaps. The shorter prefix is then contained in the longer one. A deliberate instruction to dismiss everything through three can also be represented by one position under the same ordering. It answers a different question. Neither representation establishes that the items were seen in their original order.

## 3. All assignments for three eligible items

A device can display any subset of the three positions. Pair each of the eight phone subsets with each of the eight tablet subsets. Rows show the greater of the individual prefix lengths. Columns show the actual prefix across both devices.

| Greater individual prefix | Combined 0 | Combined 1 | Combined 2 | Combined 3 |
| --- | --- | --- | --- | --- |
| 0 | 16 | 0 | 0 | 0 |
| 1 | 0 | 12 | 2 | 6 |
| 2 | 0 | 0 | 7 | 6 |
| 3 | 0 | 0 | 0 | 15 |

For a check, exactly four subsets miss position one, six fail to cover both first positions and seven fail to cover all three. Squaring 4, 6, 7 and 8 and taking successive differences from zero gives the row totals. Each covered position can appear on the phone alone, tablet alone or both. The first gap is absent on both. Later positions are unrestricted. This gives column totals 16, 12, 9 and 27. In the column for two, just two arrangements split the first pair so neither device covers both.

Taking the greater prefix understates progress in 2 + 6 + 6 = 14 of the 64 histories. Taking the greatest position exposed anywhere overstates progress in 24. Indeed, a union with no holes has 1 + 3 + 9 + 27 = 40 assignments. All sixteen pairs where both devices individually show exact prefixes give the correct answer under both shortcuts. These counts describe the available histories. Estimating how often people encounter them would require observations of use.

## 4. Selection, delivery and display have different orders

Suppose an eligible view shows events 101 and 104. Both intervening events may lie outside its audience. Alternatively 103 may be a correction for this reader that was lost. Even consecutive numbers in a filtered view cannot prove that the correct events were selected. Evidence of the underlying interval and the applicable selection is needed. A verified scan can move through a whole page with no eligible items and no exposure at all.

Two other losses can look identical on a screen.

1. An initial view covers through position C. The continuation starts strictly after C + 1. The very next change is missing. Starting with overlap instead can repeat an earlier item. Resolving repeats requires knowing which item and version each appearance represents.
2. One accepted event at position C calls for two distinct deliveries. A page ends after the first. Continuing strictly beyond C skips the second. Treating every repeat of C as a duplicate can suppress it as well. A confirmation for the first destination says nothing about the second.

A client can also lose the reply to its acknowledgement. A pending local record can coexist with an accepted response elsewhere. Refreshing a list might recover the latest content while erasing the evidence needed to determine which earlier copy was shown.

## 5. The audience and the cost of precision

If a grant begins after event two, the new view may include older corrections or begin with future events only. Both policies permit the user to see three. Under a prospective grant the apparent gap may be correct. Under a retrospective grant a fresh view can fill it. Neither policy changes the historical evidence of what was displayed yesterday. Revocation can prevent another read even while an earlier exposure remains a fact.

Combining exposure records across devices assumes the same person, relevant version, eligibility rule and order. A changed position after a filter change can refer to a different item. A replacement at the same position can mean that the first version was seen and the correction was missed. Reconstruct the correspondence before combining the sets. When records have expired, the defensible answer may be an interval of possible progress.

Keeping individual display events or exceptions to a prefix can recover more history. It also retains information about participants, topics and timing. Even publishing the count of hidden items or a gap in internal numbering can disclose restricted activity. Hiding the numbers reduces one disclosure while leaving titles, timing and counts to check. The evidence needed to clear a reminder can be much smaller than the evidence needed to establish that a specific person acknowledged a particular correction.

## Related articles

Compare [suspension and offline drafts](01-Suspension-and-offline-drafts.md), [delayed notices and permission](../02-Constrained-participation/01-Delayed-notices-and-current-permission.md) and [the scope of a bounded view](../../04-Desktop/02-Feedback-and-error-recovery/02-Coverage-of-a-bounded-view.md).
