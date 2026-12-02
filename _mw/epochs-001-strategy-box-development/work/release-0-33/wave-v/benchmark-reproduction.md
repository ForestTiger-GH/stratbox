# Wave V native cost capture and review

Status: the serial product core, scale, allocation and 100k required-prefix captures are complete. Core retained 72 completed workers. Scale retained eleven completed attempts, two bounded refusals, one refusal and three forced timeouts. The allocation anchor completed one warmup plus five measured workers; the separate 100k required prefix passed. All three derived capture-integrity summaries passed, while core and scale qualification remain incomplete because of open costs or incomplete workload scopes. The frozen implementation is commit `b5e30a546d859b2d826262b4eae76e8694906ef3`, source digest `4024ffc43a429948dcdb53ae812923d8a008a8a9950a17cfb643743bb2b35333`.

## 1. Capture order and exact commands

Run from `/workspace/scratch/b8e898e3e59c/stratbox`. The interpreter below has the qualified dependencies. Its editable installation points to another checkout, so the absolute `PYTHONPATH` is required. Each command writes a new artifact and an adjacent directory of original native samples. Keep every refusal, failure and timeout; choose a fresh output name for a later attempt.

The release coordinator first executes the unchanged target W01-small, W02-ports-3 and W03-sources-50 capture, with one warmup and five fresh-process measured samples for each case. Its output is `verification/comparable-costs.json`. The product capture follows, with no overlapping heavy process.

### 1.1. Product core: 72 serial worker processes

Eleven current cases have one warmup and five measured samples each. The additional baseline one-shot variant adds six processes. Each worker has a 600-second envelope and a 30-second timeout settlement grace.

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/scripts/benchmark_product_lifecycle.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--baseline /workspace/scratch/1d0fc95812a6/stratbox \
--matrix core --no-allocations \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-core.json
```

The recorded parent status is `measured`, with all 72 workers completed and both the exact row/source/representation and full accepted-content comparators true. The additional paired one-shot ledger-file flag remains open: 176,128 to 262,144 bytes, an increase of 86,016 bytes (48.84%). Native attribution remains unknown; this extra flag does not rewrite the separate legacy comparator's flags.

### 1.2. Product scale: 17 serial native attempts

The scale cases intentionally use one sample and no warmup. They establish the actual completed or refused scope and its measured resource use; they do not establish latency percentiles or a stable median. Large edition histories can reach the same 600-second worker envelope. The full command has a worst-case worker envelope of 17 × 630 seconds, although smaller development cases finished much sooner.

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/scripts/benchmark_product_lifecycle.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--matrix scale --no-allocations \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-scale.json
```

The 100,000-observation and 10,000-member cases remain actual attempts under the recorded default profile. A refusal is retained as a refusal. The default product member limit is 1,000 and the default proof budget is 4 MiB. No enlarged profile is substituted into the same result.

The original scale parent status is `incomplete`. The managed 100k case refused at sealing after an unknown evidence-budget assessment; 1,000 members refused during qualification and 10,000 members refused at declaration. Source-use counts 1,000/4,000 and the 1,000-edition history reached the 600-second envelope and required forced termination after the 30-second settlement period. Only parent timeout records survived for those three cases. Worker source-after confirmation, phase timings, RSS, canonical counts and completed prefixes remain unavailable. Every other scale case keeps its independent native outcome.

### 1.3. Separate product allocation anchor

