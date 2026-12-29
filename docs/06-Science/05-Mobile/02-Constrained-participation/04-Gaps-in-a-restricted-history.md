# Gaps in a restricted history

A phone receives items 40 and 43. The participant cannot see 41 or 42. A colleague concludes that two private decisions were made while the phone was offline. Another says that two messages went missing. **The gap alone establishes neither conclusion.** What the reader can infer depends on how positions are allocated, which events belong in the view and how completely the device received it.

A restricted history can be correct for its intended audience while revealing more about excluded activity than intended. Conversely a view designed to conceal activity still needs a way to establish coverage for the person entitled to use it.

## Contents

1. Establish what the two numbers measure.
2. Bound the number of hidden events.
3. Separate a complete scan from a complete delivery.
4. Resume after an access change.
5. Identify what the view itself reveals.

## 1. Which order does the gap belong to?

Start with a single history and increasing integer positions. At most one event is assigned to each position. The numbers refer to the committed history, as opposed to a page number or the local display order. Both visible items belong to the same selection and cut. If an account switched workspaces or a sequence restarted, even subtracting the labels could have no defined meaning.

Three properties make different contributions to the inference.

- **Allocation.** Numbers may be strictly increasing with gaps. Consecutive allocation to committed events is a stronger condition.
- **Selection.** The view might concern only this forecast or only decisions requiring attention. A perfectly readable event on another subject can be absent.
- **Coverage.** A device can show the first and last item from a range without having obtained the middle. An empty page of selected results can nevertheless follow a successful examination of a whole interval.

Even with all three established, one recorded event can concern a comment, an assignment or a delivery. Counting events as votes requires a further correspondence.

## 2. How much can the numbers disclose?

Assume first that all events entitled to appear in the selection have reached this view. For each absent position classify the cause once, in this order.

| Class | Meaning |
| --- | --- |
| U | No committed event was assigned the number. |
| S | A committed event exists outside the selected subject. Its own access terms are immaterial to this classification. |
| H | An event on the subject exists but is withheld because the reader lacks access. |

The two intermediate numbers each permit three causes. Four ordered pairs use only U and S. Four put H in exactly one position and either U or S in the other. Only HH has two withheld events. Thus the same endpoints can fit zero, one or two withheld events on this subject.

| Alternatives for each position | No H | One H | Two H | All pairs |
| --- | --- | --- | --- | --- |
| U, S and H | 4 | 4 | 1 | 9 |
| S and H, with consecutive allocation | 1 | 2 | 1 | 4 |
| U and H, with all subjects included | 1 | 2 | 1 | 4 |
| H only, with both restrictions | 0 | 0 | 1 | 1 |
| U, S, H and D, allowing a missed delivery | 9 | 6 | 1 | 16 |

In the last row D means an entitled event on the subject that failed to reach this view. With m alternatives other than H, the row always has m², 2m and one possibilities. The counts explain what could have happened. They do not measure how often a cause occurs.

With consecutive allocation, an unrestricted subject selection and complete authorized coverage, displaying the endpoints discloses two withheld occurrences. Even here the numbers alone reveal neither the authors nor the contents. If a reader also knows that only one kind of decision can occupy those positions, the same count can become more revealing.

## 3. What passed through the phone?

A service examines positions through 43 and finds nothing else for the selected subject. A device records this scan. This can be correct even though the reader saw no new item. Change the story so that two selected items existed but only the second arrived. The same final number now conceals an unfinished delivery.

There is a second way to miss an item. Suppose the event at 43 produces two different selected notices, one for each affected assignment. The first is confirmed and the connection drops. Resuming after event 43 can skip the second notice entirely even though there is no missing event number. One event position measures progress over events. Tracking delivery of its individual results requires knowing which members that progress covers.

A bound on screen space introduces another distinction. Receiving both notices can still leave one outside a truncated list. Opening the second from an alert need not expose the first. A reliable delivery count can answer a transport question while leaving human awareness open.

## 4. A new entitlement while the device sleeps

Suppose 41 was withheld. The participant's authorized history was complete through 43 at the time of the first scan. Later a new grant includes 41.

1. If the person is entitled to the earlier history, requesting only items above 43 leaves 41 missing. The first view remains accurate for the former entitlement. The current view needs a fresh basis for the newly covered interval.
2. If the grant applies only to future activity, the older item may still be outside scope. Mechanically filling the gap could disclose material beyond the grant.
3. If the participant loses access instead, a delayed alert or cached card may survive on the device. Its presence does not establish a right to reopen the material, act on the decision or forward the card.

Refreshing a current summary can resolve the next permitted action without recovering every earlier event. If the question is what was visible before the interruption, today's summary can be inadequate. The earlier selection, scope, coverage and actual exposure matter independently.

## 5. What can a smaller view safely establish?

A reader who needs only the current disposition might receive a statement by the authority responsible for it, with the subject, applicable time and conditions needed to use it. A reader auditing individual votes may need more evidence and a different grant. Full internal numbering can make gaps easy to notice and reveal excluded activity. Replacing it with an opaque continuation can hide the subtraction while leaving other clues such as counts, titles, page lengths and changes in search results.

Compare two histories with the same authorized events and different excluded events. If the two views differ in a way the reader can recognize, ask what that difference reveals and whether the reader is entitled to learn it. If they agree, check separately that every required event still reached the intended view. Concealing the difference and preserving the selected evidence are separate obligations whenever both matter.

## Related articles

- [Reading progress across devices](../01-Intermittent-connectivity/02-Reading-progress-across-devices.md) distinguishes coverage from the largest position seen.
- [Disclosure across separate views](03-Disclosure-across-separate-views.md) shows how a second observation can expose an excluded quantity.
- [Consistent snapshots and replay](../../03-Engine/02-Coordination-and-failure-models/04-Consistent-snapshots-and-replay.md) examines a gap created while the summary itself is read.
