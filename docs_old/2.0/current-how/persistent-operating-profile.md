# Persistent operation, retention and verified recovery

The built-in `LocalProfile` exposes one coordinator and one canonical store writer
on one host. Its core `OperatingProfile` owns durable effect state, source-state
projection, notification outbox and immutable file/dataset providers. The host
still chooses its finite requests, recurring cadence, scientific scope and
maintenance policy. Opening the profile starts no polling workload.

This profile qualifies cooperative local ownership and the tested SQLite and
filesystem operations. It makes no distributed-writer, remote-filesystem,
machine-failure or power-loss claim. The SQLite database, its sidecars and local
locks belong on the same qualified host. The profile's held operating-system
anchor excludes another profile owner and is released when its process exits.

## Contents

1. Open one explicitly owned profile — providers, budgets and ownership lifetime.
2. Derive readiness for the concrete request — bound methods and deferred evidence.
3. Keep each growing state class explicit — retention, current bases and reserves.
4. Export a coordinated recovery package — a verified cut and exact dependencies.
5. Restore with explicit ownership and occurrence rules — exclusive transfer and evidence.
6. Qualification and application boundaries — the supported operating envelope.

## 1. Open one explicitly owned profile

The SDK handle composes catalog discovery and invocation around the core
profile's single service. Opening `profile.box.session` repeatedly returns that
same owner and uses the profile's existing activation. Administrative reads and
maintenance can run before the first session opens. The first attachment waits
for any active maintenance cut. Runtime provider construction, reserve checks,
retention and recovery remain independent of SDK imports and catalog presentation.

| Responsibility | Canonical owner |
| --- | --- |
| Operating limits and state lifecycle | `core.runtime.profiles` |
| Capacity admission and bounded maintenance | `core.runtime.maintenance` |
| Canonical accepted uses, product editions/publication/delivery indexes, compact journal and immutable object roots | `core.storage.evidence.store.StateEvidenceStore` |
| Normalized source, result, representation and current-state indexes | `core.storage.source_state` |
| External mutation authority and durable receipts | `core.effects` |
| Notification preparation, delivery and queue checkpoints | `core.notifications` |
| Coordinated package export, verification and writer transfer | `core.recovery` |
| Public catalog selection and invocation | `sdk.LocalProfile` and `sdk.StrategyBox` |

```python
from stratbox.sdk import LocalProfile, PersistentLimits, MaintenancePolicy

limits = PersistentLimits(
    min_free_bytes=256 * 1024**2,
    projection_reserve_records=1000,
    projection_reserve_bytes=16 * 1024**2,
    max_projection_backlog=100_000,
    admission_high_watermark=0.8,
    admission_low_watermark=0.6,
    journal={"max_record_bytes": 16 * 1024,
             "max_bytes": 64 * 1024**2,
             "max_objects_bytes": 512 * 1024**2,
             "settlement_reserve_records": 8},
    source_state={"max_records": 200_000, "max_bytes": 512 * 1024**2,
                  "max_archive_records": 2_000_000,
                  "max_archive_bytes": 4 * 1024**3},
    effects={"max_receipt_bytes": 1024**2,
             "max_hot_receipts": 10_000, "max_hot_bytes": 64 * 1024**2,
             "max_retention_basis_bytes": 64 * 1024**2},
    notifications={"capacity": 10_000, "history_limit": 10_000},
)

with LocalProfile("state", artifact_root="retained", limits=limits,
                  provider_discovery=False) as profile:
    box = profile.box
    sources = box.sources.list(domain_id="cbr", limit=20)
    page = profile.journal.read_page(limit=100)
    usage = profile.usage()
```

These numbers are an example configuration, not a measured universal workload
envelope. Size the receipt ceiling for actual receipts and the recovery reserve
for the chosen concurrency and settlement volume. The effect provider reserves
each unresolved occurrence's maximum receipt body atomically before admitting
its external mutation. Four simultaneous unresolved occurrences with a 16 MiB
ceiling consume a 64 MiB reservation even when their initial intents are small.
For immutable artifact retention, the effect owner records the physical intention
and the first logical basis in the same SQLite transaction. Logical basis bodies
are addressed by SHA-256, use a separate byte allowance and remain accessible when
terminal receipts are archived. The profile includes their SQLite pages in its
owner disk allowance. Accepted analytical references carry the current occurrence's
logical information and name the confirmed physical effect they use.