The preceding two commands disable `tracemalloc`. They capture process RSS, while `python_peak_bytes` remains null. A distinct traced run is necessary to make a product Python-allocation claim. The following anchor retains the normal one-warmup/five-measured protocol and isolates instrumentation overhead from the untraced timing matrix:

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/scripts/benchmark_product_lifecycle.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--matrix core --case managed-member-1 \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-allocations.json
```

The final five measured allocation samples have Python-peak median 40,111,410 bytes (range 40,110,442–40,118,068), RSS median 128,172,032 bytes and traced end-to-end median 29.534 seconds. These timings remain separate from the untraced matrix. Add `--case delivery-members-10` only when intentionally extending this traced scope; its traced duration has not been measured. A `--quick` run is explicitly labelled development-only by the harness and cannot be relabelled as repeated final allocation qualification. Untraced cases remain outside the allocation anchor's scope.

### 1.4. Separate bounded impact probes

The product matrix does not execute PL-B09. These existing canonical-owner probes supply the requested current-source fanout and depth shapes. They each use one native sample and no warmup. The fixture uses an SDK-qualified seed and change plus claimless canonical graph nodes, with explicit graph budgets; it does not certify external publisher science.

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/scripts/benchmark_lifecycle_evidence.py \
--case fanout --size 10000 \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/impact-fanout-10000.json
```

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/scripts/benchmark_lifecycle_evidence.py \
--case depth --size 1000 \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/impact-depth-1000.json
```

## 2. B01–B15 capture scopes and supplemental routes

| Criterion | Native capture | Exact qualification limit |
| --- | --- | --- |
| PL-B01 | Unchanged W01-small pair; additional paired one-shot retention, six samples per variant including warmup | Exact rows, source uses, content and representation comparisons remain separate from process occurrence identity. No managed transition is requested. |
| PL-B02 | Coordinator's unchanged W02-ports-3 and W03-sources-50 pair | Final current-source artifacts and exact settings/identity comparison are required. Prior timing artifacts cannot substitute. |
| PL-B03 | 15k full managed delivery passed; the separate 100k required formation/render/retention/readback prefix passed | The optional 100k managed attempt remains refused. Section 5 records the separate required prefix, all 400k selected cells, bounded facts and exact canonical-payload availability. Each size remains a single attempt. |
| PL-B04 | Actual source-use vector sizes 1, 10, 50, 100, 1,000 and 4,000 with canonical proof, link, read and disk counters | These are controlled source-use objects, not separately acquired publisher feeds. Existing canonical basis probes are a separate measurement family. |
| PL-B05 | Actual 1/10/100/1,000/10,000 member attempts | 1 and 10 use repeated samples; the remaining scales use one attempt. Each required key is bound; exact content/representation/retention can be shared. The 10k default refusal does not establish a successful 10k product. |
| PL-B06 | Actual 10/100/1,000 edition build-and-CAS attempts, bounded history pages and transition detail | Ten editions use repeated samples; 100 editions completed once. The 1,000-edition attempt timed out with only a parent record, so its partial canonical history remains unknown. Historical retirement and GC latency are not measured here. |
| PL-B07 | Completed bounded MapCall binding for 58/93/197 members, window four, observed peaks 2/3/3 | This raw scope shares one scientific formation/representation/retention. Section 7 provides a separate actual acquisition plus distinct selection/View/render/retain/bind probe; its execution outcome must be read from its own artifact. |
| PL-B08 | Repeated ten-member physical delivery; one archive containing ten payload members; admitted 15k XLSX delivery | Real copies, marker, effects and readback. Ten inner ZIP entries comprise one managed archive artifact. They are not ten independently formed archive products. |
| PL-B09 | Separate current-source fanout-10,000 and depth-1,000 probes | Canonical graph budgets, bounded incomplete/continuation and exact scope. One structural measurement per probe; no statistical latency claim. |
| PL-B10 | Two concurrent same-slot writers, two independent-slot writers, and committed publication with lost acknowledgement | Repeated cases record CAS outcomes, lock wait/hold and physical calls under the writer lock. The unknown publication is reconciled against the exact committed transition. |
| PL-B11 | 120 actual build/publication cycles with reopen every 20 cycles and active-root protection | Historical editions remain retained. This does not claim steady-state archival retirement or GC cost. |
| PL-B12 | Completed ten-member lost-ack delivery/reconciliation; separate 100-member bounded-projection probe in section 7 | The original 180-second supplement completed initial copies, bounded projections and durable reopen, then timed out before reconciliation and full readback. Its native outcome remains incomplete. A separately declared 600-second observation is pending; both attempts remain independent of the ten-member timing case. |
| PL-B13 | Transition and default member-cap refusals; ten separately measured storage boundaries in section 7 | The ten-case supplement passed under explicitly controlled owner limits/injections. Logical records/pages, immutable-object bytes and physical database/WAL/SHM are separate; an injected ENOSPC-like error does not claim an actually full filesystem. |
| PL-B14 | Actual current-edition and pending-delivery recovery export, verification and fenced restore | One controlled edition and pending delivery, package bytes and closure. No broad recovery latency claim for a 1,000-edition profile. |
| PL-B15 | Exact publisher originals and opt-in SORS input capture remain separate | Controlled shapes do not replace unavailable 35-form, 197-DBF or seven real SORS inputs. Preserve external-input scope and actual skips. |

## 3. Comparable legacy cost review

After both original comparable artifacts exist, run the preserved helper. It reads evidence; it does not execute benchmarks or rewrite captures.

```bash
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/compare_costs.py \
--work /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v
```

The helper SHA-256 is `46d38a29a3346e0662deb6a432c111fc6475c50c8070369efb535a9f574c8277`. It validates original sample bodies and hashes, frozen source/build identities, exact workload and scientific/source-use identities, one warmup plus five measured fresh workers, identical instrumentation and existing settings. It also checks the observed SQLite journal mode, synchronous setting and page size before and after every sample and between builds. Explicit additional managed defaults remain disclosed.

Required open flags are: a comparable median increase above 15%; a target observed maximum above 115% of the previous observed maximum, with the five-sample statistical limit stated; an attributed new canonical population at a positive-zero byte boundary, or new canonical tables accompanied by at least one additional observed SQLite allocation page; and the five inherited Wave IV flags. Smaller range/storage signals remain visible review observations. No cost is silently waived.

`status=passed` means the measurement comparison is valid. `qualification_status=incomplete` remains while cost decisions are open. End-state disk/WAL bytes are not peak disk usage. Nested cumulative function time does not independently attribute total cost. The original source has no process-ID field or CPU-governor telemetry; the report does not invent them.

## 4. Helper gate reproduction

The already captured sixteen-test helper gate is preserved under `verification/attempts/cost-comparator-validation`. Its JSON/JUnit retain their original paths and hashes. The unmodified source is `test_compare_costs_original.py`, SHA-256 `4de1cb8b11b1dfb5c1813ed4281d4f5166377192341677f4384b2d35c7633789`. It imports the original `/tmp/wave-v-compare-costs.py` and uses the captured absolute Work path. In the original workspace it can be rerun as follows, with a new JUnit path:

```bash
/workspace/scratch/aa1669862b46/venv/bin/python -m pytest -q \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/attempts/cost-comparator-validation/test_compare_costs_original.py \
--junitxml=/tmp/wave-v-cost-helper-rerun.xml
```

A different workspace requires the recorded input locations or an explicitly recorded locator-only derived test copy. Reproduction must preserve the captured evidence rather than rewriting its metadata to match new paths. No helper test or benchmark is executed merely by preparing this document.

## 5. Conditional 100k required-prefix capture

PL-B03 requires formation, XLSX rendering and retention; managed build is optional. When the separate default-profile 100k managed attempt refuses, preserve its original outcome and execute this additional declared required-prefix probe after the allocation capture. Skip it if the managed case already completed its full numerical readback.

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
timeout --signal=KILL 630s \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/qualify_xlsx_required_prefix.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--freeze /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/source-freeze.json \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/xlsx-required-prefix-100000.json
```

