# Bounded State & Evidence queries

The SDK separates compact inspection from explicit proof and value reads.
`RunResult.accepted_use(name)` identifies one exact committed occurrence.
`box.evidence.summary(reference)` returns a detached `EvidenceSummary` with
producer/output metadata, payload availability and named proof references.
It reads the compact record without resolving those proofs.

```python
reference = result.accepted_use("value")
summary = box.evidence.summary(reference, max_bytes=64 * 1024)

# These are separate reads with their own byte admission.
proof = box.evidence.accepted(reference, max_bytes=4 * 1024**2)
value = box.evidence.value(reference, max_bytes=8 * 1024**2)
```

`accepted()` resolves the rich canonical metadata. `value()` additionally
requires a retained portable payload and rechecks its exact value identity.
`payload_durability` distinguishes `durable`, `volatile` and `session_only`.
An accepted value with an admitted stable identity can retain its exact
`AcceptedUseRef` and canonical proof while its body is `session_only`.
Body availability is a separate contract. An explicit admitted encoding route
can create a portable representation. Closing a result releases its runtime
values; detached accepted references remain inspectable according to canonical
retention.

A mutable operational object or native session carrier with no admitted value
identity has a narrower contract: its successful group's `output.record`
preserves output metadata,
but supplies no `AcceptedUseRef`, canonical value or source-state result row.
Other canonical members of the same group still commit and project together.
The native carrier remains available through its open runtime result. A malformed
`accepted.record` with a missing or partial identity remains an error.

## Journal pages and fact details

Use the session's Journal view to page compact facts and Evidence to resolve
their canonical details. The Evidence read verifies the exact committed
envelope before resolving its details reference.

```python
history = box.session.journal.read_page(after=cursor, limit=100)
for fact in history.facts:
    if "details_ref" in fact.data:
        detail = box.evidence.fact(fact, max_bytes=1024**2)
```

Journal pruning advances the history floor. An acceptance group with retained
roots still supports exact evidence reads by its committed fact or accepted-use
reference.

## Acceptance member pages

`box.evidence.acceptance(fact, limit=..., scan_limit=..., max_bytes=...,
cursor=...)` returns an immutable `AcceptancePage`. It carries the stream,
commit ID, sequence, exact manifest reference, generation, member total,
scanned/read-byte counts and continuation token. Entries are compact
`EvidenceSummary` values.

```python
page = box.evidence.acceptance(
    fact, limit=50, scan_limit=50, max_bytes=256 * 1024,
)
for entry in page.entries:
    inspect(entry.accepted_use_ref, entry.proof_refs)

if page.has_more:
    following = box.evidence.acceptance(
        fact, limit=50, scan_limit=50, max_bytes=256 * 1024,
        cursor=page.next_cursor,
    )
```

The cursor binds the exact group and generation. The owner seeks directly into
the bounded manifest index; a continuation never hydrates the skipped records
or their proof trees. Root, manifest-leaf and compact-record reads all consume
the operation's byte budget. A page too small to admit its first member fails
explicitly. `complete=True` means that this page contains the entire manifest
from offset zero. A final continuation can have `has_more=False` and
`complete=False` because earlier members belong to earlier pages.

## Deliberate machine views

`stratbox.sdk.machine` exposes these public schemas:

| Function | Input and deliberate contents |
|---|---|
| `result_view` | Run metadata, paged exact accepted references, diagnostic/effect IDs and runtime ownership status. Scientific bodies remain unopened. |
| `evidence_summary_view` | An `EvidenceSummary` or `ObjectRef`; proof references and availability without resolution. Unknown proof-member counts are `None`. |
| `acceptance_page_view` | An `AcceptancePage`, preserving its group reference, generation, horizon and owner continuation. |
| `source_state_page_view` | Unique result summaries, matching links, observations and exact projection coverage. Physical provider paths and rich assessments remain outside the view. |
| `dependency_page_view` | Direct/reverse dependency edges and the canonical horizon. Pass the request's `starts_cursor` explicitly to establish whole-query completeness. |
| `journal_page_view` | Certified event positions, event metadata, reference/count fields and the selected filter. Arbitrary fact details remain unopened. |
| `maintenance_report_view` | Retirement/projection counts, remaining work, pending obligations and selected byte counters. Provider paths and unrelated owner metadata are omitted. |

Each view has an explicit schema and disclosure profile. `max_bytes` bounds the
complete UTF-8 JSON representation, including metadata and continuation fields.
`limit` bounds each displayed collection. `view_pages` records exact display
offsets and continuation offsets; `view_truncated` identifies display truncation.
`complete` remains false when the underlying answer is partial, its origin is
unknown, or the display omits entries.