The profile supplies the same dataset provider through `datasets`,
`dataset_reader` and `dataset_writer`. Additional providers, such as a notification
transport, can be passed through `providers`. The profile borrows these adapters
and rejects an override of a role it owns. The example uses explicit and built-in
providers. The default `provider_discovery=True` enables factory discovery for
unspecified technical roles.

`profile.journal` is the same history view as `box.session.journal`. Use
`box.evidence` to read exact accepted values, proofs or full fact details.
For explicit composition, pass `store=` to `StrategyBox` or `ExecutionService`
and close the supplied store after the session drains.

Closing the profile or its SDK facade starts the same shutdown. The writer anchor
and canonical store remain live until admitted work settles and existing
administrative operations finish. For a profile with an attached service,
`service.wait_closed(timeout=...)` waits for cleanup, including anchor release.
Close each result independently when you finish using its pinned outputs.

Reopening the same profile creates a new runtime activation and retains the
canonical journal stream ID. Earlier facts may lack `runtime_activation_id`.
New admissions append it to the same stream. Accepted-use references and effect
receipts keep their own durable identities.

The profile uses storage epoch **4** and exports **`stratbox.recovery.v4`**
packages. Its canonical ledger includes exact accepted product editions,
logical slots and their publication transitions, plus product delivery intents
and outcomes. The compact retention format requires a fresh effect ledger when
starting from a profile created before this format. A verified backup from the
compact format includes first-claim evidence for both unknown and settled
effects. Preserve earlier state and settle its uncertain effects with its
original version. In a fresh profile use the normal explicit local-input route
to admit original files with verified bytes and source coordinates.

## 2. Derive readiness for the concrete request

```python
report = box.preflight(
    "command.dataset.query",
    inputs={"reference": retained_snapshot},
)
if not report.admissible:
    for check in report.checks:
        if check.status == "blocked":
            print(check.phase, check.code, check.detail)
```

Preflight uses ordinary preparation and the actual bound commands, selected
immutable domain record, method references, configured providers and supplied
inputs. It checks known configuration and readiness without opening another
service, discovering provider factories or creating adapters. Recipes for roles
that require selection at execution appear as deferred. Method import checks can
be omitted with `resolve_methods=False`. Execution resolves the selected method
and checks the actual capabilities it needs.

The result exposes the prepared-plan and build identities, provider requirements
and checks with `ready`, `deferred` or `blocked` status. `admissible` means that the
request can be attempted under its stated conditions. It does not certify the
eventual numerical result. Input-dependent source/layout qualification, operand
closure, conditional effect preconditions and final output acceptance remain
deferred until their actual evidence exists.

An immutable domain record declaring a missing reviewed financial model creates
a structured scientific limitation. Published-field extraction remains a
separate supported request. A generic reader, a matching filename or a successful
method import cannot establish reviewed economic meaning. Conditional dispatch
branches retain their conditions; a blocked branch is reported without claiming
that every alternative will execute.

## 3. Keep each growing state class explicit

| Code | State | Owner and bounded treatment | Preserved meaning |
| --- | --- | --- | --- |
| ST01 | Live values/readers | Service ownership, configured admission and result release | Exact values remain usable until their actual owners release them. |
| ST02 | Unacknowledged facts | Registered journal consumers | Pruning cannot outrun an acknowledged durable consumer cut. |
| ST03 | Consumed journal history | Indexed ledger archive and explicit prefix pruning | Archived facts stay readable; a pruned cursor expires visibly. |
| ST04 | Current source and processing bases | Source-state current pointers | Distinct material/rule bases stay independently selectable. |
| ST05 | Older projection facts | Explicit hot/cold archive or declared discard horizon | Archiving preserves historical queries; discarding limits their completeness. |
| ST06 | Certificate/acquisition authority | Indexed record dependencies and explicit pins | Surviving accepted data retain their required evidence. |
| ST07 | Unknown effects | Durable claim and maximum settlement reservation | Uncertainty remains an existing occurrence, never a fresh action. |
| ST08 | Terminal effect receipts | Exact cold receipt plus durable identity row | Retries still find the original confirmation or rejection. |
| ST09 | Pending notifications | Transactional subscription/outbox state | Advancing a source cursor does not erase its undelivered intent. |
| ST10 | Immutable manifests and evidence chunks | Ledger roots, read protection and bounded object collection | Shared proof remains until every protecting root permits retirement. |
| ST11 | Product editions and publication history | Canonical product indexes, finite owner quotas and exact accepted-use roots | Slot generation and historical transitions remain distinct from physical file availability. |
| ST12 | Pending product deliveries | Canonical intent/outcome records and protected edition dependencies | An unfinished delivery keeps its edition and required evidence live until a confirmed or rejected aggregate settles it. |

