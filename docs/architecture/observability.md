# Execution facts and causal observation

`FactPublisher` uses the Journal append function for ordinary execution facts
and offers committed facts to an optional observer. Command and structural
output groups use the protocol in `core.storage.evidence.acceptance`. The coordinator passes
the confirmed fact from that protocol to `FactPublisher.observe_committed`.
Facts carry run, scope, attempt and command identities where applicable. Physical
reuse retains independent logical scopes.

`store.journal` exposes the compact event stream and manages certified pages and
consumer coverage. The canonical store commits each acceptance fact with its
group members and retains full evidence in verified immutable objects. An
observer can read that group through Evidence while a command's execution
snapshot reports `committing`. The coordinator applies accepted outputs to execution state after
it verifies the confirmation and the command's reservation. The
[State & Evidence architecture](state-and-evidence.md) defines the transaction,
read budgets, retention and recovery guarantees.

The observer callback runs on a separate thread behind a bounded queue. Callback
failure, queue overflow and shutdown can leave gaps in optional delivery. The
status reports misses and `replay_after` provides starting positions for explicit
journal reads. Consumers can use `(stream_id, sequence)` to identify repeated
delivery of the same fact. Notifications verify committed pages through Journal
and resolve exact members through Evidence, independently of the observer queue.
Required journal coverage governs claims that depend on those facts. Event summaries contain compact
metadata, with byte bodies and credentials kept outside them.

Each journal has a stream identity. A persistent journal restores it after restart. Notification cursors bind to that identity and reject a fresh stream with overlapping sequence numbers. File reads bound both returned records and scanned records; missing or corrupt ledger rows remain explicit failures.

The diagnostic registry records typed `Diagnostic` occurrences with stable catalog codes, bounded
public context, occurrence IDs and causal references. Direct/transitive/system
error contracts are checked against actual reporting. Journal failures retain
an emergency diagnostic path and existing effect truth. Source-state quota
failures expose their dimension and measured current/required/projected/limit
facts. [The diagnostic guide](../current-how/typed-errors-and-diagnostics.md)
contains the precise reporting and truncation rules.

Accepted-value facts eligible for source-state projection record the producer's
finite authority and authority epoch. Source projection reads coverage from
Journal and resolves the accepted and retired records through Evidence. It uses
the committed authority fields to classify the historical handler. Malformed authority fails
transactionally before the projection cursor advances. Structural facts without
an accepted value and content identity establish no source record. Earlier storage formats are rejected before mutation; loose legacy acceptance facts cannot establish current authority.
The pure failure values live in `shared.errors.failures`; normalization,
occurrence registration, mandatory facts and optional observation have separate
functional owners.
