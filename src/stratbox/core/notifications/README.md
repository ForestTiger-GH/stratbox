# Notification intent state

`MemoryNotificationState` and `FileNotificationState` own subscription policy,
cursor advancement and pending intents. Preparation records selected journal
facts as intents before any channel delivery is attempted.

Atomic acceptance groups carry manifest references. Output selectors resolve
bounded member summaries, and all matching intents commit with the cursor.
Pending pagination uses `after_sequence` plus `after_intent` for several members
of the same event. The standard preparation command verifies source coverage
against the execution service's configured journal before changing state.

Standard notification actions prepare, deliver and reconcile separately.
A channel provider supplies delivery and exact confirmation lookup.
Confirmed acknowledgement retires a matching pending intent; uncertain delivery
remains recoverable through the execution effect ledger.

Committed product publication and delivery facts expose compact product, slot,
exact edition, transition or delivery identifiers and the producing Action.
Selectors consume those fields through the same verified page and atomic
outbox transaction. Failed notification handoff cannot change the confirmed
product token or trigger a replacement. Notification-origin facts remain
excluded unless a subscription explicitly opts into that origin.

The [journal](../observability/journal/) owns source facts.
[Dispatch](dispatch.py) owns preparation, delivery and acknowledgement;
[command handlers](../commands/) bind the declared inputs and scoped ports.
[Checkpoint verification](checkpoint.py) preserves subscriptions, cursor
coverage and exact pending intents during recovery.
See [notification contracts](../../../../docs_old/2.0/current-how/notifications.md).
