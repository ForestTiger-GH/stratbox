# Decision times and clock uncertainty

A reviewer sends an answer from a phone, loses contact and later learns that the host received it exactly at the deadline. Did the reply count? **Even an exact receipt time can leave a binding deadline unresolved.** The reply could have waited in a queue while the deadline passed.

Consider one reviewer answering one request about a particular forecast revision. The examples compare alternative rules for deciding timeliness. The clocks and delay bounds are assumptions for the comparison. They give no estimate of mobile delivery times.

## Contents

1. Identify the event governed by the deadline.
2. Bound the phone's clock offset using two exchanges.
3. Count timely replies at dispatch, receipt and recording.
4. Examine what an exact arrival time settles after a disconnect.
5. Reconsider the answer when the request, rights or timing evidence change.

## 1. Which event counts?

A participant sees a reminder, composes a reply and asks the phone to send it. The phone may hold the reply until it has contact. The host can receive it and then wait before recording a decision on it. A confirmation may reach the phone later still.

Suppose the parties have resolved the business date and time zone to a cutoff at tick 100 on the host clock. An advisory date might mark an answer overdue while leaving it eligible for a live request. A mandatory cutoff can exclude a late answer from the decision even when the authority retains it in the history. For the mandatory case, compare three possible events.

| Rule | Time used for the comparison | What could happen later? |
| --- | --- | --- |
| S · Dispatch | The phone actually sends the reply | It could arrive after the cutoff. |
| A · Arrival | The host receives that reply | It could wait for consideration. |
| R · Recording | The deciding authority records its disposition | The phone could miss the confirmation. |

For now the assignment and proposal remain in force. Assume that the reply satisfies every condition except possibly the deadline. All three events occur. Recording includes a possible refusal for lateness. Under a dispatch rule the authority might eventually recognize a timely send even after a late arrival. A draft can show when the reviewer composed the answer. A receipt for an earlier transfer of the forecast file concerns a different event altogether.

## 2. What time was it on the host?

Use exact integer ticks. The phone leads the host by a constant offset *d* throughout the example. Both clocks run at the same rate. For an exchange the host records its send time and the return time. The phone takes one reading between those events, including the endpoints. Subtracting *d* from the phone reading must put it inside that host interval.

| Exchange | Host sends | Phone reads | Host receives return | Possible offset |
| --- | ---: | ---: | ---: | --- |
| E1 | 90 | 95 | 94 | 1 through 5 |
| E2 | 110 | 114 | 112 | 2 through 4 |

For E1, 90 ≤ 95 − *d* ≤ 94. The lower bound on *d* is 95 − 94 and the upper bound is 95 − 90. Applying the same reasoning to E2 leaves 2, 3 and 4 as the offsets compatible with both exchanges.

Each works. With an offset of 2 the phone observations occurred at host ticks 93 and 112. With 3 they occurred at 92 and 111. With 4 they occurred at 91 and 110. All these times allow nonnegative delays. Treating the midpoint as the exact observation time would assume a symmetry the observations cannot establish.

The phone stamped the actual dispatch at 103. Subtracting 2, 3 or 4 puts dispatch at host tick 101, 100 or 99 respectively. Even after the second exchange, the reviewer cannot tell whether the send met an inclusive cutoff at 100.

## 3. Timely dispatch, arrival and recording

Allow travel from phone to host to take zero through three ticks and waiting after arrival to take zero through two. Allow every combination with every possible offset, independently of the delays in the reference exchanges. For each host dispatch time there are four travel times and three waits. Count each of the 36 triples once.

For an inclusive cutoff, an event at 100 counts as timely. Add travel to dispatch to get arrival, then add waiting to get recording. The last three columns overlap because each later event can be timely only if the earlier ones were timely.

| Host dispatch | Histories | Dispatch by 100 | Arrival by 100 | Recording by 100 |
| --- | ---: | ---: | ---: | ---: |
| 99 | 12 | 12 | 6 | 3 |
| 100 | 12 | 12 | 3 | 1 |
| 101 | 12 | 0 | 0 | 0 |
| Total | 36 | 24 | 9 | 4 |

For a dispatch at 99, travel of zero or one permits timely arrival with any of the three waits. Timely recording allows only the pairs (travel, wait) of (0, 0), (0, 1) and (1, 0). At 100 only (0, 0) works for recording.

By subtraction, four histories meet all three timing tests, five meet only dispatch and arrival, fifteen meet only dispatch and twelve meet none. Change the rule to **strictly before 100**. Only a dispatch at 99 can qualify. Travel must be zero for timely arrival and the wait must also be zero for timely recording. The three totals fall to 12, 3 and 1. They count possible histories under each rule. Nothing assigns those histories equal probabilities.

## 4. An exact receipt after contact returns

Suppose an attributable host receipt now establishes arrival at 100. Either dispatch was at 99 and travel took one tick, or dispatch was at 100 and travel took zero. Each allows three waits. Of these six histories, two have recording at 100, two at 101 and two at 102.

Both dispatch and arrival therefore meet their inclusive tests. Under an inclusive recording rule a single tick of waiting changes the answer. Compare the same dispatch at 99 and arrival at 100 with recording at 100 or 101. The first is in time. The second can produce a perfectly accurate record of a refusal. Under a strict arrival rule both are late.

A missing confirmation is less informative. The host might have accepted the reply and lost contact on the return journey. The phone might instead have lost contact before dispatch. The second history falls outside the 36 cases. A timeout on the phone establishes neither outcome. An inquiry about the original reply and a fresh submission can have different consequences, especially if work continued during the outage.

## 5. A timely reply to a withdrawn request

Keep dispatch at 99, arrival at 100 and recording at 102. Use an inclusive arrival deadline. Now suppose the proposal was withdrawn at 101 and a replacement opened with the same headline amount. If eligibility requires a live request at recording, the reply meets the time test but cannot fill the old position. If a valid arrival settles that position immediately, the later withdrawal may leave a historical decision on the old proposal. Neither rule alone transfers the answer to the replacement.

The same issue arises if another person takes the assignment while the reply waits. The relevant evidence includes the request and revision, the grant in force at the governing event and the authority's order of events. A reminder received after reassignment can still describe an earlier obligation. Even two events stamped with the same tick may require an ordering rule to settle priority.

Clock adjustments, drift, rounding or an unreliable dispatch stamp can defeat the offset calculation. Unbounded delays from device sleep or queueing invalidate the finite counts. An exact host receipt can still settle an arrival deadline despite a faulty phone clock. Where the rule instead depends on recording, the missing fact concerns the authority's disposition of this reply. A more precise phone clock cannot supply it.
