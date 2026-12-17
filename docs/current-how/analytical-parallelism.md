# Analytical execution with a shared parallelism profile

The standard execution profile uses `DEFAULT_PARALLELISM = 100`.
The standalone executor retains that profile. Managed notebook tasks use
four workers by default, or twelve for the workbook archiver. The scheduler fills available slots as work
completes, subject to resource capacity and the task's dependencies.

## Contents

1. Execution profile — configure workers, runs, HTTP and map capacity.
2. Acquisition phases — refill the window while preserving dependencies.
3. Scientific payloads — retain revision data within its own budgets.
4. Manifest measurements — distinguish configured capacity from observed work.
5. Byte budgets — account for staging, owned values and effect receipts.
6. Notebook clients — build seven source and calculation notebooks and the regional mart.
7. Local benchmarks — compare clean profiles and independently verified results.

## 1. Configure one execution profile

```python
from stratbox.sdk import DataSpace
from stratbox.sdk.notebook import display_analytical_progress

with DataSpace.open("stratbox-data", create=True) as workspace:
    handle = workspace.submit("escrow_history", issues=("2026-06-01",))
    display_analytical_progress(handle, detail="standard")
    result = handle.result()
    print(result.manifest.get("parallelism", result.manifest.get("reuse")))
    print(result.manifest_path, result.downloads())
```

The live display reports subject coverage, known logical commands and physical
invocations separately. Active commands can additionally report units such as
decoded bytes, workbook sheets and solver targets. During finalization the
snapshot can retain an `incomplete` logical total if a child graph closed with
unresolved expansion. `admission_closed` reports the composition boundary.

Open an active child Action with
`display_analytical_progress(handle, detail="detailed", run_id=child_run_id)`.
Read child run IDs and their independent revisions from `handle.progress()`.
The machine projection uses `stratbox.progress/2` for both direct and
analytical run handles. Confirmed fulfillment and delivery can outlive
the analytical task handle in its saved run manifest.

`parallelism` must be a positive integer. Omitting it preserves an explicitly
supplied `ExecutionSettings` or selects the standard profile. A supplied value
uses `settings.with_parallelism(value)`, retaining byte, queue, staging and
work budgets and custom resource capacities while updating the standard
concurrency resources.

| Setting | Default | Scope |
| --- | ---: | --- |
| Executor workers | 100 | Physical command, input preparation and acceptance workers |
| Active runs | 100 | Concurrently admitted execution graphs |
| Pending runs | 100 | Concurrently queued execution graphs |
| Open runs | 128 | Pending, active and retained result leases |
| Standard resource capacities | 100 each | Worker, network, parse, CPU, solver, render, storage I/O/read/write, converter and notification |
| Default HTTP origin limit | 100 | Admitted HTTPS hops per origin, including body consumption |
| Default HTTPS adapter pool | 100 | Connections retained per origin in a blocking bounded pool |
| Default Map window and authored recipe bounds | 100 | Independent finite map entries |
| Analytical admission window | 100 | Heterogeneous requests over the existing SDK service, bounded by available open and pending run capacity |

The built-in HTTP provider opens when the task first needs network access and
derives its origin limit from the configured `network` capacity. The runtime
activation closes transports it owns after the service drains. A caller-supplied
transport keeps its own configuration and lifetime.

A task with one workbook, a dependency on an unfinished calculation, a narrower
explicit resource allowance, or a smaller finite input set can have fewer than
100 active workers. The output manifest reports both configured and observed
values.

## 2. Acquire originals before scientific processing

Analytical routes first establish their finite obligations. Source acquisition
then fills a bounded admission window and replaces completed work as slots
become available. Heterogeneous targets keep their ordinary prepared plans,
acceptance authority, diagnostics, cancellation and effect receipts.

The SDK adapter owns no worker pool or retry engine. `RunHandle.wait_any()`
waits in the caller thread for a completed run. Results are consumed and closed
promptly; early iterator exit cancels and drains admitted work. Persistent
references carry originals and scientific evidence between phases.

| Task | Acquisition boundary and subsequent work |
| --- | --- |
| `cbr_originals` | Publish selected workbooks under `originals/` and retain coverage against the requested inventory |
| `escrow_history` | Admit selected issues, validate each dated extract and render the ten-measure workbook from verified columns |
| `industry_apk` | Share a bounded pipeline for debt and issuance, preserving independent inventories and targets |
| `dbf_csv` | Receive selected forms and dates, unpack the publisher files and publish CSV with preservation evidence under `readables/` |
| `banking_forms` | Resolve compatible records, technical tables or original files per issue, calculate independently and prepare each workbook when its own issues settle and publish the verified set together |
| `frank_rg` | Select and retain report versions concurrently while preserving manually supplied files |
| `kep2` | Retain the single original, reuse or extract accepted observations, then independently encode requested representations |

