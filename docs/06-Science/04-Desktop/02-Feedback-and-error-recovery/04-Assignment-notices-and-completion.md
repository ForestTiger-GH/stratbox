# Assignment notices and completion

A reviewer opens a task. A notice appears saying the assignment was updated. Later another notice says it is complete. Which task was inspected, who completed it and what judgment did the person make?

**A complete list of notices can still omit the distinctions needed to answer those questions.** The problem changes if the notices name the task, if opening itself emits a notice or if completion has a defined decision effect.

## Contents

1. Trace what the desktop can report.
2. Count the histories behind two notices.
3. Identify what two completions do establish.
4. Separate the creator, assignee, actor and decision holder.
5. Check what survives a restart or an incomplete history.

## 1. Opening a task can produce an update

Consider a desktop with an active list and a completed list. A person can open an active item for inspection or mark the selected item complete. Both gestures cause the desktop to read the selected assignment and add a notice with its current status. Opening leaves the status active. Completion moves the item out of the active list before the notice is composed.

Suppose the list distinguishes individual assignments, but the activity history shows only the common title, case, creator and status, with a different time for each notice. The event can truthfully describe an assignment while failing to say which one was selected. A successful status can describe successful task completion even if the underlying calculation has a warning. A system-generated message can name the creator without naming the person who just acted.

A second issue concerns timing. A task entitled “Check result” could be created for the author when a case starts. It might appear before any result is ready. Both the assignment and its time can be genuine. Nothing in that observation establishes that someone has already seen a finished result.

## 2. Two indistinguishable titles

Begin with two different active assignments, left and right, sharing all the displayed descriptive fields. The names left and right are for the analysis only. Assume every action is recorded once in its true order, with no outside action, new item, cancellation or reopening. Let A mean opening an active item without changing it and C mean completing an active item. A completed item can no longer be selected for either action. Assume the display preserves these two statuses but omits the item identity.

For the sequence AC the hidden histories are these.

| Inspected | Completed | Task still active | Did inspection concern the completed task? |
| --- | --- | --- | --- |
| Left | Left | Right | Yes |
| Left | Right | Left | No |
| Right | Left | Right | No |
| Right | Right | Left | Yes |

Knowing that the same person performed both actions would still permit all four histories. Even identifying the completed assignment as the right one leaves two possibilities for the inspection. Conversely identifying the inspected item alone does not settle what remains to be done.

## 3. What can be counted without identity?

At each step with k active items there are k choices. A keeps k unchanged. C reduces it by one. Multiply the number of choices at successive steps. An action with no eligible items is impossible.

| Sequence | Possible item histories | Conclusion within the example |
| --- | --- | --- |
| AA | 4 | One or both items were inspected. Both remain active. |
| AC | 4 | Exactly one remains active. Inspection could have concerned the other item. |
| CA | 2 | The inspection must concern the remaining item. |
| CC | 2 | Both are complete. Their completion order is unknown. |
| AACC | 8 | Both are complete, but the two inspections could concern one item. |
| ACAC | 4 | The last inspection and completion concern the same item. |
| CCAA | 0 | The assumptions and the observed sequence cannot all hold. |

For AACC there are two choices for each inspection, two choices for the first completion and one for the second. Four of the eight histories inspect the same item twice. Thus even a complete record of two inspections and two completions need not establish that both items were inspected.

The positive conclusion from CC is useful. If all the reader needs is whether both original assignments have closed, the missing identity is tolerable under these rules. Permit a duplicated completion notice and one task can still be active. Permit a new third assignment and two genuine completions may leave an original task open. Permit inspection of completed items and the conclusion for CA no longer follows. A contradiction such as CCAA tells the reader to revisit the assumptions. It does not identify which one failed.

## 4. Who made a decision?

Four questions can have different answers even for a uniquely identified item.

| Question | Evidence needed |
| --- | --- |
| Who requested the work? | The act creating the assignment and the party on whose behalf it was made |
| Who was responsible? | The applicable assignment at the relevant time, including transfers |
| Who marked it complete? | A reliable record of the act and its actor |
| Who decided the forecast? | The applicable decision position, authority, exact subject and effective answer |

The creator can assign the work to themselves. A colleague can complete an administrative task after receiving a comment from a reviewer. An independent reviewer can vote without closing a local reminder. A procedure may explicitly make one confirmed action both a decision and a completion. In that case the reader needs the rule and evidence that this action satisfied both sets of conditions.

A cell still showing 115 can belong to a newer packet. A task linked only to the overall case cannot establish which packet was examined. A completed task combined with two favorable notices therefore still leaves open whether distinct authorized positions agreed to the live request.

## 5. On reopening the desktop

If the task list and notice history were saved separately, an interruption between them can leave a completed item with no corresponding notice or a notice beside an older active item. A fresh list from the responsible authority can settle current work while leaving the earlier actor unknown. An unreadable history displayed as empty is weaker still.

A compact activity feed can help a person find a case without exposing every participant or retaining every gesture. When the intended use changes to resolving a dispute, the useful evidence changes with it. Establish the exact assignment and version, the event that caused the notice, the audience and the effect the governing rule attaches to it. A more detailed account may have a narrower audience than the task itself.

## Related articles

- [Matching late results to requests](09-Matching-late-results-to-requests.md) lets new checks start between reports. Which results can still be identified from order alone?
- [Coverage of a bounded view](02-Coverage-of-a-bounded-view.md) considers what happened outside the visible page.
- [Delayed feedback and local history](01-Delayed-feedback-and-local-history.md) explains why local records and a remote answer can diverge.
- [Quorum and decision thresholds](../../02-Forecast/03-Revision-and-agreement-semantics/03-Quorum-and-decision-thresholds.md) compares valid ballots after establishing the positions.