```python
from stratbox.sdk.machine import source_state_page_view, dependency_page_view

state = box.state.read(("publisher.series",), limit=100, max_bytes=1024**2)
wire_state = source_state_page_view(state, limit=50, max_bytes=64 * 1024)

request_cursor = None
dependencies = box.evidence.dependencies(reference, cursor=request_cursor)
wire_dependencies = dependency_page_view(
    dependencies, starts_cursor=request_cursor, max_bytes=64 * 1024,
)
```

Display offsets address the already returned page. Owner cursors address the
next canonical query page. Consume or explicitly discard the display remainder
before advancing the owner cursor. None of these views creates authority: exact
`AuthorityQuery` and current canonical value reads retain that responsibility.

Direct and reverse dependency pages charge their scan budget for candidate
index rows before applying the fixed query horizon. A filtered row still
consumes work. A page can therefore return fewer edges than its result limit
and carry a continuation. Following that continuation preserves the same cut;
the caller cannot infer complete history from a small or empty displayed list.
Exact authority lookups likewise verify a bounded indexed witness path, while
full integrity and recovery verify the complete semantic authority inventory.

## Exact ancestry in structural actions

`Map`, `Collect`, `Repeat` and `Dispatch` preserve the selected existing value
expression when they forward an output or supply a later child. Equal scalar
values and equal container members retain separate accepted occurrences. In a
repeat, the next pass depends on the immediately preceding accepted output;
starting from a literal gives one such direct edge between each pair of passes.

A graph `ValueRef.path` can select a plain mapping member or a tuple/list
ordinal. Sequence ordinals are canonical nonnegative ASCII decimal strings:
`"0"`, `"1"`, `"2"` and so on. Negative, padded or out-of-range ordinals fail
explicitly. The recorded input binding carries the exact parent occurrence and
`field_path`, so two equal sibling members remain distinguishable. These plain
member views carry provenance only. Scientific source or certificate authority
still requires an independently qualified typed component; an opaque typed value
retains its existing projection boundary.

Material-format dispatch forwards the exact selected data occurrence. Its
inspection output continues to validate branch selection under the existing
contract; branch selection alone creates no new scientific dependency or
accepted occurrence.

## Trace an accepted input through delivery

| Question | Evidence to inspect |
|---|---|
| Which branch ran? | Find the run's `graph.control_decided` fact and read its selected outcome and exact source occurrence. Resolve the fact details when they were stored separately. |
| Which data did the command consume? | Query `box.evidence.basis(BasisQuery(accepted_use=output_ref))` for the data input role, scope and `AcceptedUseRef`. Follow direct edges with `box.evidence.dependencies(output_ref)`. |
| Could that input be relied on? | Page its qualifications and evaluate currentness at the requested policy and cut. Check the command's accepted input bindings to find the relied-on occurrence. |
| What was fulfilled and delivered? | Read `box.evidence.fulfillment(run_id)` for the accepted witnesses and scope. Use the accepted delivery record's effect ID to find the exact confirmed receipt and verify the content at its physical destination. |

A coordinated recovery package carries the retained cut and its verified
physical dependencies. Restore replays a surviving authoritative tail. The
restored accepted references, graph decisions, fulfillment records and effect
receipts can be checked against the original cut and tail independently.

## Distinct storage ceilings

The standard local owner keeps these limits separate:

| Limit | Default and scope |
|---|---|
| `max_record_bytes` | 16 KiB per compact journal fact. |
| Source-state `max_record_bytes` | 4,096 bytes per normalized derived row. |
| `max_object_bytes` | 64 MiB per physical immutable object. |
| Aggregate immutable objects | 512 MiB of retained physical object bytes. |
| `max_value_bytes` | 512 MiB per decoded logical portable value. |
| `max_payload_validation_bytes` | 4 GiB across unique reachable decoded payloads in integrity/recovery validation. |
| `max_acceptance_groups` | 100,000 commitment groups, including retained tombstones. |
| `max_authority_rows` | 1,000,000 exact authority index rows. |
| `max_ledger_bytes` | 512 MiB of allocated SQLite ledger pages, checked before commitment. |

Logical payloads use bounded compressed chunks and verified identities.
Compression does not reduce their decoded admission charge. Integrity and
recovery validate the actual payload and its dependencies; a descriptor alone
cannot establish a self-contained retained value. Canonical dependency traversal
includes every surviving root, including historical groups whose accepted uses
have retired.

`profile.usage()["ledger"]` includes the canonical owner's ephemeral proof-planning counters
`proof_plan_entries`, `proof_plan_objects`, `proof_plan_bytes` and their
`proof_plan_max_*` ceilings. Defaults are 1,024 field entries, 4,096 planned
objects and 16 MiB. These counters describe bounded encoding reuse rather than
durable claims. A failed commitment may leave reusable prepared bytes; collection
can still reclaim the corresponding unrooted objects. Public evidence reads and
recovery checks continue to verify the actual immutable content.

See [Core 0.31](core-0-31-state-and-evidence.md), the
[persistent profile](persistent-operating-profile.md) and the
[State & Evidence architecture](../architecture/state-and-evidence.md).