The data space resolves local history inputs from the selected source and
issue. The analytical executor receives an internal mapping of staged inputs,
including one date map per industry family. Acquisition retains the selected
materials before the acquisition result closes. The history inventory then
consists of durable references.

Escrow and industry issues enter `operation.series.extract_workbook` after that
acquisition. The operation decodes, interprets and validates the exact selected
workbook. Durable references for source issues, histories and workbooks key reuse
to the input identity, application build, relevant library versions and parameters.

The managed history tasks can process an admitted issue while another
is being received. Projected columns retain their accepted source identities
and workbook construction checks issue and coordinate uniqueness. A
matching verified edition avoids restoring intermediate histories. A user can request a temporary
ZIP of a published selection after the run.

Managed banking forms advance up to eight independent issue chains.
Direct archive probes try another format after an HTTP 404 for that issue.
The other forms continue to advance. The managed HTTP boundary allows up
to twelve concurrent exchanges. The managed batch adapter limits other
work to eight concurrent runs and 128 MiB of known material inputs.
A larger job may enter on its own under the normal executor limits.
These admission limits are separate from physical memory usage.

See [data reuse](data-reuse.md) for the read-only preview, retry and
freshness policies.

## 3. Preserve bounded scientific payloads

Revision resolution returns a typed immutable `RevisionDecisions` collection.
It carries the complete per-coordinate ledger as one scientific payload,
with canonical serialization and replay. `HistoryLimits.max_coordinates`
bounds the collection; owned-value and working-byte budgets account for its
body.

The motivating regression contains 58 accepted issues with 175 coordinates
per issue, giving 10,150 revision decisions. A bare tuple incorrectly exposed
those decisions as execution metadata and crossed the 10,000-node metadata
limit. The scientific carrier fixes that boundary while keeping metadata
limits intact. Error occurrences for actual metadata overflow include the
dimension, observed count, limit and bounded structural location.

`RevisionDecisions` is iterable and supports length and indexing. Its public
contract is a scientific value, including its finite policy limits. It is not
an independently expandable execution graph.

## 4. Read the manifest measurements

Analytical manifests use `schema_version = 3` and report both task outcomes
and measurements from the available owners.

| Field | Meaning |
| --- | --- |
| `request.parallelism` | Requested workspace worker profile |
| `parallelism.configured_workers` / `configured_active_runs` | Worker and graph capacities |
| `parallelism.configured_resources` | Actual standard and custom resource capacities |
| `parallelism.configured_http_per_origin` | Transport's reported origin capacity, or null |
| `parallelism.peak_active_workers` | Maximum physically executing worker claims |
| `parallelism.peak_resource_claims` | Resources held by physically executing work; distinct from transport counters |
| `parallelism.peak_active_downloads` | Maximum admitted HTTP hops measured by the transport, including response consumption |
| `parallelism.peak_streaming_downloads` | Maximum admitted streaming receives |
| `parallelism.peak_download_sink_writes` | Maximum simultaneous `sink.write` calls; this does not assert disk flush completion |
| `parallelism.http_measurement` | `transport_counters`, `unavailable`, `invalid`, or `error` |
| `parallelism.http_measurement_scope` | `transport_lifetime` when counters are available |
| `timing.*_seconds` | Wall-clock intervals for discovery, acquisition, extraction, calculation, rendering, delivery, reporting and state update |
| `timing.worker_time` | Summed physical worker occupation by action phase, input preparation and acceptance preparation |
| `physical_work.service` | Unique physical invocations across plans in this task's execution service |
| `physical_work.actions` | Settled plan accounting by action, including joins, cache hits and timing at each action boundary |
| `resources.storage_before` / `storage_after` | Owner database, WAL, objects, effect and projection usage at the start and end |
| `resources.values` | Current and peak resident/working/combined bytes owned by the execution value store |
| `resources.process_memory_before` / `process_memory_after` | Available process-lifetime RSS high-water marks and their measurement method |

The profile creates a new scheduler per analytical run. A supplied HTTP
provider may survive several runs, so its lifetime peak can include earlier
requests. Measurement reads only a transport already selected by the runtime.
For a controlled network fixture in update mode, pass the transport stub in
`providers={"http": stub}`. Offline and rebuild modes block HTTP requests.
Missing transport instrumentation yields null measurements.
Malformed or failing optional provider instrumentation leaves the analytical
outcome report available.

