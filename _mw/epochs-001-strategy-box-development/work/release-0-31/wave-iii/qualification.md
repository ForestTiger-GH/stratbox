# Wave III qualification record

**Decision: qualified for the declared finite local/offline scope.** All nine stage gates, 67 implementation substeps, 78 acceptance checks, 25 invariants and ten performance criteria have reviewed executed evidence. The complete regression, semantic contract comparison, normalized-source growth, original-limit stress, 120-cycle profile, four 10,000-member structural workloads and all 67 target benchmark samples passed. Independent wheel and sdist installations passed the final05 package gate. The release owner explicitly accepted the documented durability and verification costs: five time and two peak-allocation investigation flags remain recorded, and the 15% threshold is not described as cleared.

This record concerns the 0.31.0 candidate dated 2026-11-30. It does not describe a GitHub release or remote deployment. `final-decision.json` owns the item-level decisions. `stage-gates.md`, `acceptance-matrix.md`, `step-decisions.json` and `traceability.json` are projections of the same reviewed evidence. There are no pending qualification roles. The recorded environmental and scientific limits remain part of the accepted decision.

## 1. Current qualification result

| Evidence family | Reviewed outcome | Exact capture |
|---|---|---|
| Complete regression | **2,843 passed, 7 skipped, 10 warnings; 963.88 seconds.** No failures or errors. | `pytest-wave-iii-final-04.xml`, log and capture |
| Exact executed coverage | **2,850 unique collected cases = 2,850 executed cases.** All 78 acceptance mappings and all 1,561 baseline function dispositions accounted for. | `executed-trace-final-04.json` |
| Action, binding, portable and error contract comparison | **Passed, zero unresolved changes.** 105 actions, 1,012 bindings, five domains, 114 portable types, 2,149 errors and 168 locators reviewed. | `contracts-wave-iii-final-03.json` and full evidence |
| Prepared plans | **53/53 fixtures and 37/37 composites** prepare in both versions; selected bindings admitted. Every one of 344 default capability-field differences explicitly reviewed. | `prepared-plans-final-03.json`; separate contract review |
| Event ownership and growing fields | **Zero unknown sites or retired production consumers.** 24 event families, 28 target emitters, 83 literal occurrences and 24 read/ack sites reviewed. | `event-contracts-final-03.json` |
| Normalized source growth | **Passed** for 15,000 scientific observations with 1/10/50/100/1,000/4,000 source uses. Exact values, one result, exact links and atomic tight-quota refusals. | `source-state-growth-final-03.json` |
| Original stress limits | **Passed** for 15,000 observations ×50/4,000 uses under the original 1 MiB journal and 4 KiB source-row ceilings. | `original-limits-target-final-03.json` |
| Persistent profile | **All 11 checks passed** across 120 cycles, 121 maintenance/cursor checks, 13 prune requests and a cold restart. | `profile-120-final-03.json` |
| Large structural execution | **Map, Repeat, Dispatch and Collect passed at 10,000 members.** Repeat verifies every immediate predecessor and all 9,999 direct edges. | `structures-*-final-03.json` |
| Independent installed artifacts | **All 16 package steps passed** in final05, including all 18 explicitly scoped example entries in each installation and the corrected primary README navigation. | `release-check-final-05.json` |
| Paired repeated performance | **Complete and reviewed:** 134 samples, 112 measured and 22 warmups, 12 matched fixtures; all 67 target samples passed. Five time and two allocation investigations are retained and explicitly accepted. | `benchmark-state-final.json`, `performance-review-final-03.json`, release-owner acceptance |

A passing test mapping establishes executed assertions. Large workloads, resource growth, installed artifacts and semantic review have their own completed evidence. Final promotion checked the main executable tree, examples and primary README against the exact qualified identities, including the independently verified test-only bridge.

## 2. Implemented contract and deliberate semantic changes

