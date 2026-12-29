# Core 0.31 State & Evidence

This guide records the 0.31 storage and evidence contract. The
[data lifecycle guide](data-lifecycle.md) describes the current lifecycle
interfaces and epoch-4 storage transition, including recovery v4 and managed
product dependencies. The version-specific storage and recovery details below
remain the historical 0.31 contract.

Core 0.31 replaces rich per-output journal facts and duplicated source records
with atomic acceptance groups, a canonical SQLite ledger and verified immutable
objects. The five top-level ownership roots remain `actions`, `core`, `domains`,
`shared` and `sdk`. Domain methods and their scientific value identities retain
their existing contracts.

Read the [architecture](../architecture/state-and-evidence.md) for commitment,
authority, retention and recovery invariants. The [persistent profile
guide](persistent-operating-profile.md) covers limits and maintenance. The
[selective processing guide](selective-processing-and-restart.md) explains the
normalized source projection and restart decisions.
The [bounded query guide](state-evidence-queries.md) documents compact acceptance
pages, explicit machine views and the separate physical/logical storage ceilings.

## Exact result and evidence reads

A completed `RunResult` exposes `accepted_uses`, mapping each exported output to
its exact accepted occurrences. `result.accepted_use(name)` requires an unambiguous
single occurrence. Structural outputs may carry several child occurrences and a
persisted binding tree.

```python
# Inside an existing StrategyBox session, after an invocation:
reference = result.accepted_use("value")
record = box.evidence.accepted(reference, max_bytes=4 * 1024**2)
value = box.evidence.value(reference, max_bytes=8 * 1024**2)

# A result's ordinary value lifetime and its canonical accepted reference differ.
result.close()
proof = box.evidence.read(record["record_ref"], max_bytes=4 * 1024**2)
```

`value` reconstructs the same portable semantic value and preserves its identity.
A session-only output has an explicit unavailable canonical payload. A memory
journal remains volatile even when its value has a retained object reference.
`LocalProfile` supplies the durable SQLite/object owner set.

An authority question requires the exact accepted occurrence:

```python
from stratbox.sdk import AuthorityQuery
from stratbox.shared.data.codecs.identity import fingerprint

decision = box.evidence.authority(AuthorityQuery(
    "source_use", fingerprint(source_use), accepted_use=reference,
    source_coordinate=source_use.coordinate,
))
assert decision.status in {"authorized", "unproven", "mismatch", "retired", "ambiguous"}
```

For a component, supply its exact `value_identity` in the same query. A content
fingerprint by itself does not choose a historical occurrence. The bounded
`dependencies(reference, reverse=True, ...)` entrance returns indexed direct
consumers and a continuation token; forward lookup uses `reverse=False`.

## Bounded source reads

```python
from stratbox.shared.data.processing import SourceStateKey

cut = box.state.advance(page_limit=256, max_pages=8)
page = box.state.read(
    (SourceStateKey("publisher.series"),),
    minimum_applied_through=cut.applied_through,
    limit=100, max_bytes=1024**2, scan_limit=10000,
)
for summary in page.results:
    matching = tuple(link for link in page.matching_links
                     if link.accepted_value_id == summary.accepted_value_id)
```

`results` contains each accepted use once. `matching_links` preserves the distinct
source roles and provenance relevant to the query. Detailed proof is available
through summary references. Follow `next_cursor` with the same query and horizon;
check coverage and truncation before treating a page as a complete answer.

## Local qualification

The local qualification checks the previously failing 15,000-observation cases
with 50 and 4,000 distinct source/material uses. Each case must preserve the
scientific output, produce one logical result, retain every source link and pass
with a 4 KiB source-row limit. Compact journal records have a 16 KiB hard limit;
the qualification requires its measured events to remain within 4 KiB.

The actual 10,000-member Map must complete with every member and retain its full
outcome/provenance data outside the compact event. The sustained profile probe
runs 120 offline acquisition cycles, cold restart, bounded maintenance,
conditional retrieval and verified recovery. These finite workloads qualify the
reported local runtime rather than live publisher availability or notebook
performance.

```sh
python scripts/qualification_inventory.py --output inventory.json
python scripts/qualification_wave_iii.py --output state-evidence.json
python scripts/probe_source_state.py --output source-state-growth.json
python scripts/probe_persistent_profile.py --cycles 120 --output profile.json
python scripts/check_release_integrity.py
python scripts/check_internal_imports.py
python scripts/check_readme_links.py
python -m pytest -q
python scripts/local_release_check.py --report release-check.json
```

The tests cover atomic refusal and lost replies, cancellation reservation,
component authority, forged fact/page rejection, source replay and rollback,
retirement suffixes, canonical object corruption, reader/GC protection,
notification siblings sharing a sequence, effect uncertainty, old-format refusal
and installed-package behavior. Verification uses local processes; remote CI
workflows are unnecessary.

## Cutover

Core 0.31 uses storage epoch **2** and **`stratbox.recovery.v3`**.
An older profile or recovery v2 package fails admission before current owner
writes. There is no compatibility importer. Preserve the closed old profile,
its recovery export and the matching old package revision so historical evidence
remains readable by its original owner.

Before the transition, stop new submissions to the old runtime and let admitted
work settle. Inspect outstanding effect and notification receipts through that
owner. Reconcile an unknown external outcome against its exact receipt and
destination; a fresh profile cannot turn uncertainty into permission to repeat
the write or delivery. Keep the original acknowledgement or unresolved obligation
with the historical evidence.

Create a fresh profile directory and choose its artifact and dataset providers
explicitly. A custom host replaces `FileJournal` with `SQLiteJournal` in a fresh
directory and stream. An append-only journal cannot serve as the canonical
acceptance owner: provider admission checks the required preparation, exact
prepared-reference retention, atomic commitment and canonical query operations
before execution. `retain_prepared(ref, lease_id)` must retain the exact prepared
closure for its new logical lease; realm and corruption errors remain typed
failures. The [journal owner contract](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/src/stratbox/core/observability/journal/README.md)
describes the current boundary.

Prepare requests again against the selected current catalog. Feed preserved
original material or explicitly exported scientific values through ordinary
admitted actions to establish new exact accepted references, source evidence
and processing bases. Existing archives, receipt bytes and equal content hashes
do not transfer authority into the new stream. Source and notification cursors
start from that stream's actual retained range; an old cursor is not a current
checkpoint.

Verify the newly produced values and actual effect receipts, then export and
independently verify a recovery v3 package. Required external material providers
remain declared dependencies of the package. A namespace transfer preserves
writer fencing and exact unresolved obligations. Do not copy epoch markers or
edit SQLite schema markers to bypass owner admission: a marker describes the
format already present and does not convert historical storage.