The probe reuses the frozen Fixture, ordinary Actions and instrumentation. It measures the explicit validation/view/render/retention stages, verifies the retained ByteIdentity and all 100,000 rows/400,000 selected cells before closing the profile, and asserts zero managed records. It also reads and fingerprints the four exact canonical content, view, encoded-representation and retained-reference payloads, and compares the largest journal fact with the captured record-size limit. These reads share a finite query ceiling equal to the existing journal `max_value_bytes` (512 MiB), with separately recorded 4 MiB metadata reads. The query ceiling changes no profile default or managed proof limit. The probe captures one fresh native attempt, before/after state and source/build/harness identities, with a 600-second worker envelope. The outer process deadline allows 30 further seconds for settlement, then stops the process at 630 seconds if necessary; absent worker metrics remain unavailable. Python allocation tracing remains disabled. Its result qualifies only the declared required prefix and never changes the optional managed attempt's outcome.

## 6. Case evidence and capture-integrity roles

After the three product matrices exist, derive their separate case and capture-integrity reports. This command reads original evidence only and writes a new output directory plus a separate binding proposal. It does not edit final traceability decisions.

```bash
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/derive_product_cases.py \
--matrix /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-core.json \
--matrix /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-scale.json \
--matrix /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-allocations.json \
--freeze /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/source-freeze.json \
--baseline-inventory /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/baseline/inventory.json \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-case-evidence \
--bindings /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/product-measurement-bindings.json
```