Phase timers measure the union of same-phase intervals, including nested
calls. Different phases can overlap; for example, output delivery can occur
inside a rendering interval. Their values must not be added as if they were
disjoint. Worker occupation is a sum across workers and can exceed total
elapsed time. Acceptance worker time covers preparation; coordinator commit
work remains part of task elapsed time. Total task timing ends before manifest
publication. The delivery phase measures local delivery. Notebook rendering,
verification of displayed files and browser transfer have their own user time.

Owned-value peaks cover the execution value store. Process RSS has a wider
scope, including interpreter and parser allocations, and can predate the run.
An unavailable platform counter is null. No process-lifetime value is labeled
as a peak isolated to this run. Storage deltas use owner-accounted physical
bytes and object bytes when both endpoints are available. These counters cover
the storage owner and exclude external inputs, delivered files and other
arbitrary workspace contents.

`AnalyticalTaskHandle.progress()` projects the same grouped coverage as the
manifest. While the task can create plans, it reports known and settled logical
commands with an open total. The physical counter counts the invocations of
shared work once. Cache hits, joined consumers, active handler calls and active
workers use their own counters. The terminal snapshot remains available after
the profile closes. A timed-out wait leaves the handle usable. `cancel()`
stops new admissions and forwards cancellation to active work, preserving
deliveries already confirmed.

## 5. Keep byte budgets independent of concurrency

Uniform parallelism changes concurrency capacities. It preserves the separate
limits governing scientific values, staged files, input size, work, open runs
and persistence. The default analytical workspace allows 2 GiB of retained
owned values. The generic execution default is 256 MiB. Staging allows up to
100 readers, 16 GiB and 10,000 objects.

Durable unknown effects reserve room for terminal evidence before external
work. The persistent profile's default hot effect allowance is 3,200 MiB,
providing room for 100 reservations of up to 16 MiB each and for settled
evidence under its admission watermarks. The analytical workspace inherits
this independent allowance. Filesystem bytes are allocated when evidence is
written. Explicit effect limits remain authoritative, including smaller limits.

These are resource protections. A workload reaching a byte or scientific
limit remains a bounded failure with diagnostics; changing its worker count
does not authorize an unlimited workload.

## 6. Build and verify the Jupyter and Colab clients

One reproducible builder produces all eight notebooks.

```sh
python scripts/build_analytical_notebooks.py \
  --revision COMPLETE_40_CHARACTER_COMMIT \
  --output /tmp/stratbox-notebooks \
  --archive /tmp/Stratbox_Colab.zip
```

The eight clients pass `MAX_PARALLEL = 4` to `DataSpace.open` by default,
except the workbook archiver, which passes 12. All eight carry
the exact public core commit supplied to `--revision` in notebook metadata,
settings, the optional Git installation and the generated README.
The builder and the installed core may come from different revisions. Generated
notebooks have five code cells with empty outputs. The archive is deterministic
for an identical core pin and builder.