One SQLite ledger commits exact accepted occurrences, authority witnesses, direct dependency edges, canonical roots and the compact acceptance fact in one transaction. Immutable objects hold portable scientific bodies and shared proof. Source State derives one compact result row plus explicit source links, coordinates, observations and representation relations. It does not grant authority independently of the canonical owner.

| Change | Implemented guarantee | Reviewed consequence |
|---|---|---|
| Atomic output groups | All mandatory members commit together. | An accidental per-output prefix is no longer acceptance. Earlier independent commitments survive later failure. |
| Exact canonical authority | Queries bind a particular accepted occurrence, subject, producer and scope. | Equal hashes and mutable projection-provider booleans cannot transfer qualification. |
| Exact retained representations | Every representation targets a specific accepted use. | A later equal ephemeral value cannot borrow a historical representation. |
| Normalized Source State | One bounded result and separate compact links replace rich rows repeated for every coordinate. | Consumers use `results`, `matching_links`, observations and an explicit coverage horizon. |
| Finite public reads | SDK and machine pages expose references, counts, truncation, cursor and coverage. | Complete proof and value reconstruction remain explicit separately budgeted reads. |
| Canonical cold point queries | A source-use/certificate query verifies its indexed exact witness path. | A single point lookup does not hydrate every source use or the complete Assessment. Full integrity and recovery still validate all semantics. |
| Exact graph ancestry | Repeat preserves its predecessor reference; Map/Collect/Dispatch preserve selected member expressions and canonical ordinal paths. | Equal values do not select an unrelated occurrence or inherit parent scientific authority. |
| Reservation ownership | The ledger reserves service completion, commitment resources and future source projection deltas. | Concurrent work cannot spend the same last capacity slot; durable pending projection charges remain until the bound owner applies and acknowledges its cut. |
| Recovery validation | Every retained derived result, link, observation and representation is checked against exact canonical proof. | Rehashed but semantically forged seed files fail before destination promotion. |
| Storage cutover | Epoch-two owners and recovery v3 reject incompatible old formats before mutation. | Historical profiles and unknown obligations remain with their original owner; no compatibility reader or silent migration is retained. |

Canonical acceptance and portable payload availability remain distinct. A value with a stable accepted identity can have an explicitly session-only body. Mutable or identityless operational state is retained only as a verified `output.record` member of its atomic group; it has no fabricated `AcceptedUseRef` and adds no Source State result row. Malformed `accepted.record` claims remain errors. Memory-owned retained objects are volatile; durable retention requires the persistent owner set.

The custom canonical provider boundary includes preparing a value, retaining its exact prepared closure for each new logical lease, releasing that lease and committing atomically. A missing mandatory `retain_prepared(ref, lease_id)` entrance fails provider admission before execution. Authorized collection can produce an explicit preparation cache miss; corruption and realm mismatches remain typed errors.

## 3. Final source identity and exact test-only bridge

The product and runtime measurements use freeze03. The complete final suite uses freeze04, which changes one test synchronization barrier. Their aggregate identities deliberately remain different:

| Identity | Value |
|---|---|
| Runtime03 executable tree | `ceee14312b7b8222a832f6aa063519ab773db7cba67201cea145570e983865b9` |
| Final04 executable tree | `309c0a1d2c4cfaf27abd4e1f708306263ecb7d5f9e5fecf005b6fe3455169f1a` |
| Shared product build | `stratbox:0.31.0:3a39d3643f7f63efd208e3d650aa467f8f8dc543732f31f53511b4f14b3d9df7` |
| Shared examples digest | `152eae4faaeef56f8422382eaf86f5297d9e36d4e53e0569df012bb5ae068174` |
| Independent bridge SHA-256 | `4bd7b1d1ba42242c479e811d6408e6c515c515d4ae5ecb1897ac4409cb034e50` |

The independent bridge compares all **1,357** scoped tracked and nonignored files. It permits exactly one difference: `tests/core_target/test_payload_preparation_reuse.py`. The old file hash is `f970884f03abcc6f359395cb1183b7faee409fb6a5dde0de07e5cec59270c0d1`; the corrected hash is `eb73160f23e8acdeecee5f7314c9188eb0b209309d9a9d0c9426b12465d8eb18`.

