# Canonical state and immutable evidence

Stratbox keeps accepted occurrences, immutable proofs and compact facts in one
canonical store. `StateEvidenceStore` binds separate views for history, evidence,
acceptance, capacity and subject-specific operations to the same physical owner.
A Source State query reports a bounded projection cut. An observer receives the
compact committed event through optional delivery.

## Contents

1. Owners and identities — distinguish stored bytes, accepted uses and projections.
2. Acceptance transaction — locate the durable boundary and resolve a lost reply.
3. Compact facts and explicit reads — choose a bounded query.
4. Source State — interpret an index cut and its replay position.
5. Authority and dependencies — verify a specific claim and its direct inputs.
6. Retention, resources and recovery — preserve the evidence required for transfer.

## 1. Owners and identities

| Owner | Responsibility | Persistent representation |
| --- | --- | --- |
| `core.storage.evidence` | Owns the canonical transaction, immutable object publication, shared capacity, subject-specific indexes, retention and storage recovery | Facts, groups, accepted uses, product editions/slots/transitions/deliveries, authority rows, edges, roots and consumer cursors in one `ledger.sqlite`, with verified content-addressed objects |
| Journal view | Appends ordinary facts, reads compact history and manages consumer coverage, archival and pruning | One ordered stream within the canonical ledger |
| Evidence read view | Resolves compact facts, exact groups, accepted values, proofs, authority and bounded dependencies | Verified reads against the same committed cut |
| `core.runtime.source_projection` | Binds Journal, Evidence, Source State and capacity reconciliation | Operating profile and execution bindings |
| `core.storage.source_state.projection` | Replays canonical groups and retirements | Durable apply, then acknowledgement |
| `core.storage.source_state` | Unique result summaries, distinct source links, observations, current pointers and query horizons | Separate normalized SQLite projection |
| `core.effects` | External intent, uncertainty and confirmed receipt | Independent effect owner |
| `core.notifications` | Selected committed events and delivery intents | Subscription policy, cursor, consumed positions and pending intents |
| `sdk` | Explicit value, evidence, authority, dependency and projection reads | Bound calls to these owners |

An `ObjectRef(kind, schema, digest, size, realm)` identifies immutable canonical
bytes. Reads verify all five fields. The fixed portable registry admits semantic
types; decoding imports no types from a stored module name and executes no
serialized code. Large value encodings use fixed-size chunks and bounded-fanout
manifests. A reference alone establishes no source or validation authority.

Declared native scientific payloads use a separate finite registry of trusted
codecs bound from the selected catalog before execution. Stored descriptors bind
the codec ID, schema and declaration identity; they select only an installed
matching codec. They never name an arbitrary import or serialized callable.
Only codecs actually used become durable journal/recovery requirements. Native
payload chunks and their exact retained dependencies remain inside the verified
immutable closure.

An `AcceptedUseRef(stream_id, accepted_value_id, value_identity)` identifies the
exact committed producing occurrence. Equal content in another occurrence can
carry different qualifications. Runtime selected inputs, persisted records,
source summaries and SDK results preserve that distinction.

## 2. Acceptance transaction

Workers seal and validate private outputs and stage portable value payloads under
preparation leases. The coordinator reserves the selected command group and
exposes `committing` while publication is pending. Command and structural groups
both use `core.storage.evidence.acceptance` to establish the outcome for the exact
candidate through the store's acceptance view. `SQLiteStateEvidence` owns the
physical transaction.

1. Immutable records, value chunks, proofs and manifests are published and synced.
2. One SQLite transaction installs the group, accepted uses, qualified authority
   rows, direct dependencies, basis-use rows, protected roots, any associated
   product-edition rows, the compact event, pending projection charges and the new
   stream tail.
3. Only after that transaction succeeds do runtime accepted indexes and final
   output status become visible.

A failure before commit leaves no accepted prefix. Unreferenced staged objects
are collectible. If a write raises without a known conflict, the acceptance
protocol resolves the same commit ID, ordered members and normalized context once.
A matching commitment returns the original fact. Proven absence preserves the
write failure, different content yields `acceptance.commit_conflict`, and an
unreadable or unverified outcome yields `acceptance.commit_unknown`. Unconfirmed
outputs stay unavailable to the run. Earlier independent command groups remain
historical evidence when another command or enclosing operation fails.

If the SQLite transaction exits with an error after committing, the owner
checks the exact stored group, fact and ledger tail under its writer lock. A
proven commit keeps its capacity charge and refreshes the in-memory tail and byte
count before any further use. An unverifiable transaction outcome requires the
provider to be reopened. A reopened persistent provider can reconcile the exact
candidate against the stored ledger.

The commit records the producing action, policy, method and target identities,
qualification, processing basis, selected direct uses and the accepted proof.
Replay uses those historical facts rather than a later catalog interpretation.
Scope forwarding stores exact child references and structural membership paths;
it creates no additional producer authority.