### 3.1. Source-state maintenance

`SQLiteSourceState.maintain(stream_id=..., policy=SourceStateRetention(...))`
commits one bounded maintenance page. Normalized result, source-coordinate,
source-link, representation and current-pointer rows carry their storage tier
inside the same SQLite transaction. An interrupted move preserves the previous
qualified cut. Hot and archive capacities are separately configured. The
archive still occupies physical storage; reaching its cap requires deliberate
retirement, a larger declared budget or a different qualified provider.

```python
from stratbox.core.storage.source_state import SourceStateRetention

state = profile.providers["source_state"]
checkpoint = box.advance_source_state(max_pages=10, page_limit=1000)
page = state.maintain(
    stream_id=profile.journal.stream_id,
    policy=SourceStateRetention(
        through=checkpoint.applied_through,
        disposition="archive",
        limit=1000,
    ),
)
```

`has_more` permits a later bounded continuation. Each page accounts for record,
authority, link and explicit current-pointer changes. Maintenance never advances
the projection's journal watermark. Capacity failure rolls the entire page back.
`compact(through=..., limit=...)` remains a narrower bounded cleanup of eligible
ephemeral outputs.

`disposition="discard"` explicitly retires historical evidence inside the
selected cut. `history_retained_after` reports the resulting limit. A complete
current projection can coexist with an incomplete full-history request:
`SourceStatePage.complete` distinguishes those cases through its `view`.
Minimum projection freshness still means "at least this watermark", rather than
"state as of this watermark".

Persistent outputs survive ordinary discard. Retiring those index records
requires `retire_persistent=True`. The operation never deletes the retained
artifact itself. The host supplies `protected_accepted_ids`
for obligations held outside the projection's own record graph. Canonical proof
authority is protected in the ledger. Certificate dependencies on a merged, selected or historical value remain
separate from the validator event which originally established certificate
authority. A derived value can keep an existing witness alive without minting
that witness itself.

An `acceptance.committed` fact identifies the atomic acceptance group and its
immutable manifest. Canonical accepted-use rows retain the producer, exact value
identity, proof references and source relationships independently of journal
retention. Source-state replay resolves that recorded manifest and indexes each
accepted result once, with separate normalized source links. Forwarding and
presentation retain the established producer authority. Replay uses the saved
contract and never reinterprets a historical result through a current catalog.
A missing object, unsupported schema or conflicting acceptance stops replay
before its cursor or journal acknowledgement advances.

### 3.2. Retire obsolete current bases deliberately

Changing bytes, scientific settings or build identities can produce several
legitimate current processing bases. Time alone cannot decide which one the host
still needs. The policy therefore accepts `retire_current_accepted_ids` containing
the exact obsolete accepted IDs selected by the host. The watermark and pins
still constrain that request. The latest source observation and unselected
current bases remain available.

```python
maintenance = profile.maintain(
    policy=MaintenancePolicy(
        disposition="discard",
        retire_current_accepted_ids=obsolete_accepted_ids,
        protected_accepted_ids=required_accepted_ids,
        retire_persistent=True,
    ),
    max_pages=5,
    page_limit=500,
)
```

This operation closes the growth case where every changed publication or
method produced another permanently current basis. It does not infer a user's
preferred revision or silently replace an intentionally retained analytical
basis with the newest one.

Canonical accepted authority has a separate explicit retirement step. Include
exact `retire_accepted_uses` and optional `retire_groups` in the same typed
policy, obtain `preview = profile.preview_maintenance(policy=policy)`, and execute
with `expected_preview=preview["preview_id"]`. A changed owner cut expires the
preview. Execution rechecks every root after projection maintenance. Surviving
projection rows, explicit pins, unknown effects, pending notifications, current
product editions, pending product deliveries, active read protection and live
scientific dependents block canonical retirement.
Open result handles and exact proofs used by running physical work remain
protected. After retirement, the paused session removes the retired qualification
from its accepted-use index and releases completed-work cache entries before
admitting another request.
Until an external obligation has an exact dependency mapping, its presence
conservatively protects canonical retirement for the whole profile.
Independent observation proofs use `retire_observation_proofs`; exact references
still used by any current or historical observation remain protected. This
keeps a source's scientific evidence available after its producing result is
retired.