| Unchanged production group | SHA-256 |
|---|---|
| `src/**` | `a0bf970045273bd780578c49cdc5d4ee0116fa189249816f07591411cec49a44` |
| `scripts/**` | `87986a4edac618dc006f2ae6b1fa0fc5965067acc0ee6c61e49e4db404c9c70b` |
| `examples/**` | `152eae4faaeef56f8422382eaf86f5297d9e36d4e53e0569df012bb5ae068174` |
| `pyproject.toml` | `2392bdb20759279421ff797268f986a97c8244fba25c087c9bae947d95f02acc` |

The old test signalled that the second thread had started before its preparation had actually acquired a temporary ownership pin. The caller could then release its owner and the first preparation could finish before the second pin. A resulting `value.unsealed_owner` was consistent with that unguaranteed overlap. The corrected fixture signals only after the actual second pin has completed and asserts both distinct temporary owners before releasing the caller. It retains the single encoder, independent leases, outside-lock progress and lifetime/GC assertions.

The failed03 suite remains **failed**: 1,185 passed, one failed and one skipped before stopping. The corrected full04 suite is separately green. Runtime03 measurements retain their original identities and qualify the byte-identical product and measurement harness through this exact bridge. No arbitrary changed-file allowance is used. After every runtime03 capture completed, the single corrected test was copied into main; `final-main-identity-04.json` verifies that the delivered main tree is exactly the final04 executable tree, with the same product build, examples and final05 README bytes. The saved old/new test bytes, full diff, all scoped file hashes and portable verifier are included with the bridge; the verifier reconstructs both aggregate hashes without editing the checkout.

The root README navigation subsequently changed from the historical Wave I page to the current epoch-two/v3 guide. This is package metadata, not an executable change. `package-documentation-refresh-04-05.json` records it, and final05 independently rebuilt and installed the artifacts successfully. The current README hash is `b61ff6bf63810fa6cac1a0ac0fecd1a7c627e67f723192ad7a4077cafb240fb8`.

## 4. Full regression and semantic inventory

The execution reviewer joins the complete JUnit to the exact collected node set, expands every parameter variant, checks all 78 acceptance mappings and verifies every baseline replacement. It reports no missing, unexpected, failed or unreviewed skipped node. All seven final skips are the exact inherited optional real-input cases. They remain explicitly skipped rather than being counted as scientific successes.

The baseline function census contains **1,561** functions. **1,533** names remain: **1,449** have unchanged assertion bodies and **84** have explicit target-contract migration dispositions with before/after AST hashes. The other **28** functions have reviewed replacements. The exact execution join records 1,555 dispositions with passed cases and six with their inherited optional skip scope. These function counts differ from pytest's expanded case count.

The complete contract review preserves all 1,012 bindings, five domains and 168 resolved locators. Thirty-seven actions are unchanged; 68 have explicit explained semantic-schema changes. One hundred portable types are preserved, with 16 reviewed difference entries comprising 11 additions, two removals and three changes. For errors, 2,057 records are preserved and 98 differences are explained: 70 additions, six retired contracts, 21 owner/prose records and one structured quota-context extension. All 981 baseline source blobs used by the prepared comparator are verified against the original commit.

The added keyword-only `settlement_only: bool = False` field is a deliberate sealed public capability. The two authored reconciliation definitions set it to `True`; it requires declared effects and exact retained-obligation admission. Both versions prepare all 53 fixtures and 37 composites. The generic prepared comparison keeps its original exit code 1 and every one of the **344** added-default-field differences. A separate exact review resolves all 344 without pretending the resulting seals are byte-identical.

## 5. Normalized source growth and finite original limits

The source-growth fixture keeps one 15,000-observation scientific body fixed. Every case rereads the canonical value and checks complete bounded query output. It uses **4,096-byte journal facts and source rows**, a stricter fact ceiling than the default 16 KiB.