Portable scientific values can be reconstructed with `box.evidence.value(ref)`.
A stable accepted occurrence can retain its exact `AcceptedUseRef`, value
identity and canonical proof with a `session_only` body; its value-read entrance
then reports payload unavailability. Transport/evidence control carriers,
including carriers nested inside another value, are excluded from canonical
value storage. Physical retained material receipts remain a separate entrance.
`payload_durability` distinguishes volatile memory storage from a durable ledger.

A mutable operational state without an admitted value identity is retained only
as a verified `output.record` in its atomic group. It creates no `AcceptedUseRef`
or Source State result row. Canonical siblings in the same group still commit
and project normally, while the native carrier lives in the open runtime result.
This explicit session-only shape does not excuse a malformed `accepted.record`:
missing or partial canonical identities still reject the group.

Repeated ports can share the portable encoding of one sealed owning generation
within the same journal realm. Each logical consumer receives a fresh preparation
lease and a distinct accepted occurrence. Shared immutable proof fields have a
separate owner-local planning cache keyed by exact immutable object identity and
tuple structure, with collision checks. Nested mutable evidence, mutable coverage
or an aliased mapping disables that reuse. These optimizations reduce repeated
encoding; they establish neither authority nor independent retention roots.

Proof planning is bounded by 1,024 field entries, 4,096 planned objects and
16 MiB including retained inputs, encoded bytes and bookkeeping. Internal object
verification tickets have separate limits of 4,096 entries and 4 MiB of metadata.
First publication verifies the object bytes. Tickets are valid only inside the
owning generation while its verified object stamp remains unchanged. Public
evidence/value reads, integrity checks, export and recovery continue to verify
the full admitted byte content. Eviction, failed commitment and object collection
therefore affect cost or require re-preparation, without changing canonical truth.

## 3. Compact facts and explicit reads

`StateEvidenceStore.open(...)` and `StateEvidenceStore.memory(...)` use the same
commitment protocol. Memory storage promises process-local lifetime. The
persistent owner uses SQLite WAL with FULL synchronization and durable
create-only immutable publication under one cooperating writer lock. Its
qualification assumes a local filesystem.

Events contain identities, finite selectors, counts and references. Growing
source uses, assessments, coverage, diagnostic bodies, dependency lists, scope
requirements, member outcomes and origin lists live in immutable objects.
`store.evidence.resolve_fact` verifies the exact committed envelope before
resolving its detail. It can verify a retained group's envelope after its compact
fact has been pruned. Acceptance reads also verify the canonical group and
manifest. Writers use the subject-specific entrance for source observations so
the observation's coordinate and proof root commit with its compact fact.

For a particular occurrence, read its compact summary first. Request proof
fields from `accepted_record` when the claim requires them. For a group, use
`acceptance_page` to scan compact members. A dependency query follows direct
edges in either direction and preserves its first page's horizon.

Within `core.storage.evidence`, `acceptance_reads` operates on the physical
owner's locked connection and object view. A page binds its stream, generation
and tail under the lock. Separate limits apply to items returned, rows scanned
and bytes read. The `proofs` module reads the selected evidence paths.
`fulfillment` handles the obligation-specific query. During integrity checks,
`validation_reads` provides a private bounded cache for that cut.

Journal pages expose stream, scanned interval, retained floor and observed tail.
Record, scan and byte limits are independent. A filtered empty page can still
advance the scanned position. An acknowledgement must match the exact committed
page. Pruning requires every registered consumer to cover the requested prefix.

Diagnostics retain fixed selectors for rule matching while their full context
uses an explicit detail read. Optional observation remains independent of business
success. A required publication failure preserves emergency diagnostics and the
independent truth of any external effect receipt.

## 4. Source State

One accepted result has one summary. Each distinct `SourceUse` has a source link,
including its role, qualification, coordinate and provenance. Several uses of the
same source remain distinguishable. Shared coordinates have their own rows.
Source queries return unique result summaries and the matching links separately.
Proof bodies and scientific payloads are referenced rather than repeated in these
rows. The default per-row limit is 4 KiB.

`SourceStateQuery` binds filters and query shape; `SourceStateReadBudget` bounds
records, encoded page bytes and scanned rows. Continuations bind stream, query,
generation and projection horizon. Results state their applied cut, coverage and
continuation explicitly. A retired or incompatible continuation is rejected.

Current selection uses explicit pointers. Historical reads use a declared
retention horizon. A query never treats missing history, an incomplete page or a
matching content hash as proof that a reusable result exists. Scientific
interpretation continues to belong to the domain methods.

Replay reads certified pages from Journal and resolves exact records from
Evidence. It commits projection rows, derived indexes and the applied checkpoint
atomically, acknowledges the journal, then releases the covered projection
charge. A crash between apply and acknowledgement replays idempotently.
`accepted.retired` removes exact result links and pointers in
the same projection transaction, including when replaying a suffix over an older
recovery snapshot. Observations retain separately rooted proofs.