### 3.3. Admission reserves and physical accounting

Every admitted plan reserves four bounded journal service records before its
first fact. Each command instance separately reserves four service records,
its declared output slots and selected direct-dependency slots before cache
reuse, joining shared work or executing a handler. These are minimum admission
leases; an unknown output's final bytes remain subject to actual admission.
One record, its maximum encoded bytes and ledger-page headroom remain protected
for each lease's terminal event. Additional stage facts and accepted commits
must fit beside this floor. `run.finished` consumes the plan floor;
`work.finished`, `work.reused` and `work.consumer_finished` consume the matching
command floor. A refused output commitment therefore still permits the admitted
instance to publish its terminal outcome.
Admitted lifecycle envelopes carry bounded scalars, counts and diagnostic
references inline. They require no new immutable object, including when the
object store is full. Rich scientific and diagnostic bodies retain their
separate canonical publication and retention contracts.
The ledger accounts for all other live leases when staging objects or accepting
a complete group. Exact member, authority, edge, fact and projection charges
must fit before the canonical transaction commits. SQLite allocated pages are
also checked inside that uncommitted transaction. Failed admission preserves
the previous accepted cut; already published orphan objects remain charged.

Projection charges cover candidate normalized rows and their full serialized
bytes, including source links and current pointers. Shared coordinates and
replaced pointers are conservatively counted as new until durable replay
establishes their actual occupancy. A checkpoint has separately protected row
and byte headroom. Committed pending charges survive process exit and release
only after the bound projection has durably applied and acknowledged that cut.
Opening a profile completes any interrupted apply/ack handshake before allowing
new work. A fresh standalone projection behind a pruned horizon instead reports
`history_missing`; it gains no synthetic seed or historical completeness.

`profile.usage()["ledger"]` includes the canonical store's `reserved_*`, `work_reservations` and
`pending_projection_*` counters. Work leases release on terminal settlement,
failed admission, cancellation or service drain. They are volatile under the
exclusive writer fence; process exit releases uncommitted leases while durable
facts, objects and pending projection charges retain their occupancy.

The profile's `settlement_reserve_records` defaults to eight and must be at
least eight. This capacity is carved out of the configured journal record,
byte and ledger-page budgets. Ordinary work preserves one reconciliation plan
and one command's service envelope. Exact existing-effect reconciliation may
use that pool; additional concurrent settlement still requires available
capacity. The pool remains allocated until its final plan fact and any ordinary
work admitted before that settlement wave have settled. Once
used, bounded maintenance must restore sufficient room before ordinary work
can consume the remaining capacity. Small profiles whose declared hard limits
cannot support the minimum are rejected explicitly. The effect owner retains
its separate durable receipt reservation and exact occurrence rules.

`LocalProfile` stops new submissions at configured filesystem, physical owner
and projection-backlog watermarks. Separate high and low thresholds prevent
admission from repeatedly switching at one boundary. Effect admission respects the effect owner's atomic
reservation. Existing work can settle. Explicit artifact/notification
reconciliation can use its already reserved room even when the general admission
threshold is reached. Pure calculations do not need an unused new-effect slot.

The reserve is an admission policy, not a disk quota against unrelated writers.
The host monitors actual free space, database/WAL/shared-memory bytes,
logical hot/cold usage, projection lag and unresolved effect age. Bounded foreground
maintenance and a deeper maintenance window have different purposes. Large
SQLite exports hold their owner lock while creating a consistent snapshot;
incremental internal backup pages do not make that whole pause asynchronous.

`profile.usage()` reports physical free space once per actual filesystem volume,
separate database, WAL and shared-memory sizes, canonical ledger usage and the
unapplied projection horizon. `profile.maintain()` holds the profile maintenance
gate, pauses admission and drains running transitions before collecting objects
or changing retention horizons. Its bounded report contains before/after usage,
the applied horizon, archive/prune counts, remaining backlog and unknown-effect
and pending-notification obligations.

## 4. Export a coordinated recovery package