| Source uses | Results | Exact source links | Fact bytes | Result summary bytes | Total normalized rows | Logical source bytes |
|---:|---:|---:|---:|---:|---:|---:|
| 1 | 1 | 1 | 1,022 | 2,221 | 5 | 4,238 |
| 10 | 1 | 10 | 1,022 | 2,224 | 32 | 19,064 |
| 50 | 1 | 50 | 1,022 | 2,224 | 152 | 85,104 |
| 100 | 1 | 100 | 1,022 | 2,227 | 302 | 167,657 |
| 1,000 | 1 | 1,000 | 1,022 | 2,230 | 3,002 | 1,657,160 |
| 4,000 | 1 | 4,000 | 1,022 | 2,230 | 12,002 | 6,634,160 |

The growing metadata is explicit links, coordinates and current pointers. Scientific proof is not repeated inside each result row. Each deliberately insufficient projection budget refuses the whole candidate with unchanged rows, checkpoint and acknowledgement. The six-case probe took 33.024241172 seconds on the shared qualification host; it is a structural correctness capture, not an isolated latency comparison.

A separate capture reproduces the original **1 MiB journal / 4 KiB source-row** limits with 15,000 observations and 50 or 4,000 source uses. Both complete with one result and exact links; the acceptance facts are 1,610 bytes. The 4,000-use case contains 12,002 normalized rows and 7,027,225 logical source bytes. Logical quota bytes, SQLite database pages, WAL and SHM remain separate measured quantities. These results are not combined with the stricter source-growth envelope as if the settings were identical.

The source owner estimates future row/byte growth using the actual replay interpreter. It conservatively charges candidate results, coordinates, links, observations, representation relations and current pointers, plus checkpoint headroom. The ledger holds durable pending charges until the bound source owner applies and acknowledges its cut. A foreign projection cannot advance the shared consumer or release those charges. Restart, lost acknowledgement, tight quotas and competing runs have passed final regressions.

## 6. Actual large structural workloads

| Workload | Actual execution | Direct canonical edges | Largest fact | Measured script time |
|---|---|---:|---:|---:|
| Map | 10,000 accepted child results | 0 for literal independent inputs | 1,623 B | 691.081 s |
| Repeat | 10,000 actual passes and accepted values; 10,000 exact predecessor/input bindings checked | **9,999** | 1,635 B | 1,879.138 s |
| Dispatch | 10,000 declared alternatives; exactly one selected child executes | 0 for this literal input fixture | 1,625 B | 59.932 s |
| Collect | 10,000 selected members; existing membership is forwarded | No fabricated new accepted values | 1,204 B | 2.556 s |

Map's aggregate membership event is 687 bytes; Collect's aggregate event is 690 bytes. Repeat records 80,005 facts and 20,001 atomic groups. Its canonical store contains 150,008 objects totaling 111,942,477 bytes, with a 234,893,312-byte SQLite ledger. Its measured peak RSS is 613,808 KiB. All workloads stay within their explicitly recorded finite plan, value, journal and object envelopes.

All transient work reservations are released. The captures intentionally leave derived projection work pending: Map has 10,000 pending records, Repeat has 10,000 records / 20,027,782 bytes, Dispatch has one record and Collect has zero. Those durable charges protect future application and are reported separately from transient reservations; describing them as leaked work reservations would be incorrect.

The final Repeat capture closes the earlier concrete lineage gap. Its earlier freeze02 run produced the right final scalar but zero predecessor edges; that raw evidence remains development history. The final workload checks every exact immediate predecessor and all 9,999 edges. Separate seed/decoy, equal-member, nested-container and cold-restart regressions prove that structural ancestry is selected by references rather than equality.

## 7. Persistent operation and recovery

