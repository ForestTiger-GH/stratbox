# Normalized source state

This owner derives query state from verified `acceptance.committed` manifests,
`source.observed` events and `accepted.retired` references. Replay, capacity
estimation and canonical validation share the projection interpreter. The
canonical accepted-use ledger owns committed authority and direct dependencies.

## Physical layout

| Table | Identity | Meaning |
|---|---|---|
| `result_index` | Stream and accepted ID | One compact result, basis identity, qualification summary and immutable record/payload references. |
| `source_coordinates` | Stream and coordinate fingerprint | Exact source or family coordinate, material and semantic dimensions. |
| `source_links` | Stream and link ID | A distinct accepted source use, including input role, qualification, proof identity and ordinal. |
| `observations` | Stream, coordinate, observation and evidence identity | Compact observed revision; an evidence reference resolves its proof. |
| `representation_index` | Stream and exact relation ID | A representation-producing accepted use targets a specific accepted use. |
| `current_pointers` | Stream and fold key | Latest exact link or observation under its effective comparison basis. |
| `projection_meta` | Stream | Schema epoch, generation, durable applied cut, observed tail and coverage. |
| `history_retention` | Stream | Declared retired history floor. |
| `usage` | Hot or archive tier | Exact budgeted row count and UTF-8 logical payload/key bytes. |

There is no rich per-coordinate result. An output with 4,000 distinct uses has
one result row, 4,000 compact links and at most 4,000 coordinates and current
pointers. Full assessments and certificates remain in immutable evidence.
The result carries bounded counts, a basis fingerprint, references and at most
16 effect IDs. More effects mark `effects_complete=False`, so pure processing
assessment requests reconciliation instead of declaring reuse.

`MemorySourceState` uses this layout in an in-memory SQLite database. It shares
transactional and paging behavior with `SQLiteSourceState` and advertises a
session-local provider identity. The persistent provider uses WAL and FULL
synchronous writes; both reject incompatible storage epochs.

## Replay and equality

`SourceStateIndex.advance(journal)` reads unfiltered contiguous pages, resolves
manifest records and builds a finite normalized batch. Every row, current
pointer, quota update and checkpoint is committed in one projection transaction.
Acknowledgement follows that commit. Lost acknowledgements replay safely;
conflicting immutable rows reject the complete page. A pruned prefix requires a
verified existing checkpoint and otherwise raises `source_state.history_missing`.

The material-coordinate set and processing basis are hashed once per accepted
use. Per-link folds add the exact coordinate, role, qualification and repeated
use slot. Observation folds include comparison scope and choose by observation
time, then committed sequence. Multiple ports can carry the same observation;
its immutable observation core stays fixed while proof and retained-reference
information merge. The proof reference points to the independently retained
observation proof, which binds the actual evidence-producing accepted use.

Representation resolution follows at most 128 exact relations at the read cut.
A matching content identity qualifies an existing relation and never chooses a
new logical target. The latest ephemeral occurrence remains ephemeral; a
historical exact retained occurrence can be selected explicitly in history.

## Bounded reads

`read(keys, stream_id=..., limit=..., max_bytes=..., scan_limit=...,
cursor=..., view='current')` returns `SourceStatePage`:

- `results` contains each accepted use once per page.
- `matching_links` carries the exact matching source uses separately.
- `observations` contains compact source observations.
- `checkpoint`, `complete` and `coverage_reason` distinguish a satisfied
  required cut, projection lag, retired history and an incomplete page.
- `next_cursor` binds query, stream, query kind, schema, generation and cut.

Source keys use exact non-null issue/asset fields and wildcard `None` fields.
Up to 1,000 keys enter a temporary indexed query table, avoiding an unbounded
OR expression or SQLite variable expansion. Paging uses stable composite
keysets. A SQLite progress budget bounds query execution work; an exhausted
budget refuses the read explicitly. Serialized headers, result summaries,
matching links and continuation metadata all count toward the byte budget.

