# Compact journal and canonical ledger

`MemoryJournal` and `SQLiteJournal` implement the same canonical storage port.
The persistent provider owns one local stream, writer fence, `ledger.sqlite`
and immutable `objects` directory under storage epoch 4.

`commit_acceptance` commits a complete group with its compact event, exact
accepted uses, authority indexes, direct dependencies and protected roots.
`resolve_commit` checks the same ordered members and context against a committed
group. The [evidence owner](../../storage/evidence/README.md) calls these ports
to establish acceptance for both command and structural outputs. The adapter
verifies an interrupted transaction before it reports a committed fact or
allows further use. An inconsistent cut requires reopening the provider.
`acceptance_records` and `resolve_fact` verify canonical envelopes before reading
objects. `value` reconstructs an exact accepted portable payload under a byte
budget. Generic append cannot manufacture acceptance or retirement commitments.

Canonical providers expose `prepare_value(value, lease_id=...)`,
`retain_prepared(ref, lease_id=...)` and `release_prepared(lease_id)` alongside
commitment. The retainer protects the exact prepared payload for a new consumer
lease under the owner lock. It returns `False` for a closure already reclaimed
by authorized collection; realm, corruption and unexpected-loss errors retain
their typed failure. The runtime requires this provider entrance explicitly.

`reserve_work` and `release_work` own finite admission leases. Actual commitment
consumes exact ledger and projection charges while preserving competing work
and configured settlement service capacity. `bind_source_state` reconciles the
durable projection cut; pending charges release only after its durable ack.
Usage exposes live reservations separately from committed occupancy. Recovery
requires a drained cut and preserves pending projection charges across restart.

Pages bound records, bytes and scanning. Registered consumers protect their
unread interval. Canonical retirement emits a replayable event. Independent
accepted/group/observation roots and bounded read/preparation leases protect
objects after journal pruning. Collection uses a stable root cut.

Recovery exports a SQLite snapshot and verified required object closure; suffix
recovery preserves canonical retirement and the original writer boundary.
See [State & Evidence](../../../../../docs/architecture/state-and-evidence.md).