The final 120-cycle local profile passes all eleven checks. It makes 61 HTTP 200 and 59 HTTP 304 responses, transfers 249,856 body bytes, runs 121 maintenance/cursor checks, requests thirteen prunes and reopens once. It archives 61 effect receipts and 475 normalized source rows, discards 595 rows and explicitly retires 241 current rows.

The final journal tail, source applied cut and retained floor are 901; the source history floor is 890. The remaining hot source state contains 17 rows and 15,381 logical bytes. The verified recovery package has 1,692 files and 7,719,000 bytes, with 123 explicitly declared external dependencies totaling 249,856 bytes. Strict restored projection equality, receipt confirmation and original-writer fencing all pass.

The inner run took 208.6425 seconds, with 176.9325 seconds user CPU, 6.9005 seconds system CPU and 98,537,472 bytes peak RSS. This fixture exercises local acquisition, archive/prune, effects, notifications, restart and package verification. It does not establish live publisher availability, a notebook performance service level or storage-hardware power-loss guarantees.

## 8. Reviewed findings and executed resolutions

Every implementation finding below has final04 executed regression evidence. Earlier failed or incomplete measurements are retained as history rather than recast as passes.

| Finding | Final resolution and evidence |
|---|---|
| Commitment caps alone allowed concurrent service/projection oversubscription. | Transactional work/settlement reservations and durable pending projection charges; final concurrent last-slot, actual delta, restart and lost-ack tests pass. |
| Foreign source acknowledgement could move the shared consumer before reconciliation failed. | Validate the bound owner's durable cut before changing the consumer; regression retains cursor zero, blocked prune and successful later bound-owner catchup. |
| Terminal service floors did not always preserve promised completion room. | Service and settlement floor regression cases pass in the final complete suite. |
| Reconciliation admission depended on command names. | Explicit sealed `settlement_only` capability and exact retained-effect checks; definition, resealing, binding and machine-view tests pass. |
| Sealing could lose a reused child while the previous owner released it. | A transient exact owner pin protects preparation and abort cleanup; deterministic race test passes. |
| Shared-work tests relied on a 20 ms timing assumption. | Wait for observed `waiting_shared`, preserving the one-physical-call assertion. |
| One result carried 4,000 source uses and rich fields exceeded row limits. | Compact scalar/ref/count summary plus exact source links; fixed 4 KiB rows pass the original and growth workloads. |
| A valid identityless SORS state was treated as a malformed canonical accepted row. | Only the verified session-only `output.record` shape omits a durable result row; canonical siblings survive and malformed accepted claims reject. Full SORS staged routes pass. |
| CAS deduplication still allowed repeated full body/proof encoding per logical port or consumer. | Exact sealed-generation/realm payload memo and bounded immutable proof-plan memo; instrumented single-encode/hash and lease/corruption/lifetime cases pass. |
| Notification selectors hydrated rich proof trees. | Compact pages with one whole-prepare byte/member budget; exact selectors, member IDs, cursors, dedup and atomic refusals pass without proof-body reads. |
| Repeat, Map and Dispatch could lose exact original references during expansion. | Preserve expressions and canonical ordinal provenance, without inheriting parent scientific authority; final structural and adversarial ancestry tests pass. |
| Cold authority lookup decoded the full source-use/Assessment proof. | Exact canonical witness ordinal/path; two cold queries over 4,000 uses and a 10,000-item Assessment require six object reads and less than 300 KiB, with rich-proof hydration forbidden. |
| Dependency pagination could sort or scan beyond its stated budget. | Ordered prefix indexes and raw-candidate charging before horizon filtering; 2,048-fanout, post-horizon, SQL VM and byte-continuation regressions pass. |
| Two maintained Excel examples used retired provider/format entrances. | Current spreadsheet dispatch with explicit local file storage; exact cells and installed-module origin checks pass. |
| The singleflight test asserted thread start rather than real ownership overlap. | Exact second-pin barrier and two-owner assertions; the corrected full04 suite passes. Production bytes are unchanged. |
| Current navigation led to a historical epoch-one/recovery-v2 guide. | Current links now lead to epoch-two/v3; historical Wave I is labelled explicitly; final05 rebuilt and verified README package metadata. |

