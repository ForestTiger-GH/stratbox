# Immutable evidence and canonical accepted uses

This owner composes the SQLite ledger, immutable object store, capacity and
writer fence under one publication and collection lock. The memory provider
uses the same protocol for a session-local lifetime.

| Entrance | Responsibility |
|---|---|
| `StateEvidenceStore` in `store.py` | Composes stable views for one owner and handles checkpoints, integrity, retirement and collection. |
| `store.journal` | Appends ordinary compact facts and manages history, pages and consumer coverage. |
| `store.evidence` | Reads exact accepted occurrences, values, resolved facts, authority and bounded dependencies. |
| `store.acceptance` | Stages prepared values and commits or resolves the exact output candidate. |
| `store.capacity` | Reserves work and reconciles applied projection capacity. |
| `store.lifecycle`, `store.products` | Carry subject-specific change and product operations for the same canonical ledger. |

`sqlite.py` implements the physical transaction and writer boundary.
`recovery.py` imports the authoritative suffix under that boundary.

## Identity and publication

A content digest identifies immutable bytes. An accepted-use reference identifies
the particular committed occurrence that produced authority over a value.
Source-use and validation authority queries bind that exact occurrence, its
producer and the requested subject. Equal value content does not transfer
authority between occurrences.

Prepared portable values hold a temporary lease while their immutable objects
are published. The canonical owner commits the complete member set, authority
and dependency rows, protected roots and compact event together. The acceptance
protocol returns the confirmed journal fact or propagates a refusal, conflict
or unknown outcome. Publication can leave unreferenced objects after interruption.
Collection reclaims them under its finite budget.

`prepare_value` stages a payload, `retain_prepared` verifies and roots an existing
exact payload for a new lease, and `release_prepared` ends that lease. A custom
canonical provider implements all three entrances. A collected reuse candidate
returns `False` from the retainer and can be prepared again; typed realm,
corruption and unexpected-loss errors propagate to the caller.

Every object read verifies the realm, size, digest, kind and schema before
restoring its admitted portable value. Object paths are create-only and reads
reject links or unexpected filesystem entries. Reference manifests use bounded
fanout, allowing large groups to keep a compact root.

## Separate physical and logical budgets

The journal's compact fact ceiling, one immutable object's physical ceiling and
a restored value's logical ceiling serve different purposes:

| Limit | Bound |
|---|---|
| `max_record_bytes` | One encoded journal fact. |
| `max_object_bytes` | One immutable object's encoded bytes. |
| `max_value_bytes` | One logical value's portable representation before compression and after reconstruction. |
| `max_payload_validation_bytes` | Aggregate decoded bytes of unique reachable payloads during integrity or recovery validation. |
| `max_acceptance_groups` | Canonical commitment groups, including idempotency tombstones. |
| `max_authority_rows` | Exact authority index rows. |
| `max_basis_uses` | Normalized actual basis-use rows across all accepted occurrences. |
| `max_changes` | Canonical scoped change observations and their protected proof lifetimes. |
| `max_ledger_bytes` | Allocated SQLite ledger pages, checked before commitment. |
| Object count and aggregate object bytes | The entire retained immutable object store. |
| Read and collection budgets | Work and bytes admitted by an individual operation. |

Large logical values use bounded compressed chunks and a verified manifest.
Chunking keeps each physical object below its own ceiling. Decompression and
reconstruction remain subject to the logical value limit and the caller's read
budget; compressed size alone cannot qualify the restored value. These limits
describe the owner contract rather than a public chunk-file format.

The canonical owner also owns a bounded ephemeral proof-planning cache with up to 1,024
field entries, 4,096 planned objects and 16 MiB of retained immutable input,
encoded bytes and metadata. `usage()` exposes `proof_plan_entries`,
`proof_plan_objects`, `proof_plan_bytes` and the corresponding `proof_plan_max_*`
limits. Failed publication can leave cache occupancy, and collection can reclaim
the corresponding unrooted objects. Cache entries grant no authority or roots.
Public reads, integrity and recovery still verify actual bytes independently.

`store.evidence.value(exact_accepted_use, max_bytes=...)`, also exposed through
`box.evidence.value(...)`, validates the current canonical occurrence and its
value identity before returning the restored value. Portable decoding uses the
active admitted type registry. Live request, transport and control carriers
remain subject to payload-retention admission and can be session-only.
Canonical authority metadata can therefore survive a runtime result whose
native body has no admitted portable representation. Payload summaries declare
`session_only`, `volatile` or `durable` explicitly.

## Retention, proofs and recovery

Accepted-use, commitment-group and source-observation roots have separate
lifetimes. Consumer acknowledgements protect unread journal intervals. Prepared
value leases and active read pins protect in-flight evidence. Pruning journal
facts changes the replay horizon while independently rooted evidence remains
available.