`result(AcceptedUseRef, max_bytes=...)` validates the exact value identity.
`links(AcceptedUseRef, budget=SourceStateReadBudget(...))` reads all uses,
including family-only coordinates. A changed generation expires a cursor;
readers never combine rows from different projection cuts silently.

The page count selects link/observation positions (or direct result positions
for an accepted-ID lookup). Unique result summaries are included once alongside
those positions, so a source page contains at most twice the configured position
count plus its fixed envelope. The byte budget applies to the complete serialized
page, including both collections and the query-key envelope. Execution work is
bounded separately by the SQLite virtual-machine progress budget.

Pure processing assessment uses explicitly checked physical availability for
its reuse entrance. Canonical payload restoration remains an explicit
`box.evidence.value(exact_accepted_use, max_bytes=...)` read which validates the
current canonical accepted use. Payload retention by itself does not expand the
processing policy or manufacture external effect completion.

## Maintenance and recovery

Default row cap: 4,096 bytes. Configured hot, archive, per-row and read budgets
remain separate. `storage_usage()` reports logical counters and SQLite/WAL/SHM
physical bytes separately. `recovery_metadata()` includes only stable logical
metadata, so a consistent backup can be compared with its live cut.

`projection_capacity(stream_id)` reads the durable usage and applied cut together.
It holds one checkpoint slot's full row allowance aside for cursor growth.
`projection_delta(fact, records=..., data=...)` uses the replay interpreter to
bound a prepared candidate's normalized rows and current pointers before its
canonical commitment. The estimate charges candidate rows as new, so shared
coordinates and replaced pointers release unused headroom after projection.
The canonical ledger owns outstanding charges, including committed work beyond
the source cut; this derivative store does not create a second durable acceptance
reservation. `SourceStateIndex` reports the new capacity cut only after the
projection commit and journal acknowledgement both succeed.

`SourceStateRetention` archives or discards whole accepted-use groups. Current
pointers and host-protected accepted IDs preserve required rows. Explicit current
retirement consumes the same finite work budget. A group larger than the budget
refuses atomically and reports its minimum required row count. Discard declares
a history floor and never changes the applied journal cut. Canonical proof
retirement belongs to the ledger owner and its dependency-root checks.

`export_checkpoint()` uses the SQLite backup API, verifies integrity and writes
a standalone snapshot. `checkpoint_view()` opens it read-only without sidecar
creation. Integrity checks cover foreign keys, real logical byte counts,
result/link cardinality, current targets, stream ownership and applied horizons.
`accepted.retired` is also replayed. Its exact accepted references remove the
corresponding result, links, current pointers, representation relations and
unreferenced coordinates from either tier in the same page transaction.
Observation summaries remain independent: their canonical proof objects have
separate observation roots. A verified seed followed by a retirement suffix
therefore produces the same projection as the live owner.

`observation_proof_referenced(ObjectRef)` uses an exact full-reference
fingerprint index across both tiers. Profile proof retirement checks this guard
before releasing a canonical observation root. A different realm or object kind
with similar content cannot match the guard.

Cross-owner evidence closure is verified by recovery packaging.

`validate_against(journal, evidence=evidence)` checks retained projection rows against a stable
canonical cut after suffix replay. It reconstructs one accepted result and its
source links at a time, verifies exact coordinates and representation relations,
and binds observation identity, content and sequence to the independently rooted
proof. Source indexes and current-pointer ordering must match that evidence.
Self-consistent SQLite rows and recalculated file hashes alone cannot qualify a
fabricated seed. Total row, total byte and individual-object budgets bound this
check; intentional history discard remains valid because only surviving groups
are required.

Relevant checks live in `tests/core_target/test_source_state_*`, pure processing
assessment tests and the selective restart integration fixtures. Run
`scripts/probe_source_state.py` for a measured 15,000-row scientific fixture
with 1, 10, 50, 100, 1,000 and 4,000 distinct source uses and capacity fault
injection inside each group.