All eight clients use the current environment in Jupyter and offer a local
wheel installation. Online Colab installs the pinned revision by default.
The regional client calls `space.run("regional_mart", ...)` synchronously and
shows the run ID, warnings and verified workbook paths. A separate optional
cell replays the snapshot offline. See the
[regional task example](notebook-task-routes.md#11-regional-workbooks).

`DATA_ROOT` defaults to `/content/stratbox` in Colab or `stratbox-data`
under the local working directory. Workspace shows the manual source folders.
Put local files there before running the task. The SDK routes network inputs
and all published outputs inside the same space. For source names, selectors,
temporary ZIP downloads and recovery, see
[Notebook task routes](notebook-task-routes.md).

In the source and calculation notebooks, `SHOW_PROGRESS` enables live reporting.
`PROGRESS_DETAIL` accepts `compact`,
`standard` and `detailed`, and `PROGRESS_POLL_SECONDS` is a finite positive
refresh interval. These settings affect presentation. The final Results cell
reports the Run ID, execution, coverage and delivery with either progress
setting. It reads phase and worker times, configured and observed concurrency,
logical commands, unique service calls, reuse, managed memory and recorded
storage usage. It shows unavailable measurements explicitly and preserves
observed zeros. Logical commands and reuse have separate accounting scopes.
The same view works with a result reopened through `OPEN_RUN_ID`.

To qualify the builder and both installed distributions, run
`python scripts/local_release_check.py --report /tmp/stratbox-release-check.json`
in a local test environment. The `generated_clients` smoke executes the seven
source and calculation clients against an installed wheel and an installed source distribution. It
supplies verified installation state and controlled inputs. For the Install
cell itself, use a fresh kernel. It verifies the Git repository and full commit
through the installed distribution's provenance. With `LOCAL_WHEEL`, the cell
verifies the wheel hash and installs from the local wheel directory with
package indexes disabled. Put trusted dependency wheels in that directory
and provide any required system RAR extractor in advance. Installation and
`RUN_MODE` are independent. A `LOCAL_WHEEL_RELEASE_RECORD` from qualification on the
exact pinned core checkout also binds the core SHA and build identity. Use a
fresh kernel after changing the build. Colab browser transfer and system RAR
extraction have separate environment checks.

Local concurrency qualification is exercised by
`tests/core_target/test_parallelism_profile.py`,
`tests/core_target/test_http_parallelism.py`,
`tests/core_target/test_analytical_measurements.py`,
`tests/core_target/test_history_payload_boundaries.py`, and the analytical
integration tests. Their controlled cases establish actual concurrency,
continuous refill, ownership, failure cleanup, preserved coverage and the
58-issue payload boundary. Publisher-wide elapsed-time improvements depend on
the selected history, actual source availability and the execution host.

## 7. Compare local benchmark results

Run a controlled route comparison from a declared corpus:

```sh
python scripts/benchmark_analytical_routes.py case.json --output route-benchmark.json
```

The benchmark runs cold and repeated samples in fresh interpreters and records
input digests, the source checkout digest, task manifests and semantic product
comparisons. A changed publication or option is compared with the same changed
request in an independent empty profile. The report lists the changed products
relative to the seed and the comparison components relative to the clean
reference. For XLSX it checks sheet order, formulas, cached values and formats.
For ZIP it checks member order and content, retaining the physical digest as
separate evidence. An offline variant can declare a deliberately absent file
with `{"path": "original.xlsx", "missing": true}` to test retained-source reuse.
The report counts partial or unsuccessful coverage separately from complete
samples. Use `--instrument` in a separate series to inspect admission, readiness,
payload and storage calls. Inclusive call times can overlap.

For worker scaling, compare `4`, `8`, `16`, `32`, `64` and `100` on the same
hash-pinned inputs and explicit selection, starting with `industry_apk` debt and
issuance, then `escrow_history` and `dbf_csv`. Use one case and report directory
per worker count with a warmup and at least three measured samples. Each
sample pairs a cold profile and repeated work in that profile, in fresh
processes. Record the core SHA, Python and parser versions, host CPU, memory and
storage. Keep any live acquisition series separate from offline or replayed
inputs. Compare outcome, covered units and semantic products across worker
counts as well as within a case. Report median and range for complete samples
alongside worker peaks, extraction and calculation intervals, service calls,
reuse, managed memory and storage. Measure the progress interface and browser
transfer separately on a short Colab case.

Use the execution harness to measure cold standard catalog assembly, warm
lookup and repeated plan preparation. The cold SDK constructor runs in an
independent interpreter. Use `--no-counters` for a control series on the same
prepared execution workload.

```sh
python scripts/benchmark_execution.py --case catalog --samples 5 --output catalog.json
python scripts/benchmark_execution.py --case fanout --commands 100 --workers 4 \
  --profile disk --no-counters --samples 5 --output execution.json
python scripts/benchmark_product_lifecycle.py --matrix scale --no-allocations \
  --case xlsx-observations-15000 --samples 3 --warmups 0 --output products.json
```

Both route and execution harnesses accept `--repository` to apply the same
harness to a clean comparison checkout. The product harness reads back the
scientific cells from retained CSV and XLSX, including the 60,000 cells in its
15,000-observation XLSX case.

On Linux with Python 3.12.16 and numerical library threads set to one, five
alternating fresh-process pairs compared `03fdc2d` with the standard domain
collection change in isolation. Cold catalog assembly fell from a median of
5.41 s (4.49–7.73 s) to 3.49 s (3.25–3.66 s) with identical catalog identity.
Separate profiler runs counted 1,675,038 and 1,034,860 visits to `freeze()`.
The loader reuses records already frozen by the standard domains. Explicitly
constructed catalogs still normalize their supplied definitions. These samples
measure local catalog assembly. Route throughput depends on the scientific
workload, source availability, profile state and resources.