A case receives `status=passed` only when every expected warmup/measured worker completed and its source/build, harness, count and original sample hash checks pass. Refusals and timeouts remain incomplete. A capture-integrity summary can receive `status=passed` for a faithfully captured matrix containing such outcomes; its claim is measurement integrity, while `qualification_status` and the literal outcomes preserve the actual limitations. An incomplete parent matrix does not replace an unrelated case's completed evidence. Open costs remain separate from both forms of evidence validity.

The actual derivation produced thirty case variants: twenty-four passed and six remain incomplete. All thirty capture-integrity checks passed; three parent-only timeout cases have incomplete worker measurements. The three capture-integrity aliases are `product-core`, `product-scale` and `product-allocations`, backed by their respective `verification/product-case-evidence/*.capture-integrity.json` files. The first two retain `qualification_status=incomplete`; the allocation anchor is qualified only for its declared one-member traced scope. `product-measurement-bindings.json` contains exact native and derived paths/hashes for the coordinator's independent final decisions.

The 100k required prefix actually completed in 130.543 seconds with peak RSS 434,913,280 bytes. It retained a 2,178,391-byte XLSX and verified all 400,000 selected cells. Four exact payload reads charged 23,918,204 decoded bytes in total under the recorded finite read ceiling. The largest fact was 1,619 bytes against a 16,384-byte limit, and all five managed record counts remained zero. These results do not turn the separate optional managed refusal into completion.

## 7. Additional finite refresh, delivery and storage measurements

These commands remain serial under the coordinator's quiet-slot assignment. At this revision, the ten-case B13 storage-boundary capture is observed passed in 54.770 seconds. The original B12 attempt is incomplete at its 180-second envelope; a distinct 600-second supplemental observation is authorized and pending. Two B07 helper-authoring attempts failed and are preserved; a third, explicitly finite graph is being prepared. B09 awaits its assigned capture. Their final outcomes belong to their own native artifacts. No result is inferred from a prepared command. The B09 commands and finite graph-budget scope are in section 1.4.

### 7.1. B07 actual acquisition and distinct refresh branches

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/qualify_refresh_shapes_finite.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--freeze /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/source-freeze.json \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/refresh-shapes-finite.json
```

The requested scope has one fresh default-profile process per shape, acquires one controlled workbook through the actual transport/domain route, then creates 58/93/197 distinct selected-date contents and View/CSV/retain/bind branches. Every CSV and exact common-source dependency is checked. The finite graph declares concrete inputs through Operation → Scenario → Cascade, with branch `i` depending on branch `i−4`; those explicit admission dependencies form four scheduling lanes under the four-worker default. Observed actual delegate concurrency must be greater than one and at most four, with no remaining active delegate. This is a declared finite graph, and its result cannot establish mapped-input field projection. The probe makes no original-publisher, 197-DBF or production-latency claim and requests no managed publication. Its raw outcomes remain independent of the completed binding-only cases.

Both earlier Work-helper attempts remain preserved. The original `qualify_refresh_shapes.py` produced `verification/product-refresh-shapes.json` and failed catalog admission with `graph.invalid_kind`. The separately corrected `qualify_refresh_shapes_corrected.py` produced `verification/refresh-shapes.json`; its three workers failed before any measured selection/View/render/retain/bind call, with observed stage concurrency zero. Neither captured failure qualifies the full refresh criterion. The finite helper above is a distinct authorized attempt with a new result path; its prepared command establishes no outcome.

### 7.2. B12 large delivery with bounded projections

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/qualify_large_delivery.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/large-delivery.json
```

