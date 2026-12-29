# Consume journal pages and deliver callable notifications

Notifications select factual journal records, persist dispatch intents, and hand those intents to an explicitly configured channel. Accepted outputs and enclosing completion are separate events: a subscription can select a command, operation, scenario or cascade, its logical scope, and a named output.

This article describes the implemented page, checkpoint and delivery contracts. [Notification architecture](../architecture/notifications.md) explains their ownership and failure boundaries.

## Contents

1. Register a subscription: choose its initial stream position and immutable policy.
2. Consume confirmed pages: preserve coverage even when filters return no facts.
3. Deliver and reconcile: distinguish channel evidence, pending intents and cursor progress.
4. Bound retained state — handle capacity and expired replay evidence explicitly.
5. Recover a queue — verify both the backup and the surviving outbox before transferring the writer.

## 1. Register an exact initial position

`MemoryNotificationState` and `FileNotificationState` expose:

```python
state.register(
    "monthly",
    stream_id=journal.stream_id,
    after=chosen_sequence,
    selector={"kind": "acceptance.committed"},
    route="configured-channel",
)
```

The caller chooses `chosen_sequence`. Zero requests history from the beginning; a retained floor or the observed tail can be chosen explicitly for a new subscription. Registration does not infer a latest position. Repeating the same subscription identity, original position, stream and policy is idempotent and returns its current progress. Changing that basis requires another subscription identity; existing progress cannot be reset.

Without registration, first preparation starts at position zero. A journal whose beginning has already been pruned therefore needs an explicit initial position. `state.checkpoint(subscription_id)` returns the current sequence and bound stream identity.

## 2. Consume confirmed scanned intervals

`journal.read_page(after=..., limit=..., scan_limit=..., run_id=...)` returns a `JournalPage`. Its `after` and `scanned_through` identify the contiguous interval actually examined. Its `facts` can contain fewer records because of a reader filter. An empty filtered page can still advance the scan; use `scanned_through` and `has_more`, rather than the last selected fact or the truth value of `facts`.

A safe host sequence is:

```python
from stratbox.core.notifications import recover_journal_cursor

selector = {"kind": "acceptance.committed"}
subscription = "monthly"
journal.register_consumer(subscription, after=chosen_sequence)
state.register(subscription, stream_id=journal.stream_id,
               after=chosen_sequence, selector=selector, route="configured-channel")

recovered = recover_journal_cursor(journal, state, subscription,
                                   max_pages=100, page_size=1000)
if recovered["complete"]:
    page = journal.read_page(
        after=recovered["sequence"],
        limit=100,
        scan_limit=1000,
    )
    state.prepare(page, subscription_id=subscription,
                  selector=selector, route="configured-channel")
    journal.acknowledge(subscription, page)
```

Preparation atomically commits the checkpoint, consumed-position evidence and all newly selected intents. Acknowledge the journal page **after** that transaction succeeds. Journal pruning is gated by registered consumer acknowledgements.

If the process stops between preparation and journal acknowledgement, the durable state cursor is ahead of the journal consumer cursor. `recover_journal_cursor` checks exact stream agreement, reads certified pages from that consumer position only through the committed state cursor, and acknowledges them without preparing their facts again. This works even after bounded replay hashes have expired. Repeat bounded recovery calls until `complete` is true before consuming later positions. A journal consumer ahead of durable state is an explicit error.

The equivalent standard action is:

```python
result = box.invoke(
    "command.notification.prepare",
    inputs={"page": page},
    parameters={"subscription_id": subscription,
                "selector": selector, "route": "configured-channel"},
)
```

`box` must use the canonical store that produced the source page and the intended
notification-state provider. For explicit composition, pass
`StrategyBox(store=store, providers={"notification_state": state})`. The command
verifies supplied events and coverage through `store.journal`. Acknowledge the
journal only after this action succeeds. Supply either `page` or `facts`;
omitting both resumes the pending queue without advancing a source checkpoint.

