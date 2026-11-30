# Execution facts and causal observation

The fact publisher in `core.observability` journals accepted outputs, scope outcomes, physical work and effects with run, scope, attempt and command identities. Mandatory append precedes accepted-use authority and successful result publication; an in-flight status snapshot can expose the transition being settled. Physical reuse retains independent logical scopes. Observers consume committed facts and may project progress; journal truth is the notification input.

`MemoryJournal` and `SQLiteJournal` expose compact committed events. The durable
provider uses a canonical transactional SQLite ledger and verified immutable
objects. One command's acceptance group commits atomically before runtime
accepted state becomes visible. During reserved publication the task reports
`committing`. The [State & Evidence architecture](state-and-evidence.md) defines
the exact owner boundaries, read budgets, retention and recovery guarantees.

A failed optional observer does not change a business result. Missing required journal coverage remains visible and prevents claims that depend on those facts. Byte bodies and credentials do not belong in event summaries.

Each journal has a stream identity. A persistent journal restores it after restart. Notification cursors bind to that identity and reject a fresh stream with overlapping sequence numbers. File reads bound both returned records and scanned records; missing or corrupt ledger rows remain explicit failures.

The diagnostic registry records typed `Diagnostic` occurrences with stable catalog codes, bounded
public context, occurrence IDs and causal references. Direct/transitive/system
error contracts are checked against actual reporting. Journal failures retain
an emergency diagnostic path and existing effect truth. Source-state quota
failures expose their dimension and measured current/required/projected/limit
facts. [The diagnostic guide](../current-how/typed-errors-and-diagnostics.md)
contains the precise reporting and truncation rules.

Accepted-value facts eligible for source-state projection record the producer's
finite authority and authority epoch. Source projection consumes those committed fields instead of asking a
later catalog to classify a historical handler. Malformed authority fails
transactionally before the projection cursor advances. Structural facts without
an accepted value and content identity establish no source record. Earlier storage formats are rejected before mutation; loose legacy acceptance facts cannot establish current authority.
The pure failure values live in `shared.errors.failures`; normalization,
occurrence registration, mandatory facts and optional observation have separate
functional owners.