```python
trusted_payload_codecs = profile.box.session.store.payload_codecs
manifest = profile.export_recovery(
    "backups/run-2026-11-27",
    timeout=60,
    retained_references=extra_application_owned_references,
)
```

The destination must be new and outside live state directories. Export acquires
the service admission pause, waits for physical generations to settle and brings
the source projection to the journal tail. Open results remain owned by their
callers. The pause does not manufacture confirmation for unresolved effects.

The `stratbox.recovery.v4` package contains the exact canonical acceptance ledger,
its product edition/slot/transition and delivery intent/outcome indexes, retained
compact journal/cursors, required immutable object closure, a consistent
normalized source-state snapshot, effect ledger and cold receipt bodies,
notification state when configured, and retained immutable dependencies.
Canonical accepted references, current product and pending delivery roots,
projected references, durable confirmed-retention receipts and unresolved
retained ancestors contribute dependencies. A confirmation which survived a
later journal failure therefore keeps its artifact in the package. The caller
adds any independent application reference obligations explicitly.

Native scientific values remain part of that required payload closure. The
journal records the exact ID, schema and declaration identity of each trusted
payload codec actually used, including codecs first required by a surviving
suffix after the backup cut. The SDK binds codecs from its selected catalog
before opening the profile. Low-level verification and restoration require the
matching installed `payload_codecs` registry; a package supplies no executable
decoder or import path. Missing or conflicting codec requirements refuse
admission before destination mutation. A package without native payloads adds
no native codec requirement.

The manifest binds format/core identity, journal and provider namespaces,
watermarks, retained floors, pending counts, snapshot hashes, dependency inventory,
configured scope and restore policy. The package explicitly reports
`self-contained` when it has no external-provider requirement, or
`external-dependent` when exact provider scopes must be supplied and verified.
Copied external bytes can be materialized through the explicit artifact repair
protocol below. A streamed file index and disk-backed
deduplication avoid a single unbounded in-memory manifest. Hashes detect changed
content; they do not turn an untrusted package into an authorized source of
scientific or effect authority.

Only an independently verified package is published at its final destination.
The verifier opens owner snapshots read-only, checks relational and acceptance
integrity, required object closure, exact file coverage, receipt reservations,
notification cursors and pending notification authority. Product validation
independently reconstructs edition indexes and publication tokens from their
canonical proofs, then reconciles publication and delivery records with the
exact Effects receipts and physical member outcomes. An unknown acknowledgement
can coexist with a proved canonical commit; it supplies no new confirmation.
At the same cut, verification also
reconstructs each retained source-state row and relationship from the canonical
accepted record or observation proof. A source seed with coherent SQL indexes
and recomputed file hashes still has to satisfy those exact bindings. Missing retained
content, a dependency in the wrong provider scope, a changed owner cut, an exceeded
limit or a corrupted snapshot prevents a complete export. Immutable packages can
then be copied to an independently chosen backup location by the host.

Journal suffix comparison and product index/root integrity belong to the
canonical journal owner. Exact receipt checkpoint comparison belongs to Effects;
notification cursor/outbox validation belongs to Notifications. Recovery checks
their shared publication and delivery bindings and the source projection cut.
Effect receipt identities and uncertainty semantics remain preserved. Recovery
v2/v3 packages require their matching historical runtime and are rejected by the
current v4 reader. The package format and each owner's storage epoch are checked
separately; changing a marker cannot authorize incompatible owner snapshots.

The export applies the remaining aggregate budget before copying each owner.
SQLite backup page counts, immutable objects, cold receipt files and dependency
streams have size checks during their respective copies. File inventory and
content hashes are verified again before publication. Temporary indexes and
filesystem metadata still consume separate working space; a package-size limit
does not reserve physical free space against unrelated processes.

## 5. Restore with explicit ownership and occurrence rules

```python
from stratbox.core.recovery import (
    validate_recovery_package,
    restore_recovery_artifacts,
    restore_recovery_package,
)

manifest = validate_recovery_package(
    "backups/run-2026-11-27", payload_codecs=trusted_payload_codecs,
)

# Required only when immutable dependencies need physical restoration.
restore_recovery_artifacts(
    "backups/run-2026-11-27",
    providers=original_artifact_providers,
    state_directory="recovery-operations",
    occurrence_id="approved-recovery-2026-11-27",
    payload_codecs=trusted_payload_codecs,
)

restored = restore_recovery_package(
    "backups/run-2026-11-27",
    "restored-state",
    providers=original_artifact_providers,
    payload_codecs=trusted_payload_codecs,
)
```

