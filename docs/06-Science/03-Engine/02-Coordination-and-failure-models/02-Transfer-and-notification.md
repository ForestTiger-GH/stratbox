# Transfer and notification as separate effects

**Once a transfer is confirmed, loss of a notification reply leaves a question about the notification.** Repeating the transfer may create a second delivery and still leave the first notice unresolved. When the transfer itself is uncertain, a visible notification alone may be too weak to settle it.

Consider an application that accepts an order to deliver one edition to a specified destination and then notify a named audience. The following comparison tests one possible rule for continuing the order. The rule is deliberately explicit so that a reader can change one assumption and check the consequences. It implies no particular service, transport or permission model.

## Contents

1. Identify the two effects and their evidence.
2. Distinguish reliable absence from a missing response.
3. Derive a conditional choice across 384 cases.
4. Change the writer, caller or evidence guarantee.
5. Recognize which action remains open after recovery.

## 1. Two effects of one order

A browser submits an order. The application accepts responsibility for it and the browser disconnects. Suppose the responsible application remains available. It can still learn facts about the transfer and notice that the disconnected browser cannot see.

| Event | Evidence needed for the stated conclusion | Remaining question |
| --- | --- | --- |
| T · The destination accepted the edition | An authoritative answer about this order, destination, membership and level of receipt | Does the destination still have an intact copy? |
| N · The notification service accepted the notice | An answer about this notice, transfer, audience, content and channel | Did any intended participant read or act on it? |
| A · A participant approved a proposal | A valid decision about the exact proposal under the applicable rule | Which subsequent effects, if any, did that approval authorize? |

The example concerns T and N only. Their identities matter even if a single application arranges both. Two orders for identical files can require separate receipts. A second audience can require a second notification of the same transfer. A message referring to another edition cannot settle either question about this one.

Suppose T succeeds. In one history the notice never leaves the application. In a second it reaches the service but the reply disappears. A display of “delivery complete, no notice confirmation” fits both. A new notice is the first attempt in one history and a possible duplicate in the other.

## 2. Conditions for relying on absence

For a missing transfer reply, first ask which authority could distinguish the histories. An empty local list, permission to read the destination and an unsuccessful lookup each leave room for a previous transfer. Even a reliable negative answer about the present can become obsolete if a former writer can still commit.

Here **absent** means that the responsible history establishes non-occurrence for the original effect and the old attempt can no longer produce it. **Unknown** includes a lost reply when those conditions have yet to be established. **Conflict** means material records disagree, for example when two records purport to settle the same indivisible write for different destinations. **Confirmed** means the required level of receipt is established for this effect.

For the notice distinguish known unsent, unknown and confirmed. A claimed confirmation of a notice when the transfer is reliably absent conflicts with the assumed ordering. That case needs reconciliation. Treating the notice as permission to manufacture its missing premise would obscure the discrepancy.

## 3. One rule for continuation

Assume validated records, a fixed original order and a policy permitting at most one next action from the table. The decision concerns the order as originally accepted. A changed order requires a separate decision. A reconciler may inspect the original effects within its own grant. A repeat must concern the same order and be safe under the destination's rules. New writes require current authority. Confirmation of a notice here means acceptance by its service.

Vary five yes-or-no facts independently for the comparison.

- Does the proposed transfer still match the original order?
- Is repetition safe for this effect under the available controls?
- May this actor inquire about the relevant effect?
- May this actor send the transfer?
- May this actor send the specified notice?

The inquiry permission is shared between the two kinds of lookup in this illustration. Some systems separate them. Together with four transfer states and three notice states, these assumptions yield `4 × 3 × 2⁵ = 384` input combinations. Some combinations describe inconsistent evidence. Counting them makes the response to that inconsistency visible.

| Condition | Next action | Number of combinations |
| --- | --- | ---: |
| T1 · Transfer unknown, inquiry permitted | Look up the original transfer | 48 |
| T2 · Transfer absent, notice unsent, same order, safe repeat and transfer permitted | Resume that transfer | 4 |
| N1 · Transfer confirmed, notice unknown, inquiry permitted | Look up that notice | 16 |
| N2 · Transfer confirmed, notice unsent and notification permitted | Send the notice only | 16 |
| C1 · Transfer and notice confirmed | Record that these two obligations are settled | 32 |
| H1 · All other cases | Withhold further effects under this rule | 268 |

The rows are disjoint. In T1, three notice states and four free binary facts give 48. In T2 only the inquiry and notification permissions remain free, giving four. Each N row leaves four free bits. C1 leaves all five free. Subtracting these counts from 384 leaves 268, including all 96 transfer conflicts. A hold can require escalation or additional evidence. It does not erase the order.

Among 96 combinations with an unknown transfer, 48 include permission to send. None establishes reliable absence. A rule using only the send permission could therefore propose 48 actions this example withholds. These counts describe the assumptions, with no frequency or risk interpretation.

## 4. Why the answer can change

A destination may guarantee that submitting the **same intent** again returns its original outcome without duplicating the effect. For this guarantee to change the example, it must cover the same destination, order and content through the failure in question. It must still hold when an earlier attempt is running and when a different authorized caller resumes. A guarantee that expires before recovery cannot justify that inference. With adequate protection, a policy could permit a repeat while the first outcome is unknown.

A different control can weaken the example. If a reader sees only part of the destination history, a negative lookup may no longer establish absence. If inquiry is granted for files but denied for notices, T1 can remain available while N1 disappears. If an unattended worker is authorized to deliver but cannot notify, a confirmed transfer can leave a real outstanding duty for another actor.

The decision table assumes its inputs are still valid when the action takes effect. Two workers reading the same unsent status can both choose N2. Without a way to make their claims exclusive or suppress duplicate effects at the destination, the table alone cannot guarantee a single notice. That problem persists if one worker is attached through a web session and the other through a local application.

## 5. The remaining obligation

A replacement provider may be able to send an identical file but lack access to the first receipt. A returning user may be allowed to inspect the receipt but lack transfer authority. A worker can lose its right to act while a previously accepted notice is still on its way. Determine which actor can settle the specific unresolved fact before treating the work as resumable.

When a confirmed member later becomes damaged, historical delivery and present availability diverge. Restoring current access is a new effect with its own authority. It does not turn the old delivery into an unattempted transfer or automatically authorize another notification.

## Related reading

- [Acceptance and work lifetime](../01-Authority-and-work-lifetime/01-Acceptance-and-work-lifetime.md)
- [Competing histories and writer handover](01-Competing-histories-and-writer-handover.md)
- [Provider replacement after an interrupted transfer](../../06-Plugins/02-Provider-guarantees-and-limits/01-Replacement-after-an-interrupted-transfer.md)