The declared fixture has 100 member keys/destinations sharing one exact eight-row CSV representation. Its requested sequence loses one acknowledgement after an actual successful conditional copy, reopens the durable profile, reconciles the exact effect without resending that member, and checks member/marker bytes and bounded product, result and diagnostic projections. The default worker envelope is 180 seconds; this is one native attempt without latency-distribution or throughput claims. The raw sample is `verification/large-delivery.sample.json`; the parent log is `verification/large-delivery.log`. An earlier helper startup failure caused by a missing import is preserved separately under `verification/attempts/b12-helper-missing-argparse`; it is not an executed product workload or a discarded native result.

The original native attempt stopped with `status=incomplete`, `outcome=timed_out` after 179.787 seconds. Initial delivery took 145.604 seconds and performed each of the 100 member copies once: 99 were confirmed, one remained unknown, the pending-delivery root remained and the marker was deferred. Bounded intent/unknown-receipt pagination, manifest, result, diagnostic/error and tiny-budget projections passed. Durable reopening completed in 1.712 seconds, including the read-only reopened-record read. The timeout occurred before the remaining equality assertion, exact reconciliation, complete byte readback, marker and replay checks; those requested steps remain unqualified by this attempt. Source, build and probe identities stayed unchanged.

The coordinator authorized a new single-sample observation with the same helper, fixture, runtime and profile defaults and an explicitly wider 600-second measurement envelope. It uses a fresh result path and preserves the original 180-second record. At this revision it is prepared, not executed:

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/qualify_large_delivery.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--timeout 600 \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/large-delivery-600s.json
```

This supplement can qualify only the scope it actually completes. Its result cannot retrospectively change the first attempt's timeout or establish a 180-second completion bound.

### 7.3. B13 records, bytes, objects, proof reads and physical-space boundaries

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/qualify_product_storage_boundaries.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/storage-boundaries.json
```

The ten recorded dimensions are journal records, journal bytes, object count, aggregate object bytes, single-object bytes, proof-read bytes, ledger-page bytes, journal free-space floor, object-store free-space floor and transactional I/O rollback. Each has a fresh process, an actual published edition and pending delivery, a labelled owner-boundary injection, and a separately named successful control. Free-space cases deliberately place the reserve floor above observed free bytes; the after-staging ENOSPC-like failure is injected without filling the filesystem. Native children are retained under `verification/storage-boundaries-cases`, with `verification/storage-boundaries.log`. This is controlled boundary evidence, not default-profile throughput or a naturally occurring disk-failure measurement.

The five canonical product-row quota dimensions have a separate functional reproducer:

```bash
PYTHONPATH=/workspace/scratch/b8e898e3e59c/stratbox/src \
/workspace/scratch/aa1669862b46/venv/bin/python \
/workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/qualify_product_quotas.py \
--repository /workspace/scratch/b8e898e3e59c/stratbox \
--output /workspace/scratch/b8e898e3e59c/stratbox/_mw/epochs-001-strategy-box-development/work/release-0-33/wave-v/verification/product-quotas.json
```

It covers editions, slots, transitions, delivery intents and delivery outcomes under explicitly reduced finite quotas. Its role is native functional atomicity/retention evidence, not a frozen pytest node or a resource-throughput benchmark. Use a fresh output destination for every reproduction and preserve existing captures and failed attempts.
