# Notification execution

Notifications begin with journal facts. Scientific methods emit accepted values; the executor records outcomes; subscriptions select those records; dispatch commands hand persisted intents to configured channels.

The library provides bounded journal pages with exact scanned ranges, memory and
file intent state, idempotent effect identities and reconciliation. Applications
configure channel providers, explicit subscription starts and retention consumers.
An observer callback is optional live delivery; subscriptions consume the journal
through their own durable checkpoints. See [callable subscriptions](action-notifications.md)
and [execution observation](core-execution-and-admission.md).

`core.notifications.dispatch` owns preparation, delivery and acknowledgement.
Command adapters supply declared channel/state providers, sealed intent inputs
and scoped effect access. The dispatch owner receives neither a mutable run nor
the execution coordinator's provider registry.

Delivery and explicit reconciliation both submit the exact occurrence to the
common Effects admission boundary. Reconciliation declares the delivery effect
capability and performs a qualified channel lookup. An uncertain receipt keeps
the pending intent and never grants a blind repeat. Confirmed delivery and
acknowledged queue state remain separate durable transitions.