To select a named member rather than the complete atomic group, use a selector
such as `{"kind": "acceptance.committed", "action_id": "command.value.encode",
"output_name": "representation"}`. The standard command resolves the committed
member manifest and stores only a bounded summary and references in the intent.
Direct owner-level `state.prepare` calls with member selectors must supply a
verified resolver, for example `resolve_members=lambda fact:
member_views(store.evidence, fact)` with `member_views` imported from
`stratbox.core.notifications.consumption`.

Member selection reads compact acceptance pages, preserving exact output names,
accepted-use references and group sequence. Group-level selector fields remain
available when inherited by a member; an explicit field on that member takes
precedence. Full assessments, scientific payloads and shared proof bodies are
not needed to build an intent. The resolver returned by `member_views` is lazy,
so preparation can share its finite read budget across every group in the input
page.

Canonical product transitions use `product.published`, `product.replaced` and
`product.withdrawn`. Their compact fields include `product_id`, `slot_identity`,
the exact `edition` accepted-use reference, `transition_id`, `operation` and
`action_id`. Delivery facts use `product.delivery_requested` and
`product.delivery_recorded`; they add `delivery_id`, `delivery_identity` and, for
the recorded outcome, `outcome`. The edition's canonical record supplies its
product and slot identifiers. A selector can combine these exact fields:

```python
selector = {
    "kind": "product.delivery_recorded",
    "product_id": product_id,
    "slot_identity": slot.identity,
    "edition": edition_reference,
    "outcome": "confirmed",
}
```

Each intent retains the event's stream and sequence plus compact proof
references. Publication, physical product delivery and notification handoff
keep separate receipts. A channel failure leaves the committed product token
and delivery outcome available for independent reads. Consuming these facts
does not schedule another publication transition or another product delivery.

| Member-read boundary | Default |
| --- | --- |
| Scanned members across one preparation | 10,000, including selector misses. |
| Aggregate compact reads and normalized summary bytes | 64 MiB across all groups in that preparation. |
| One compact acceptance page | At most 128 members and 1 MiB of accounted reads. |

The aggregate byte charge includes manifest and compact-record reads, any
bounded common event details needed for inherited selector fields, and each
normalized member summary. Exceeding either aggregate bound raises
`notification.member_limit` and preserves the original checkpoint and pending
queue. A smaller journal input page can reduce work across groups; a required
group still has to fit one preparation so its selected intents commit together.

| Input | Admission rule |
| --- | --- |
| Confirmed `JournalPage` | Its scanned interval must continue or consistently overlap the checkpoint. |
| Filtered `JournalPage` | Every reader filter must also be explicitly bound to the same value in the subscription selector. |
| Bare fact tuple | Facts must be ordered, unique and contiguous. Sparse selected facts cannot certify omitted positions. |
| Empty fact tuple | No cursor advance; pending delivery can resume. |

Preparation rejects gaps, reordered or duplicated facts, changed streams and conflicting replay content. Selector misses still consume their confirmed positions. A replay cannot omit a previously selected event or recreate an acknowledged intent.

## 3. Deliver and reconcile independently

`command.notification.deliver` performs the channel handoff. The channel must return an explicit `accepted`, `confirmed` or `delivered` acknowledgement. If an acknowledgement names an effect or intent, that identity must match. Missing, negative or conflicting evidence establishes no confirmed delivery.

Configure a stable channel scope through `ProviderBinding.scope_id`, the adapter's `scope_id`, or its `storage_scope(route)` method. The scope identifies the configured account and recipient boundary and participates in the physical effect resource. Missing scope is rejected before handoff; another channel scope cannot reuse an existing confirmation.

Pass the original uncertain receipt to `command.notification.reconcile`. The coordinator resolves the recorded effect by ID and compares its kind, resource and sealed intent with the submitted evidence. It checks the configured channel against the recorded resource before contacting the provider.