The bounded proof-planning memo has finite defaults of 1,024 field entries, 4,096 planned objects and 16 MiB. Verified-object tickets have 4,096 entries and 4 MiB of metadata. These are ephemeral CPU/memory optimizations, not authority or garbage-collection roots. Fresh logical leases and accepted occurrences remain distinct. Deep mutable evidence disables unsafe memo reuse, and public reads, integrity, export and recovery continue to verify bytes.

## 9. Paired performance gate and scientific scale scope

The complete matrix contains **134 paired raw samples across twelve fixtures**: 66 ordinary baseline samples plus one numeric-array million-observation baseline sample, and the corresponding 67 target samples. It includes **112 measured samples and 22 excluded warmups**. The eleven ordinary fixtures have five measured fresh-process executions after one warmup per version. The million-observation numeric array has one actual measured run per version, with no warmup, as declared before execution. All target samples passed on the unchanged runtime03 product and harness.

Exact fixture parameters, row counts, value identities, scientific digests and source-use sequence identities agree. Five fixture pairs complete successfully in both versions. Seven baseline pairs refuse at their existing row or journal ceilings, while their target counterparts succeed. Those seven pairs establish additional supported capability and receive **no time or memory ratio**. A correct live value before a legacy projection refusal is not a successful end-to-end baseline case.

The timing metric below is **invocation plus projection**. It excludes fixture construction, query, scientific checking, complete canonical value reread, full integrity validation and final storage inspection. Ordinary rows are medians of five measured samples; the million-row row is one observed pair.

| Successful fixture pair | Measured runs per version | Baseline core, s | Target core, s | Time change | Baseline peak Python bytes | Target peak Python bytes | Allocation change |
|---|---:|---:|---:|---:|---:|---:|---:|
| W01: 8 observations, one source | 5 | 0.176792 | 0.266936 | +50.99% | 2,814,359 | 2,256,321 | −19.83% |
| W03: 15,000 observations, one source | 5 | 23.060481 | 30.321021 | +31.48% | 35,263,878 | 34,491,662 | −2.19% |
| W04: 15,000 observations | 5 | 23.207579 | 29.405568 | +26.71% | 35,262,138 | 34,490,959 | −2.19% |
| W04: 100,000 observations | 5 | 160.757487 | 185.161117 | +15.1804% | 163,211,009 | 206,598,359 | **+26.58%** |
| W04: 1,000,000-row numeric array | 1 | 0.431099 | 0.795507 | +84.53% observed | 51,074,835 | 178,935,701 | **+250.34% observed** |

All five timing flags remain true. The 100,000-row result remains above 15% at full precision and is not rounded below the threshold. Its peak traced allocation increases by **43,387,350 bytes**. The single million-row pair increases by **127,860,866 bytes**, or **3.5034×**. These are material observed costs, not threshold passes. RSS also rises: 589,238,272→715,292,672 bytes for 100,000 rows, and 99,581,952→245,645,312 bytes for the million-row array.

The complete investigation separates those core regressions from extra verification. The target's proof/value/full-validation phase takes a median **47.127473 seconds** for 100,000 rows and **20.829620 seconds** for the single million-row array. The old route has no equivalent retained-value closure read. The target 100,000-row whole harness takes 252.757422 seconds versus 181.299674 baseline seconds; that larger ratio is not renamed as the cost of invocation and projection alone.

The counters and retained bytes establish additional immutable payload/proof persistence, exact capacity accounting and normalized page work. They do not isolate every extra millisecond or allocation. In particular, the 100,000-row canonical commit takes 38.637 ms while its core increase is 24.404 seconds; attributing that increase to the SQL commit would be unsupported. First-time canonical preparation is additional work after the worker starts, and complete rereading/validation is separately measured. There is no per-phase peak-allocation capture, so the 43.387 MB and 127.861 MB increases cannot be assigned exclusively to preparation or integrity validation. The accepted result makes no claim that every allocation is unavoidable or optimal.

