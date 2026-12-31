# Current Desktop notices and the Unread filter

**Opening a case can leave it in Unread. Opening its active review assignment can add another unread notice.** A case is the local record of an attempt. An assignment asks someone to follow up. A notice records an event. The status of one can change while the others stay as they were.

This guide describes the local interface of Strategy Box Windows `0.2.1` at `152986be`. The same application sources apply at `4348d8f3`. It explains what the recorded fields and controls can establish. An installed session, another reader's actions and delivery to a second device require separate evidence.

## Contents

1. A completed assignment beside a missing case.
2. Why a case stays in Unread.
3. Why one person can appear twice.
4. Why a notice under Mine can be incoming.
5. Whether the publication monitor is checking.

**For a read-only inquiry, preserve an authorized copy before interacting with the window.** Opening an assignment, changing filters and closing the window can write local records or preferences. If permission has ended, stop and refer the question to someone with current access. For the calculation itself, [find the original case](01-Current-local-continuity.md#3-case-identity-and-lost-observation) and check the run ID, outcome and delivery.

## 1. A completed assignment beside a missing case

A notice under **Success** can mean that someone marked a local review assignment complete. The calculation itself can have failed. Look for the case card with the scenario title, status and steps. The notice shows an author label, time and message. A matching title and minute can occur on more than one attempt.

1. Check **Assignments** on the left. A queued case with an author ID can create a review assigned to that author. In standalone development the case can have no author ID, so no automatic review appears.
2. **Opening an active assignment can write history.** If you have permission to change local history, double-clicking an active row records an update notice and requests the linked case where available. The assignment can remain active. With no matching case the drawer can still show the previous one. Check the scenario, author, steps and run ID again. For read-only inspection use an authorized copy of the records outside this interaction.
3. **Complete selected** changes the local assignment and can add a success notice. It checks neither the result nor anyone else's review. An interrupted save can leave the notice on disk while the assignment is still active on return. Do not mark a review complete just to find a missing run.

Use **All** and check the participant restriction on cases. A selected participant can narrow the case list while notices from other authors remain. **Mine** can show notices with no author ID even when it finds no cases. A case can display its finish time even though Desktop sorts it by creation time. Look earlier in the list too. A general ready message can fill an empty view.

Desktop keeps the last **100 events** by recorded creation time for this view, then selects system, background and assignment notices and applies the notice filter. Even events that never appear separately in chat can push a notice out. The limit applies to this event selection. The case card list uses a different selection and the event count in **Case** includes all retained events linked to that case. Compare the [separate history export](01-Current-local-continuity.md#why-chat-and-export-differ).

Two more local indicators can survive differently from the case.

- **Background.** [Check what enabled means](#5-is-the-publication-monitor-actually-checking) before interpreting the button or a saved notice as evidence of a publication check.
- **Participants.** Refresh can update the current participant's time locally. A failed case can add to a participant's count. Restart rebuilds the list without counting every saved case again. An online label proves no remote contact or receipt of an assignment.

If the original case or result remains uncertain, [check the original history](01-Current-local-continuity.md#5-restart-and-interrupted-history). [Check access](01-Current-local-continuity.md#7-history-access-and-revoked-observation) before investigating or making any change.

## 2. Why does a case stay in Unread?

**Unread** tests a separate saved flag on each case and each notice. In this version a new case and new events normally start with the flag set. Selecting a case card opens its details and changes the selection. That action leaves the flag unchanged. Pressing the **↓** button can clear the count of new rows without clearing any of these flags.

### One case, three notices

Suppose a single-step case has finished. There are four events linked to it, for the start and end of the case and step. An automatic assignment is active for its author. The author is in view, all flags are set and the saves succeed. Assume distinct event IDs, increasing times and no intervening events. Count only items linked to this case. The table explains a recorded history. Repeating the actions to investigate it would change that history.

| Last action in order | Events linked to the case | Case cards under Unread | Notices for this case under Unread |
| --- | ---: | ---: | ---: |
| Select the case card | 4 | 1 | 0 |
| Open its active assignment | 5 | 1 | 1 |
| Open the active assignment again | 6 | 1 | 2 |
| Mark the assignment complete | 7 | 1 | 3 |
| Reopen with the same filter and intact records | 7 | 1 | 3 |
| Add 100 newer events unrelated to this case | 7 | 1 | 0 |

Only the last three linked events are chat notices. Two openings can give identical lines in the same minute with different event IDs. The last row shows how all three can disappear from the recent list without anyone reading them. The case card can also disappear by itself when the selected participant changes. A generic prompt can fill an otherwise empty list.

### How to check the flag

1. If permitted, compare **All** with **Unread** for the same participant. A click can reset the [reading position](01-Current-local-continuity.md#where-did-the-case-go-after-a-refresh) and save a filter choice. A card remaining in both views tells you nothing about who read it.
2. On a preserved copy of the [original history](01-Current-local-continuity.md#5-restart-and-interrupted-history), check `case_id` and `unread` in `cases.json`. In `events.json` match that case ID and check each `event_id`, `kind`, time and `unread` value. An assignment update can identify the case without giving the assignment ID. Compare `assignments.json` separately. If two assignments fit, leave the identification open.
3. Check how the field was stored. For an otherwise readable row, a missing `unread` defaults to true. Either the Boolean `false` or the value `null` excludes the row from Unread. The text `"false"` is nonempty and counts as true. A subsequent save can replace these different representations with ordinary Booleans. A lost or skipped record is a separate possibility.
4. If you have only the [case history export](01-Current-local-continuity.md#why-chat-and-export-differ), a page for just this case can include all seven events. It omits both the case and event flags. The export cannot establish what was in Unread.

Neither the stored flag nor the direction of a message records a reader's acknowledgment. To establish a review, look for a decision on the exact edition from someone entitled to make it.

## 3. Why can one person appear twice?

**A standalone run can put the count on a different row from the online label.** Desktop starts a row for the current user even without a user ID. When a case finishes without an author ID, Desktop counts it under a second entry. The panel displays names. The keys below explain how it groups the rows.

| After one case finishes in a fresh window | Online row | Other row |
| --- | --- | --- |
| The case has the current user's nonempty ID | Count 1 | None needed |
| Standalone development with no user ID | `local-user` with no count shown | `unknown` with count 1 and no online label |

The count increases when Desktop handles a finished case, including a failure or cancellation. A refusal before a case is created adds nothing. With no ID, a second finished case raises the second row to 2. A refresh can advance the first row's time while the second keeps the last case time. Restart builds the list afresh. The second row and count can disappear while both case cards remain.

**Check the cards before selecting a participant.** Selection can save an author filter. Neither fallback key matches an absent author ID on a case. With either key in effect even **All** can hide both cards. **Mine** also finds no cases without a current ID. If **All** is unrestricted, check the cards there. If a restriction may remain, have an authorized operator compare `case_id` and `author_id` in a preserved copy of [the original history](01-Current-local-continuity.md#5-restart-and-interrupted-history) in `cases.json`. Use the case status, steps and run ID to check what finished.

## 4. Why is my own notice incoming?

**Mine** filters by the recorded author ID. The side of a message also depends on the kind of actor. In the usual left-to-right layout incoming rows appear on the left. No second user is necessary.

| Record | Why it can appear under Mine | How it appears |
| --- | --- | --- |
| Your case, with your current ID | The case author matches you | Outgoing, with a user badge |
| Startup notice when the event list was empty | Desktop used your current ID | Incoming system notice, possibly with your own account name |
| Update of your automatic review assignment | The notice carries the assignment author's ID | Incoming system notice. Without a separate display name it says *System*. |
| Background switch changed locally | This notice has no author ID | Incoming background notice |

With no current user ID, **Mine** can show notices with no author but no cases. With a current ID, notices attributed to a different ID fall outside that filter. System, background and AI notices are always placed on the incoming side. A notice attributed to a user or host user is outgoing only for a matching, known current ID.

A badge describes a display rule. For example, a saved notice with actor kind `ai` and no author label can show **AI** beside *System*. This version can read that category. The [local scenario launch](01-Current-local-continuity.md#before-using-the-run-arrow) takes its choice and fields from the form. It supplies no evidence of an assistant call, contact with another computer or a decision by someone else.

For a read-only inquiry, use a permitted copy of `events.json` in the [original history directory](01-Current-local-continuity.md#5-restart-and-interrupted-history). Compare the time, body and type of notice. If you can identify one event, check `event_id`, `kind`, `actor_kind`, `author_id`, `author_label` and any `case_id`. An unknown actor kind can be displayed as a system event after loading. The displayed minute and name alone can match several events. A generic prompt can also fill an empty view without an event. If the link to a case is missing or ambiguous, leave it unresolved. Use the case's own status and run evidence for the calculation.

## 5. Is the publication monitor actually checking?

**In this version, switching on the Bank of Russia publication monitor changes a local setting and creates a notice. The switch does not check the publisher or schedule a check.** The workspace consistency and cache refresh switches use the same path.

Open **Background** on the left. Read the status and the last and next check fields together. Avoid toggling the box as a test. That action changes the evidence.

| What you see | What explains it |
| --- | --- |
| Enabled, never run, no next check | Turning the switch on sets the process to idle. The tooltip can report that it was enabled. Neither time is set by the switch. |
| A button above the chat, even under **Running** | The strip lists enabled processes independently of the chat filter. Clicking a button opens the common Background panel. |
| An incoming notice under **Mine** but none under **Running** | The switch creates an informational notice without an author ID. The notice can drop out of the [recent event selection](#1-a-completed-assignment-beside-a-missing-case). |
| An earlier notice says enabled, but the box is clear | Desktop rebuilds the local stores with all three switches off. Saved events can return. Even the choice of panel can be remembered separately. |

For a specific notice, use the [event check](#4-why-is-my-own-notice-incoming). Look for `kind` equal to `background_notice` and `process_id` inside `meta`. For the Bank of Russia switch the identifier is `monitor_cbr_publications`. For an intact event, the time records the change to the setting. If a date was unreadable, loading the event can substitute the current time. Silence afterward leaves any new publication unconfirmed.

If a separate process was supposed to check the source, ask for its feed, last attempted observation and result. For an existing Stratbox `26.1229.1437` SDK subscription, [inspect the original profile and route](../../01-Stratbox/07-Monitoring-and-recovery/01-Current-publication-notices.md#1-find-the-affected-subscription). That is a separate version and caller. A Desktop switch creates no such subscription.