| Diagnostic | Cause |
| --- | --- |
| `notification.delivery_evidence_required` | No recorded notification delivery supports this request. |
| `notification.delivery_evidence_conflict` | The submitted kind, resource or intent differs from the recorded effect. |
| `notification.channel_scope_conflict` | The configured channel differs from the original delivery channel. |

These failures leave an uncertain delivery unresolved and skip the provider lookup. A valid lookup can confirm the original handoff without sending it again.

A confirmed matching handoff retires its pending intent through a separate `notification.state` effect. The source cursor remains unchanged. Unknown handoffs stay pending, and `command.notification.reconcile` obtains channel evidence before another delivery attempt. Repeating delivery after confirmation reuses its effect receipt and can finish pending acknowledgement without sending again.

A subscribed intent must exactly match its authoritative pending record before handoff. Generated identities include the payload digest, and the delivery receipt retains the sealed intent. Changing payload or route under an existing effect identity is rejected, including for explicitly supplied manual intents. A confirmed retry after pending retirement must match that retained content.

Repeated preparation reads the current pending queue. `limit`, `after_sequence`
and `after_intent` bound that projection. Several selected outputs share their
group's sequence. Resume after a returned intent using its
`payload["fact_sequence"]` and `id` together, which preserves the remaining
members at that sequence. Default subscriptions omit notification-origin facts,
including pure notification wrappers; an explicit `origin: notification`
selector enables operational monitoring of those actions.

## 4. Keep replay and pending state bounded

Both providers accept `capacity` and `history_limit`. Capacity bounds the aggregate pending-intent and subscription counts. Replay history has one aggregate bound across subscriptions. `FileNotificationState` persists these records in indexed SQLite transactions; acknowledgement deletes the matching pending row, and history compaction preserves cursor progress and pending intents.

A replay whose exact consumed-position evidence has expired is rejected as `notification.replay_expired`. Continue from the current checkpoint rather than treating missing history as evidence of equality. SQLite can reuse freed pages; file-size reclamation through maintenance is an independent host concern.

Capacity rejection and invalid input leave checkpoint and pending intents unchanged. A rejected state transaction is a failed action; a lost commit acknowledgement remains unknown. After acknowledgement frees capacity or a preceding page establishes continuity, retrying preparation can make progress from the new state basis.

## 5. Recover a queue with the journal

**Restore a profile after an interruption.** Keep the original profile
available so the recovery process can exclude its writer and compare later
history. The backup verifier checks a read-only snapshot of subscription
policies, positions and pending intents. A later delivery or subscription
can legitimately change the live queue's size.

The restore process captures the surviving queue and checks that overlapping
subscriptions, positions and intents still agree. A missing previously pending
intent needs an exact confirmed delivery receipt. Recovery then checks the
selected queue against the merged journal, evidence and effect receipts under
the profile locks. The same `validate_notification_cut` procedure checks both
cuts. Recovery makes no channel requests.

| Observation | Recovery decision |
| --- | --- |
| A selected output appeared after backup | Verify its group, exact compact member and complete intent against the final event stream. A matching row count or a self-consistent intent ID alone is insufficient. |
| A pending intent outlived an acknowledged journal prefix | Keep the intent if its stored identities, policy binding and surviving receipts agree. The retained floor determines which source events can still be checked. |
| A retained event is missing or a selected member differs | Stop the transfer. Preserve the incomplete restore marker and the original writer's authority. |
| The channel acknowledgement was lost | Preserve the pending intent and unknown effect. Use the existing receipt with `command.notification.reconcile` before deciding on a retry. |
| Delivery was confirmed but removal is pending | Repeat the delivery action with the original intent and channel scope to finish the state acknowledgement from the existing receipt. |

**Resume the same restore.** Resolve the reported conflict at its owner.
Retry with the same package and destination while the incomplete restore
marker is present. The process rechecks the surviving cut and any partially
installed state. A changed authority can require a fresh restore. Opening a
partially restored destination as an operating profile is blocked.

For the writer fence and replay order, see
[State and evidence](../architecture/state-and-evidence.md#6-retention-resources-and-recovery).