Measurements use tracemalloc, function wrappers and SQLite tracing on a shared nine-CPU host. Recorded qualification jobs overlap some early samples. The 100,000-row measured samples and final million-row pair run after the recorded heavy jobs, but that is still not isolated-host execution. Repeated core ranges do not overlap: even the slowest baseline sample is faster than the fastest target sample in each repeated successful pair. Scheduling alone cannot explain away the measured CPU increase. No speculative timing or instrumentation correction is subtracted. The single million-row pair provides no population, variation or tail-latency estimate.

The independent reviewer recommended `accept_documented_costs`, with `threshold_cleared=false`. The release owner separately accepted that exact review and paired matrix in `release-owner-cost-acceptance-final-04.json`. The acceptance binds the full final product identity and preserves all five timing flags, two allocation flags and scope limitations. It accepts the stronger canonical durable-state contract within those measured bounds; it does not claim universal improvement, unchanged small-call latency, an isolated causal decomposition or a production SLA.

| Final decision input | SHA-256 |
|---|---|
| Paired matrix | `c7b673bb574b04e4810197f1b4ee91ecc9d790a3de3a341b08b89c106ef6eba7` |
| Independent performance JSON | `53f579bca4ca21471f2ce0abf8f26f7c3d8736a4c00a07b49fd4c2b27dd5f2b1` |
| Independent performance narrative | `7c09f1e95ae405d56a6e3e2559e68067c54c7519aa61fe1a0148d979761b2d3c` |
| Release-owner cost acceptance | `2f557ee7ce882a98bef44526e41caff5a7220f2cf7d8bb9b98fde158bd2d8008` |

Two original million-row mapping-dataset attempts remain separate negative observations:

| Historical attempt | Exact outcome | Measurement boundary |
|---|---|---|
| Entire mapping-row dataset supplied as a plan literal | `admission.plan_objects`; zero worker calls and zero facts | 366.768135983 s; peak RSS 2,799,374,336 B; peak traced Python allocation 1,138,129,403 B |
| Bounded count input returns the preconstructed mapping-row dataset | One worker call, then `value.copy_object_limit` | 263.854323041 s; peak RSS 1,883,914,240 B; peak traced Python allocation 619,899,911 B |

The successful million-observation fixture is separately named `W04-observations-1000000-array-produced`. It uses an exact `int64` ndarray of shape `(1000000, 2)`, containing every row index and value, plus a small admitted source context. Both versions use the same carrier, input and fixture construction. Full scientific digest, shape, dtype, source-use binding and target canonical reread are checked. This qualifies that synthetic numeric carrier; it does not claim that the mapping-row entrance became supported. The existing object-count limits were not raised to conceal those refusals.

A refused baseline and a successful target are never used as a speedup ratio. Measurements of different carriers are never paired. Python-level `fsync` counts do not measure SQLite's internal synchronization calls. Admission-to-worker time is not renamed as queue wait. A negative bounded refusal qualifies a budget check; it cannot substitute for the mandatory positive large-workload completion.

## 10. Installed packages and available scientific routes

Final05 packaging passed all sixteen steps: release integrity, internal imports, README links, pinned links, build, wheel inspection, sdist inspection, wheel installation, installed metadata, ZIP metadata, installed contract smoke, installed example catalog, independent sdist installation, sdist metadata, sdist contract smoke and sdist example catalog. The wheel is built from the sdist, and the sdist is also installed independently. The repeat completed after the root README metadata correction, with unchanged executable, product-build and example identities. Its recorded start and finish are 15:32:33.950317 and 15:36:41.064367 UTC; every step exited zero. The final05 wrapper records no explicit PYTHONPATH or BLAS thread environment values. The release script still pins checkout source for its own checks and verifies every loaded package module against each selected installed tree. This package run is not described as a one-thread measurement.