## 5. Authority and dependencies

An `AuthorityQuery` names the subject, exact accepted use and optional source,
producer or component value binding. The response distinguishes authorized,
unproven, mismatched and retired state. A bare subject or content hash cannot
select an authoritative history record. Qualified component evidence retains its
exact parent occurrence and component value binding.

An exact authority point query binds the accepted occurrence, value identity,
producer and indexed witness position, then verifies the corresponding bounded
immutable proof path. It can establish that single qualification without loading
the entire assessment or source-use vector. Full integrity and recovery checks
still recompute all semantic authority rows and the witness-position bijection,
along with direct edges, group membership, producer bindings and object closure.
Repacking a damaged index with new package file hashes cannot make that
inconsistency valid.

Each direct dependency is stored once. Forward and reverse queries use indexed
edges with bounded pages and a bound horizon. Descendant inspection follows these
pages explicitly. No transitive closure is copied into every result. This layer
reports dependencies; automatic invalidation and scientific recomputation policy
belong to subsequent work.

Structural expansion preserves existing accepted expressions. Repeat retains
its exact predecessor reference, while Map/Collect/Dispatch retain the selected
member or forwarded data reference. Plain tuple/list member projections use a
canonical ordinal path and preserve the exact parent occurrence even when two
members have equal values. Such a member view establishes ancestry only;
scientific component authority keeps its separate typed qualification boundary.
Dispatch inspection remains the declared branch-selection contract.

## 6. Retention, resources and recovery

Facts, active accepted uses, groups, observation proofs, read pins and preparation
leases protect immutable objects. Collection shares the writer boundary with
publication. Incremental marking has scan and read-byte budgets; sweep begins only
for a complete unchanged root cut. Changed or substituted orphan files fail
closed. Explicit accepted retirement preserves live dependencies, reader pins and
unread consumer coverage. Its canonical change and retirement event are atomic.

The `retention` module computes reachable immutable objects. A change to the
ledger horizon, retained floor, generation, read pins or preparation leases
invalidates the previous mark. The SQLite owner checks that cut under the
writer lock before sweeping. For file copies or removals, use the separate
`core.materials.maintenance` operations.

The operating profile delegates retention planning and execution to
`core.runtime.maintenance`. A typed `MaintenancePolicy` names the requested
history and canonical retirement.
The profile previews the actual cut and rechecks it under a quiescent admission
barrier. Current projection references, explicit pins, unknown effects, pending
notification intents, current product editions and pending product deliveries
block unsafe canonical retirement. Automatic maintenance
archives derived history and collects orphans; it never silently retires scientific
authority. Owner quotas, physical volume reserve and projection backlog are
separate admission constraints. Same-volume paths share one free-space measure.

Recovery **`stratbox.recovery.v4`** exports a verified ledger snapshot, product
edition/publication/delivery indexes, the complete required immutable and native
payload closure, projection seed, effect/notification evidence and scoped
physical references. The independent verifier checks SQLite integrity, owner
schemas, logical counters, exact file inventory, roots and semantic consistency.
It also reconciles canonical publication and delivery proofs with their exact
Effects receipts and physical member outcomes. A package with external physical
dependencies declares that guarantee explicitly.

Restore holds the original profile lock and canonical writer fence. It compares the
saved cut with the authoritative original suffix, preserves later effect receipts
and uncertainty, and replays later acceptance and retirement facts. Later product
editions, slot transitions and delivery outcomes retain their exact canonical
identities and protected roots. Required native codecs are admitted before
destination mutation, including requirements introduced by the surviving suffix.
Retired canonical rows and removed authority stay retired. Provider scope and
immutable byte identity remain part of every external dependency check.

The physical owner uses `integrity` for opening checks and full relational
validation. `checkpoints` exports a detached database copy and stages the
verified suffix. The existing `SQLiteStateEvidence` writer installs the suffix,
checks integrity and enforces size bounds inside one ledger transaction.
A failed installation rolls back its authority rows and tail. Immutable
objects already staged remain subject to ordinary collection.

A backup can precede a later subscription or a delivery acknowledgement.
Recovery compares overlapping history, chooses the surviving notification
snapshot when available, and validates the selected queue against the merged
journal, evidence and effects. Each check uses that snapshot's own metadata.
Conflicts stop transfer before the original writer is marked closed. See
[notification recovery](../current-how/action-notifications.md#5-recover-a-queue-with-the-journal)
for pending and uncertain handoffs.

The storage epoch is **4**. Older profiles and recovery v2/v3 packages are rejected
before mutation. Existing epoch-4 profiles and v4 packages open directly through
the canonical store using their original schema and identities. Subprocess
interruption tests qualify process-crash behavior under a cooperative local
writer and filesystem.
