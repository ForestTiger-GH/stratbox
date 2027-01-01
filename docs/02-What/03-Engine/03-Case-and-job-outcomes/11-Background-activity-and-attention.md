# Background activity and attention

An enabled schedule can be idle. A stopped calculation can require urgent attention. A host can also be checking one source while its last observation of another is stale. Readers need to tell these conditions apart even in a single conversation.

**Target definition BA-1.** Proposed meaning of background activity, scope and attention across Engine clients. A visible activity cue is useful if it carries this meaning. Its style and placement are client choices.

## Contents

1. Decide what counts as an item.
2. Establish what is active.
3. Qualify an incomplete count.
4. Separate attention from execution.

## 1. Independently controlled work

**BA-01 · Population.** Identify the workspace or chat, audience, cutoff, coverage and unit behind a count. For the background activity total count each authorized item of background work that can be followed or controlled separately. A build producing four books can be one item with stages. A foreground action can make its chat busy without adding a background item.

**BA-02 · Shared and linked items.** Count two independently controlled watches separately even if they share one read. Count a single watch once in the workspace total even if several chats link to it. Internal retries, progress messages, links and repeated status observations add no items. A separately managed recalculation can be another item.

## 2. What is live

**BA-03 · Active evidence.** Count as active only work supported by sufficiently current evidence of execution or an operating listener. State what the evidence covers and when it expires. An enabled rule, queued job, pending human answer or new event alone cannot establish activity. A stop in progress counts as active only while execution remains confirmed.

**BA-04 · Uncertainty.** On loss of adequate observation, expose the last supported state and distinguish unknown activity from confirmed inactivity. Keep known active work visible even when another item is uncertain. Loss of a client or a frozen display cannot establish that the service ended.

| Authorized items in one chat | Active total supported |
| --- | --- |
| One live listener, a sleeping rule and a queued build | One |
| The listener stays live and the build starts | Two |
| The build remains live and the listener's evidence expires | One confirmed, one uncertain |
| The build ends and contact with the listener is still missing | None confirmed, one uncertain |

## 3. Which reader and which interval

**BA-05 · Scope and disclosure.** Distinguish the filtered view from the whole authorized population. A partial page, an undisclosed interval or an incomplete history cannot support an exact total unless other adequate evidence establishes it. Apply [AX-01](../02-Participant-authority/03-Access-to-results-and-shared-evidence.md) before presenting counts, changes of order or the existence of an alert. A hidden activity cannot change any of them.

**BA-06 · Freshness and change.** A participant can distinguish a new observation, an older report delivered late, a correction and a duplicate. Give the relevant observation time and scope when claiming a change. Identical counts before and after a gap cannot prove that the same items stayed active throughout.

## 4. What needs attention

**BA-07 · Independent attention.** Hold separate the need for an answer, a blocked obligation, a failure, a newly available result and an unread item. A chat can need action with zero active work. A live listener can require no action. A mute choice, [reading mark](../04-Continuity-and-retention/01-Reading-history-and-returning-to-work.md) or temporary filter cannot change execution or resolve an outstanding question.

**BA-08 · Inspection and control.** The authorized reader can reach the responsible request and determine why it counts, what last happened and which control applies. A summarized cue must not authorize stopping the wrong task. If the count is available but the particular item cannot be identified, withhold that control. A lit background indicator, where offered, requires at least one confirmed active item within its scope. A distinct uncertain indication remains necessary when nothing is confirmed active and some activity is unknown. A completed check still needs separate [evidence of coverage](07-Missed-checks-and-coverage.md).