The original canonical store writer must be stopped. The same-host restore verifies its
stream identity and acquires its writer anchor. It verifies the retained overlap,
canonical commitments and required object closure, imports any surviving authoritative suffix and actually
replays the source projection to the recovered tail. The returned `recovery`
metadata distinguishes `original_cut_tail`, `recovered_tail` and
`source_state_applied_through`. Host-defined live journal consumer names and
their retention barriers survive the transfer.

The recovered suffix also preserves exact product editions, monotonic slot
generations, publication transitions and delivery intents/outcomes. Current
edition and pending delivery roots continue to protect their required payloads.
The complete native codec requirement set is checked against the installed
registry before copying the destination; restore does not rerun scientific
methods or fabricate settlement for a pending delivery.

The restore also captures the surviving effect ledger when available, checks its
scope and monotonic agreement with the backup, and preserves its exact receipts.
The notification database is recovered as one coherent cursor, consumed-evidence
and outbox snapshot. Keeping only a newer delivery receipt beside an older queue
could lose a newly prepared intent or resurrect an acknowledged one. Missing or
conflicting known receipt/queue authority and missing or divergent journal
suffixes reject restoration before the writer is transferred.

A successful transfer permanently closes the original store's write namespace
while leaving its evidence readable. The same source namespace can transfer to
one destination; a completed transfer cannot be repeated into a competing live
owner. The new state directory has a resumable in-progress marker bound to its
package and destination until every provider is verified. `LocalProfile` refuses
an incomplete restoration. The returned canonical owner is `restored["store"]`.
Use `restored["store"].journal` for compact history, or pass that store and
`restored["providers"]` to a new session. The caller closes the returned store
and returned source-state provider after the session drains. Verification
snapshots have independent lifetimes.

The built-in restore preserves original artifact provider scopes. Copied state
files and cold effect receipts can move to a new state directory. An immutable
artifact or dataset is reverified through its original provider scope before
reusable state is exposed. Arbitrary artifact relocation requires an explicit
provider relocation/reverification contract; changing a historical receipt's path
is not that contract. The same-host restoration API also requires the original
journal ownership anchor. A lost host or inaccessible original ownership scope
requires a separately established exclusion procedure.

When a verified dataset provider is supplied, the restored SDK provider map binds
`datasets`, `dataset_reader` and `dataset_writer` to that same owner. Conflicting
aliases are rejected within this qualified local profile.

Artifact restoration is its own explicit occurrence. It records a durable claim
in a separate recovery ledger and uses qualified immutable create-if-absent
operations. Repeating that restoration after a lost response is safe under this
provider guarantee. Losing the bytes again after its confirmation requires a new
`occurrence_id`. Named deliveries and notifications stay on their ordinary
effect-specific reconciliation/repair routes.

### 5.1. A backup cut does not include later external actions

After restoration, the original effect occurrence namespace is closed to fresh
or rejected claims. Existing exact receipts remain readable and can be reconciled
with competent provider evidence. Every unknown occurrence remains unknown.

An action missing from the restored ledger might have occurred after the backup.
That absence cannot authorize its replay. The default fence therefore also
protects identities absent from the snapshot. Importing a surviving local tail
preserves available evidence; it does not unconditionally reopen action authority.
Establishing any further completeness or provider-supported reconciliation remains
an explicit recovery obligation. Assigning a new ID to the same uncertain prior
action bypasses the required evidence. The current generic checkpoint API
deliberately supplies no unconditional "reopen namespace" switch.

## 6. Qualification and application boundaries

Local tests establish source-state archive/retirement behavior, authority
dependencies, receipt reservation, journal consumer safety, process-death lock
release, backup corruption detection, exact dependency restoration and fenced
rollback. A benchmark or generated fixture establishes only its measured workload.
Scientific claims still require reviewed publisher material and the selected
method's actual semantic admission. The application layer consumes these SDK
contracts and qualifies its own lifecycle, packaging and platform separately.

See [execution and result lifetime](action-session.md),
[selective processing and histories](selective-processing-and-restart.md),
[effect evidence](effect-recovery-and-stage-events.md) and
[scientific coverage](independent-domain-data-routes.md).