Each installed contract smoke resolves and signature-binds 168 locators, checks 114 neutral and 24 domain portable types, exercises 23 explicit domain-admission denials and verifies eighteen carrier routes: six formats ×RAM/staged/retained placement. Resolving a locator is not presented as executing all of its methods.

Each installation runs all eighteen maintained example scopes with exact package-module origin checks. Seventeen have successful offline routes. The two selective collector programs execute their exported functions with explicit fixtures, including 200→304/cold-restart behavior and complete DBF→CSV preservation sidecars and archives. The SORS example's incomplete synthetic publication bundle correctly returns `sors.source_validation_failed`; separate admitted strict-kernel and crosswalk/product routes succeed. This is not described as eighteen successful end-to-end CLIs or as full real-source SORS publication.

Available domain routes cover CBR escrow/corporate history, banking form semantics, DBF-to-CSV exact preservation, Rosstat KEP2 publication with at least 14,620 observations, literal FNS and Minfin multi-issue cold-restart/repeat routes, Frank RG archive behavior and SORS strict proof fixtures. Historical source sets unavailable in the workspace retain their explicit limitations below.

## 11. Baseline provenance and preserved history

| Property | Baseline |
|---|---|
| Commit | `fc1f26b3c170f75a1effdfd4bf9c3d948822b65a` |
| Git tree | `2350733340de1da630cb18046819e1b0f69afddb` |
| `src/stratbox` subtree | `703cffc6abeb2c4d85be236875505dab9541cce4` |
| Build | `stratbox:0.30.0:0bad7bf184189d348c49654cd678f28b70deea3d91b603b2f2cf160235c75cd5` |
| Catalog | 105 actions, 1,012 bindings, five domains, 105 portable types and 2,085 errors |

The original complete baseline ran 2,506 cases: **2,496 passed, three failed and seven skipped**, in 1,503.743 seconds. The three failures came from subprocesses importing the editable target checkout. A separate explicit baseline `PYTHONPATH` correction reran those three cases and passed all three in 9.633 seconds. The original report remains failed; the correction is not described as a second full baseline run.

Development captures remain preserved with their original identities. The initial target migration run recorded 2,517 passes, 27 failures and seven skips. The preliminary Map passed in 426.474008873 script seconds, approximately 426.525 seconds at its outer measurement boundary. Freeze02 later passed 2,753 tests with seven skips in 1,224.41 seconds. Its Repeat returned the right scalar with zero dependency edges, which motivated the final ancestry correction. None of these earlier results replaces the final03/04 evidence.

The prior detailed working narrative is retained in `qualification-working-history.md`; its pending statements are historical. Raw first/second-freeze partitions, the failed03 suite, both million-row mapping refusals, the exact bridge and all completed final captures retain byte hashes and lengths. The evidence directory's storage partition name is not a qualification status; the explicit reviewed role in `final-decision.json` determines admissibility.

## 12. Environmental and scientific limits

Qualification covers finite offline execution on the tested local Linux host, CPython 3.12.14 and SQLite 3.53.1, using one cooperating writer per profile. Process interruption tests exercise the software durability protocol; they do not establish hardware power-loss guarantees. The runtime measurements were captured on a shared nine-CPU qualification host, with concurrent workload context retained. Memory retention remains session-local, and recovery explicitly declares external provider dependencies.

The historical 35-issue forms set and 197-publication DBF workload are unavailable. They are outside the available real-input scope and are never relabelled as qualified by synthetic scaling. Live publisher access, notebook environments and application surfaces require their own qualification. No domain rule or strict SORS source-admission boundary was relaxed to turn unavailable material into a pass.

The final decision is closed within this scope. Every E00–E08 substep, Q01–Q78 check, I01–I25 invariant and P-G1–P-G10 performance criterion carries explicit reviewed evidence. Exact final-tree and saved-evidence verification passed; the seven optional real-input skips, both refused million-row mapping entrances and all measured regression flags remain preserved rather than converted into broader claims.
