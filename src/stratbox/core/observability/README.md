# Execution facts and observation

The [journal](journal/) exposes the compact factual record of command work,
logical scope outcomes, accepted outputs and external effects. Fact publication
uses the ordinary append sink. Acceptance passes its already committed fact to
optional observers for application presentation or diagnostics. [State &
Evidence](../storage/evidence/) owns the underlying ledger.

Execution facts describe what occurred at each boundary. A completed command,
an accepted analytical value and a confirmed external write carry different
meaning. Source methods return evidence and qualifications through their ports;
they do not deliver notifications.

See [observation boundaries](../../../../docs_old/2.0/architecture/observability.md)
and [notification state](../notifications/).