Accepted-use retirement removes its active authority and publishes a replayable
retirement event. Source-state projection applies that event transactionally.
Independent observation proofs bind observed identity and content to their exact
canonical sequence, including after the producing occurrence is retired.
Profile maintenance checks whether the source projection still retains that
exact proof before releasing its observation root.

Collection traverses a stable root cut with explicit scan and byte budgets.
Deletion begins only after that mark is complete; a changed root cut restarts
marking. Physical usage reports account for the object store and SQLite files
separately from logical journal and projection counters.

Recovery copies a consistent ledger snapshot and verifies the required immutable
closure. External material and dataset dependencies retain their own inventory
and provider checks. Validation resolves actual payload content and dependencies
within the aggregate decoded-byte budget. Every surviving canonical root enters
dependency traversal, including a historical group with retired accepted uses.
The [normalized source-state owner](../source_state/README.md)
then validates its surviving rows against exact canonical records and observation
proofs after suffix replay. Recomputed file hashes alone cannot qualify a
fabricated projection seed.

See the [State & Evidence architecture](../../../../../docs_old/2.0/architecture/state-and-evidence.md)
for the complete transaction and recovery contract.


## Exact lifecycle evaluation

Actual basis vectors and scoped qualification claims commit with the accepted
occurrence. Their immutable proofs remain distinct from normalized lookup rows.
Basis and qualification pages verify each returned witness against the exact
occurrence. A canonical change requires a competent receipt and an actual
consumed candidate identity; scientific invalidation requires a scoped failed
qualification. Change evidence stays rooted independently of scientific status.

Currentness reads use an explicit canonical knowledge cut and the basis cut
captured before execution. They traverse exact data operands under one total
proof and scan budget. A changed relevant basis between command start and
acceptance preserves the historical occurrence while preventing a current
assertion. Physical acquisition ancestors rely on their exact acquisition
authority; scientific inputs require competent scoped qualifications. Conditional
use requires explicit permitted assumptions, which remain in the assessment.

Reverse impact follows indexed basis uses and direct accepted-use edges. Its
authenticated continuation preserves the query, cut, visited occurrences and
finite frontier. Unknown scope overlap remains potential impact. Retention or
generation changes invalidate the cursor. Depth, frontier, proof and work limits
produce an explicit incomplete result or typed refusal. These evaluations do not
rewrite scientific values or replay external effects.

The retained change horizon is independent of the journal fact floor. A separate
committed change count and reserved event admission protect index completeness;
change indexes and their exact proof roots remain retained. Unrelated retirement
or fact pruning does not invalidate retained scientific data. Each new assessment
still needs a fresh canonical cut and verifies every relevant occurrence and
retirement. A missing retained change index refuses a current assertion. Recovery
copies and validates this horizon with the same canonical ledger transaction.


Currentness compares consumed identities with the qualified head of the retained
scoped change history, including changes known before execution began. Explicit
previous-to-candidate transitions establish order. Qualified reversions can
restore an exact basis; conflicting branches remain disputed. A fresh execution
cut alone cannot reestablish a superseded method, reference or source revision.
Pinned evaluation preserves historical basis while honoring scoped revocation.

Qualification suitability also has an explicit `qualification_only` request and
result marker. It verifies required exact positive claims and retained scoped
negative evidence independently of ordinary version freshness. Local accepted
membership proofs can be assessed without promising a complete temporal basis.
Incomplete revocation queries never establish suitability. A source or rule
change cannot assert a result successor. Exact `result_superseded` observations
instead bind two qualified `SourceDataset` or `DerivedDataset` occurrences in
the same fully known scientific slot, producer, output and selected purpose.
Their independently current successor cannot consume the replaced result or
already superseded scientific operands. Scientific claim/body proofs, unique
normalized row meaning, method settings and selected control intent are checked
under the canonical lock; content equality supplies no occurrence authority.

Latest currentness returns a unique exact terminal `successor` only for the
queried result itself. Chains resolve within the total scan and proof allowance;
two independently current terminal results are disputed. A proved stale branch
does not compete with a current terminal; incomplete branch evidence prevents
selection. Explicit convergence can establish one terminal. A consumer of an
older operand becomes stale.
Pinned and as-of reads preserve historical science while honoring revocation.
Both bodies and bounded dependency proof closures remain rooted for relation
readback, pruning and recovery. This relation supplies no publication, delivery
or product edition authority.

Source byte editions use the logical source coordinate and representation
namespace, with exact material identity and canonical source attribution.
Recording a source transition verifies both accepted witnesses and their actual
acquisition clocks, then roots those compact records and proof closures for the
change lifetime. A changed candidate needs a later acquisition; reusing an old
observation cannot establish a reversion. Caller observation time supplies no
official publication date. Latest evaluation compares the qualified head with
the newest actual acquisition frontier, including repeat observations of earlier
bytes. A later observation of the current bytes stays compatible with that head;
different bytes require a new explicit transition. Older transitions cannot
overwrite a newer observed head, and conflicting tied clocks remain unknown.
