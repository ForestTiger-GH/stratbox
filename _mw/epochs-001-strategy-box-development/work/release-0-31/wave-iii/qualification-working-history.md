# Superseded qualification working record

This snapshot preserves the pre-final working narrative. Pending statements describe that earlier review; the current decision is in `qualification.md` and `final-decision.json`.

# Wave III qualification record

**Decision: qualification open.** This record distinguishes the implemented
target contracts, executed development checks and the final captures required
to qualify the exact release tree. It is a working qualification record for
the 0.31.0 candidate dated 2026-11-30. It does not authorize a release on the
strength of static test references or preliminary measurements.

The trace review found an admission gap: finite commitment quotas alone did
not reserve service completion capacity or future normalized projection growth
across concurrent runs. Those reservations were integrated before the second
source freeze. The source owner supplies bounded candidate delta estimates and
a durable cut/usage snapshot; the canonical ledger owns outstanding charges.

Qualification subsequently found a separate P-G5 gap: several output ports can
re-encode the same sealed scientific body even though the immutable store
deduplicates its bytes. The release gate remains open while an exact
descriptor-scoped reuse mechanism and instrumented regressions are completed.
The second-freeze captures remain preserved for their recorded identity; they
cannot silently become third-freeze evidence.

## 1. Target contract and deliberate semantic changes

One SQLite ledger commits accepted occurrences, exact authority, direct
dependency edges, canonical roots and the compact acceptance fact in one
transaction. Immutable objects hold portable bodies and shared scientific
proof. A declared session-only body can have canonical acceptance and proof
without a fabricated durable payload promise. Source State derives one bounded
result row and separate source links, coordinates, observations and exact
representation relations.

| Change | Target guarantee | Reviewed consequence |
|---|---|---|
| Atomic output group | Every required member commits together. | A formerly visible accidental per-output prefix is no longer acceptance. Earlier independent groups remain accepted. |
| Canonical authority | Typed queries bind an exact accepted occurrence, subject and scope. | Equal value hashes and mutable projection-provider booleans cannot transfer qualification. |
| Exact representation | A retained representation targets a particular accepted use. | A later ephemeral occurrence cannot borrow a historical representation merely because content matches. |
| Normalized source state | One compact result plus explicit source links. | Consumers use `results`, `matching_links`, observations and an explicit horizon rather than rich duplicated output rows. |
| Explicit schema cutover | Old owner epochs reject before mutation. | Existing incompatible profiles and their obligations remain preserved; no legacy production reader is retained. |
| Safe bounded views | Compact SDK and machine pages expose references, counts and coverage. | Full proof and body reads are explicit separately budgeted operations. |
| Semantic recovery validation | Derived rows must agree with exact canonical proof and committed sequence. | Recalculated file hashes and internally coherent forged SQLite rows cannot qualify a recovery seed. |

The reviewed replacement ledger covers all 28 removed or renamed baseline test
functions. It records the original node, exact target nodes and the semantic
reason. The remaining 1,533 baseline function names are preserved; 82 of their
assertion bodies have explicit target-contract migration dispositions and
before/after AST hashes. The other 1,451 bodies are unchanged, with changes to
their surrounding module fixtures identified separately. These are
AST function counts; pytest parameter expansion produces a larger executed
case count. Name preservation is a census result, not a claim that a test
passed or that its assertions were unchanged.

## 2. Baseline provenance and correction

| Property | Baseline |
|---|---|
| Commit | `fc1f26b3c170f75a1effdfd4bf9c3d948822b65a` |
| Git tree | `2350733340de1da630cb18046819e1b0f69afddb` |
| `src/stratbox` subtree | `703cffc6abeb2c4d85be236875505dab9541cce4` |
| Build | `stratbox:0.30.0:0bad7bf184189d348c49654cd678f28b70deea3d91b603b2f2cf160235c75cd5` |
| Runtime catalog | 105 actions, 1,012 bindings and 5 domains |
| Portable vocabulary | 105 registered types |
| Error catalog | 2,085 definitions, 3,151 actual raise sites and 3,394 catalog sites |
| Dynamic adapters | 159 |
| Inventory violations | 0 |

The original full baseline run executed 2,506 pytest cases: **2,496 passed,
3 failed and 7 skipped**, with no test errors. Its recorded suite time was
1,503.743 seconds. The three failures came from subprocesses importing the
editable target checkout rather than the intended baseline source tree.
An explicit baseline `PYTHONPATH` rerun executed those three cases:
**3 passed**, 0 failed, in 9.633 seconds. The original failure report remains
preserved; the correction qualifies those three cases and is not described as
a second complete-suite run.

Raw baseline inventory, limits, logs and JUnit are preserved separately under
the baseline evidence partition. The trace manifest records SHA-256 and length
for both original bytes and compressed evidence. Optional skip reasons remain
in the JUnit summaries rather than being counted as successful real-input
qualification.

## 3. Development evidence and its limits

These captures preceded the final reservation integration. Their passing
outcomes establish useful behavior at their recorded identities, and final
release claims require the corresponding frozen-tree reruns.

| Capture | Observed result | Qualification scope |
|---|---|---|
| Initial target migration suite | 2,517 passed, 27 failed, 7 skipped; 2,551 total; 1,432.977 seconds. | Preserved development failures; this is not the release test result. |
| Recovery suite | 69 passed, 0 failed; 9.163 seconds. | Independent package checks, exact owner validation, suffixes, retirement and external obligations at that development tree. |
| 15,000 observations, 50 source uses | 1 result and 50 links; compact acceptance fact 1,610 bytes. | Positive preliminary capacity and scientific identity checks. |
| 15,000 observations, 4,000 source uses | 1 result and 4,000 links; compact acceptance fact 1,610 bytes; 12,002 normalized hot rows; 7,027,231 logical source bytes. | Scientific observations and source-index observations are different counting units. |
| 10,000-member Map | Successful exact 10,000-item result; 50,006 facts; largest fact 1,621 bytes; aggregate fact 687 bytes. | Actual preliminary full workload, with finite declared plan and owner limits. |
| Repeated profile, 120 cycles | 61 HTTP 200 and 59 HTTP 304 responses; 1 restart; 121 maintenance operations; final source and ledger cut 901. | Offline HTTP fixture and local filesystem/recovery behavior. |

The preliminary Map JSON records **426.474008873 seconds** for the measured
case. Its outer log measurement is approximately **426.525 seconds**. These are
different measurement boundaries; neither should silently replace the other.
That capture used implementation identity
`stratbox:0.31.0:a99f9b7ab40f369a1f252559406a7e0f737d93c13aa8c698d5ea3b92f99f16ae`.

The 4,000-use source capture measured 15,134,720 database bytes, 15,400,592 WAL
bytes and 32,768 SHM bytes. Logical quota bytes and physical SQLite footprint
are reported separately. Its execution and projection measurements were
9.349593371 and 1.829143854 seconds respectively. The 50-use equivalents were
4.248886791 and 0.045104244 seconds. These single development observations are
not a repeated performance comparison.

The profile capture transferred 249,856 body bytes, archived 61 effect receipts,
archived 475 normalized rows, discarded 595 rows and explicitly retired 244
current rows. It made 13 prune requests. The final source state retained
17 hot rows and 16,077 logical bytes; its observed hot maxima were 31 rows and
31,193 bytes. The recovery package contained 1,211 files and 6,833,461 bytes,
with 123 external dependencies totaling 249,856 bytes. Recorded checks passed
for that preliminary fixture. The environment was CPython 3.12.14, SQLite
3.53.1 and Linux/glibc 2.41.

### 3.1 Findings resolved before the frozen capture

These reviewed findings remain part of the qualification record. Their
development regressions must also appear in the final executed suite.

| Finding | Reviewed disposition | Final evidence required |
|---|---|---|
| Service and future-projection growth could compete for the same remaining capacity. | The canonical owner reserves service room and durable pending projection charges; source estimates use the replay interpreter and actual applied cut. | Concurrent admission, quota rollback, restart and apply/ack regressions. |
| A foreign projection could advance the shared consumer before its capacity reconciliation was rejected. | Acknowledgement now validates the bound owner's durable cut before changing the consumer, preserving its replay prefix and later catchup. | Foreign-owner refusal with unchanged consumer, blocked premature prune and successful bound-owner replay. |
| A result seal could lose a reused child when its previous owner released during preparation. | Sealing holds a transient exact owner pin, including abort cleanup. | The deterministic previous-owner-release/seal race regression. |
| A shared-work fixture assumed a second consumer had joined after a 20 ms delay. | The fixture now waits for its observed `waiting_shared` state and retains the exact one-physical-call assertion. | The shared-work runtime regression; no elapsed-time assumption. |
| Terminal service reservation floors could leave completion facts without their promised room. | The ledger service reservation floor is under final review with explicit settlement tests. | The final reservation suite and bounded ordinary-capacity/settlement cases. |
| Admission selected reconciliation by specific command names. | A sealed keyword-only `settlement_only: bool = False` capability replaces name-specific behavior. `True` requires declared effects and exact retained-obligation checks; the two authored reconciliation commands declare it. | Definition/binding validation, resealed-policy rejection and machine-view preservation. |
| The profile compared a live source snapshot from before export's final fold with the exported later cut. | The probe now captures the live comparison snapshot immediately after coordinated export and retains strict full snapshot equality. | The final repeated profile run with the 4,096-byte source-row cap. |
| The million-row baseline benchmark supplied the entire dataset as a plan literal and reached the unchanged one-million-object admission guard before a worker ran. | Preserve this refusal as an input-entrance measurement. A separately identified bounded invocation must produce the million-row output to qualify its accepted-value, proof and projection path. | An actual positive million-row output run; identical generated-output entrance for any baseline comparison. |
| The first frozen full suite found that a mixed SORS group contained a canonical graph and a valid native session-only state without a durable accepted identity. | Projection now recognizes only the verified epoch-two session-only `output.record` shape as group metadata; it omits its durable result row while preserving its canonical sibling. Incomplete `accepted.record` and partial identity/payload claims still reject. | Both-store mixed-group/negative regressions, the complete SORS staged route and a refreshed frozen capture. |
| CAS deduplication alone allowed repeated full payload encoding for several ports carrying the same sealed object. | P-G5 requires reuse scoped to the exact admitted immutable descriptor and owner realm, with a fresh prepared root for each logical acceptance. Content equality remains separate from authority. | Pending implementation, per-port encoder-count and cleanup regressions, followed by a new frozen capture. |
| Notification member selection resolves rich acceptance records before filtering summary fields. | Review the resolver against the compact acceptance-page API and a finite total read budget, so a small selector does not need shared proof bodies. | Pending bounded member-resolution review and a proof-read regression. |

The command capability is an intentional public semantic-schema change.
Inventory and prepared-plan comparison must show the new default explicitly,
the two authored `True` values and their resulting definition, catalog and plan
identity changes. A broad identity-change allowance is insufficient.

The original million-row input-literal capture recorded
`admission.plan_objects`, zero worker calls and zero facts after
366.768135983 seconds. Its peak RSS was 2,799,374,336 bytes and peak traced
Python allocation 1,138,129,403 bytes. Those measurements include fixture and
rejected admission work; they are not successful output-processing latency or
a denominator for a successful-target speedup claim.

The next attempt, `W04-observations-1000000-produced`, used a bounded count
input and returned the same preconstructed mapping-row dataset. It reached one
actual worker call, then refused at the existing `value.copy_object_limit`
boundary. Its measured wall time was 263.854323041 seconds, peak RSS
1,883,914,240 bytes and peak Python allocation 619,899,911 bytes. The complete
capture, including its primary diagnostic and diagnostic-contract finding, is
preserved separately. Million-row mapping datasets remain subject to these
existing plan/copy object limits.

The separately named positive million-observation case uses an `int64` ndarray
with shape `(1000000, 2)` containing exact row indices and values. Its bounded
authored input and source context are identical in the compared versions.
Fixture construction remains measured; full index/value digest, shape, dtype,
source-use binding and target canonical reread must pass. This is a synthetic
numeric-observation carrier qualification, not a claim that the mapping-row
dataset entrance became supported. The other eleven case definitions remain
unchanged. The planned matched matrix contains 67 raw samples per
implementation: 55 ordinary measured samples, 11 warmups and one array-produced
million sample. Both unsuccessful mapping-dataset attempts remain additional
separate observations; timing ratios never compare different carriers or
failed and successful outcomes.

## 4. Required finite verification matrix

The stage record covers **E00–E08 and all 67 explicit substeps**. The acceptance
matrix covers **Q01–Q78**, the invariant review covers **I01–I25**, and the
performance record covers **P-G1–P-G10**. Every static test mapping uses an exact
node ID resolved against the current test tree. A missing or ambiguous target
node causes trace refresh to fail.

| Verification family | Required execution |
|---|---|
| Functional baseline comparison | Preserve full baseline evidence and the separately explained subprocess correction. Compare catalog items and prepared routes, not counts alone. |
| Full target regression | Execute the complete suite after the executable source/test/script tree is frozen. Preserve raw JUnit, failures, errors and optional skip reasons. |
| Required faults | Exercise multiport rollback, ambiguous commit, process death, bad proof/ref/schema, false derived authority, filtered coverage, quotas and incomplete roots. |
| Concurrent admission | Exercise competing service reservations and committed-but-unprojected charges; prove no oversubscription, exact release, restart reconciliation and available reserved settlement. |
| Repeated W01–W04 | Use identical offline fixtures and stated warmup, with at least five measured repetitions for ordinary cases. Preserve timing, allocations, RSS, I/O, logical/physical bytes, rows and identity/proof equality. |
| Large scientific values | Actually complete 15,000, 100,000 and 1,000,000 observations under declared budgets; the million-row case needs at least one full measured execution per compared version. |
| Many source uses | Hold scientific data fixed while testing 1, 10, 50, 100, 1,000 and 4,000 uses. Prove one result, exact links, bounded row/fact sizes and linear compact metadata growth. |
| Structural workloads | Actually execute 10,000-member Map, Repeat and Dispatch; preserve exact structural membership and output checks. Map's aggregate fact has an explicit compact manifest. |
| Long-lived profile | Repeat unchanged/changed acquisition, projection, archive, prune, effect/notification obligations, close/reopen and verified recovery. |
| Scientific route breadth | Exercise the carrier matrix and CBR, forms, Rosstat KEP2, FNS, Minfin, Frank RG and SORS fixtures with exact scientific/proof assertions. |
| Package qualification | Build and install wheel and sdist in clean environments, run public entry points and examples, then check source identity and release integrity again. |

An explicit bounded refusal qualifies a negative budget check such as Q07 or
P-G8. It does not qualify a positive large-workload completion requirement.
An original-version refusal is useful comparative evidence but cannot be
reported as a target speedup. If a mandatory positive case cannot execute,
its stage remains open with the exact blocker.

Median elapsed time and peak Python allocation regressions greater than 15%
require a reviewed explanation against the matched baseline. This is an
investigation threshold, not a universal performance service level. Retain
absolute cost, sample count, variation, baseline outcome, synchronization mode
and the original capture when a recapture is justified. An unavailable metric
must be labeled unavailable; admission-to-worker time cannot be renamed as
queue wait, and Python-level `fsync` counts cannot represent SQLite's internal
sync calls.

The dispatch workload must reflect actual dispatch semantics: it chooses one
eligible alternative from a finite declared membership rather than inventing
10,000 independent executions. Repeat must actually perform the declared
iterations. Their result identities, acceptance counts and structural facts
are checked separately from the Map aggregate.

## 5. Admission and projection reservation closure

Finite byte caps and per-row atomic checks are necessary but leave concurrent
admission oversubscription unresolved by themselves. The required contract has
three boundaries: preflight identifies deferred data-dependent work; admission
reserves minimum service capacity; commitment reserves its actual canonical
envelope, links, roots and future projection growth.

The source owner measures candidate growth through the same interpreter used
for replay. It charges each candidate result, coordinate, link, observation,
representation and current pointer as new. This is a documented conservative
upper bound: shared coordinates and overwritten pointers can release excess
headroom after application. A single checkpoint slot reserves the full
configured row allowance for cursor growth. Outstanding commitments remain
charged against the source's durable applied cut. The ledger persists and
reconciles the charges; Source State does not introduce a second acceptance
authority or an independent cross-database transaction.

This design requires explicit tests for lost acknowledgements, restart with
unprojected work, rejected oversize rows before accepted claims, and multiple
runs competing for the same remaining capacity. The dedicated source capacity
tests cover real 1/50/4,000-use deltas, observation pointers, terminal-only
cursor growth, conservative-headroom release and the apply/ack boundary.
The integrated ledger/runtime reservation tests close the competing-run part.

## 6. Final decision checklist

### 6.1 Completed captures at the second source freeze

These completed captures match `source-freeze-02`; the complete release decision
still depends on the remaining regression, workload and package reports.

| Identity | Recorded value |
|---|---|
| Executable tree, including source, tests, scripts and packaging | `9107a02b7be1627496870c7ac7f79878ec4ab39bba87d2f09a0b45ffb88d01a3` |
| Source-byte digest | `2cc4b9ceb8ee03dd1e2f074dd2738d6f5f0a0e8e7342163a50fc302968cab838` |
| Implementation identity | `stratbox:0.31.0:908e7485fb71447a3fc85fafdb06a5e49e0a19084759c7bc34a31d93963be026` |

The final inventory has 105 actions, 1,012 bindings, five domains, 114 portable
types and 2,149 error definitions, with zero inventory violations. A supplemental
baseline inventory resolves its 168 executable locators under explicit baseline
import resolution. All 168 locators and signatures match the target; all 1,012
domain bindings and all five complete domain records are unchanged.

The per-item review preserves 37 unchanged action contracts and explains all
68 command changes. Every command receives the sealed `settlement_only` field;
only the two authored reconciliation commands declare `True`. The source query
and assessment ports now use `SourceStatePage` and explicit continuation/byte/scan
entrances. Notification preparation declares bounded member resolution and the
within-sequence intent continuation. The complete before/after records remain
in `contracts-wave-iii-final.full.json.gz`.

Portable-type review preserves 100 types unchanged, modifies three exact field
contracts, adds eleven normalized evidence/query types and removes two retired
rich source-state DTOs. Error review preserves 2,057 definitions unchanged,
adds 70 explicit typed failure contracts, removes six retired segment/parser
contracts, updates 21 owner/prose records and extends the structured source
quota dimensions in one definition. No unreviewed contract difference remains.

Both compared versions prepare all 53 fixtures and all 37 composites. Every
target selected binding is admitted. The original generic comparison retains
344 `REVIEW_REQUIRED` differences: each is exactly an added
`BoundCommand.settlement_only=False` field. The explicit Wave III review resolves
all 344 while retaining the complete original differences; it does not claim
byte-identical plan seals.

The final source-growth probe holds 15,000 scientific observations fixed and
executes 1, 10, 50, 100, 1,000 and 4,000 source uses. Every case has one result
and the exact link count. Facts remain 1,022 bytes; result summaries remain
2,221–2,230 bytes under the 4,096-byte fact and row caps. The 4,000-use case has
12,002 total normalized rows and 6,634,160 logical bytes. Every deliberately
undersized projection rejects atomically with unchanged rows, checkpoint and
acknowledgement. The total 41.294716573 seconds is a structural correctness
capture under concurrent release checks, not an isolated latency benchmark.

First-freeze captures are retained byte-for-byte in their own partition. They
establish their original observations but do not substitute for the corrected
source identity above.

The original-limit rerun at this second freeze completed both 15,000-observation
cases under the original 1 MiB journal record limit and 4,096-byte source-row
limit. Both acceptance facts are 1,610 bytes. The 50-use case has one result,
50 links, 152 normalized rows and 90,071 logical source bytes. The 4,000-use
case has one result, 4,000 links, 12,002 normalized rows and 7,027,225 logical
source bytes. Its database, WAL and SHM measurements are 15,970,304, 16,274,032
and 32,768 bytes respectively. This run preserves the original envelope and
is separate from the stricter 4 KiB growth probe.

The second-freeze 120-cycle operating-profile capture passed all eleven
checks. It made 61 HTTP 200 and 59 HTTP 304 responses, transferred 249,856 body
bytes, performed 121 maintenance calls and thirteen prune requests, and
reopened once. It archived 61 effect receipts and 475 normalized rows,
discarded 595 rows and retired 241 current rows. Its final source/journal cut
is 901, with 17 hot source rows and 15,381 logical bytes. The verified recovery
package has 1,572 files, 7,574,116 bytes and 123 external dependencies totaling
249,856 bytes. Strict restored projection equality and receipt confirmation
passed. The process measurement records 187.488573194 seconds and 99,614,720
bytes peak RSS; it is an offline local-profile capture, not a notebook SLA.

The static event audit records 24 baseline and 28 target publication call
sites, 83 target literal event occurrences and 23 read/acknowledgement calls.
It classifies all 24 event kinds, every growing field and every current
consumer location, with zero unreviewed locations or retired production
consumers. The two `output.accepted` occurrences are explicit refusal guards.
Five old-symbol occurrences belong to three historical-only benchmark/fixture
scripts and have individual dispositions. This audit is a source review;
runtime behavior still requires the associated final JUnit and workloads.

### 6.2 Third-freeze work and remaining release decision

The complete second-freeze regression passed 2,753 tests, with seven explicit
optional skips and ten warnings, in 1,224.41 seconds. Its XML, log, capture and
all four structural workload records are preserved byte-for-byte with the
second-freeze evidence. Subsequent review found required work not established
by that passing suite, so the release decision remains open.

Shared immutable scientific values and proofs were still encoded repeatedly
for separate logical ports or consumers. The isolated correction reuses exact
sealed-generation payload preparation and exact immutable proof planning, with
finite cache accounting and fresh independent logical leases. Public reads and
recovery continue to verify bytes. Notification preparation also hydrated full
proof trees to inspect compact selector metadata; its isolated correction uses
bounded compact member pages and one byte/member budget across all groups in a
preparation. Sixty-two focused notification checks passed in development.

The 10,000-pass Repeat capture returned the correct final value but had no
predecessor dependency edges. Expansion had replaced the previous output
reference with a scalar. The correction preserves the original expression and
must prove all 9,999 adjacent direct edges when the initial state is a literal.
Related Map/Dispatch member expansion now receives a separate exact provenance
review: ordinal/container ancestry must survive without granting scientific
authority merely because payloads are equal. An indexed authority point lookup
also requires correction where it still expands a complete 4,000-use proof.
These findings require new final captures; neither equal returned values nor a
passing earlier full suite closes them.

The maintained example diagnostic accounts for all eighteen programs. Seventeen
have successful actual offline routes, including the two collector functions
through exact exported-function fixtures. The SORS CLI correctly rejects the
incomplete synthetic publication bundle; separate strict numerical and
crosswalk/product routes pass. Two Excel examples needed migration from removed
provider/format entrances. Their replacements pass exact cell checks. The new
installed example runner emits one JSON record and verifies every loaded
`stratbox` module against the selected installation. The final package gate must
repeat these scopes for independently installed wheel and sdist packages.

| Required closure | Current record |
|---|---|
| Encoder/proof reuse and compact consumer reads | Isolated fixes and instrumented tests; final integration and matched benchmark recapture required. |
| Exact structural ancestry and bounded indexed authority | Concrete review findings above; complete fixes and final stress evidence required. |
| Reservation integration and Q56 concurrent vectors | Implemented and included in the second-freeze suite; require final-tree execution. |
| Q26/Q51 crash boundaries and Q39 exact-empty selection | Dedicated regression coverage passed; require final-tree execution. |
| Final source identity and environment | Third freeze captured; final files use the `-final-03` suffix and record exact executable and example identities. |
| Complete final target collection and JUnit | Exact collected node IDs must match complete execution, with optional skips separately retained. |
| Paired repeated benchmarks and maximum structures | Final target reruns must match unchanged baseline carriers and settings; failed million-row mapping attempts remain separate. |
| Full action/binding/prepared-plan/event disposition | Second-freeze review has zero unresolved differences; recapture and review the final tree. |
| Clean independent wheel/sdist installations | Execute contract checks and all eighteen example scopes, including both exact collector integration routes, against each installed package. |
| Every Q, I, E and performance gate reviewed | Trace references exist; closure requires executed evidence and substantive review of every criterion. |

The separate final-decision record owns the release decision. Refreshing trace
maps or copying raw captures never turns a pending requirement into a pass.


### 6.3 Frozen third-capture evidence

The integrated third freeze records executable digest
`ceee14312b7b8222a832f6aa063519ab773db7cba67201cea145570e983865b9`, build identity
`stratbox:0.31.0:3a39d3643f7f63efd208e3d650aa467f8f8dc543732f31f53511b4f14b3d9df7`
and examples digest
`152eae4faaeef56f8422382eaf86f5297d9e36d4e53e0569df012bb5ae068174`.
The completed product/runtime captures below preserve those identities before
and after execution. A later test-only synchronization correction has a distinct
aggregate tree identity. Its complete regression rerun must carry that actual
identity and an explicit reviewed file/hash bridge proving unchanged product,
measurement harness and example bytes. Runtime measurements keep their original
identities; they are never relabelled as captures of another aggregate tree.

The final inventory has 105 actions, 1,012 bindings, five domains, 114 portable
types, 2,149 error definitions and 168 resolved locators, with zero violations.
It classifies 3,580 actual raise sites, 272 other factory sites and 189 dynamic
adapters. The complete semantic comparison preserves all 1,012 bindings, all
five domains and all 168 locators. Thirty-seven actions remain unchanged and
68 have explicit reviewed contract changes. The exact type and error dispositions
remain the same as in the earlier reviewed cut; no unknown change remains.

Both baseline and target prepare all 53 fixtures and 37 composites. The original
comparison retains its exit code 1 and all 344 explicit `settlement_only=False`
default-field differences. The separate exact review explains every difference
and passes with zero unresolved entries. It also verifies all 981 files in the
baseline comparison tree. The final event audit has 24 baseline and 28 target
emitters, 83 event occurrences and 24 read/acknowledgement sites, with zero unknown
locations or retired production consumers.

The final source-growth capture passes all six source-use counts against the
same 15,000-observation body. Facts are 1,022 bytes and summaries 2,221–2,230
bytes. The 4,000-use case has one result, 4,000 exact links, 12,002 total
normalized rows and 6,634,160 logical bytes. Every deliberately undersized quota
refuses atomically with unchanged state and acknowledgement. The probe took
33.024241172 seconds on the shared qualification host; that is a structural
capture rather than an isolated latency comparison.

The final collection contains 2,850 unique exact test nodes. The third-capture
suite stopped after 1,185 passes, one failure and one optional skip in 125.05
seconds. The failing new singleflight test signalled that its second thread had
started before the second preparation acquired a temporary owner. The caller
could then release its owner and the first preparation could complete before
the second pin, making the observed `value.unsealed_owner` legitimate. The
correction waits for the actual second pin and asserts both distinct preparation
owners before releasing the caller. It preserves the single encoder, independent
journal leases, outside-lock progress and exact lifetime assertions.

The failed report remains intact. Full regression must run again on the
corrected test tree. Product/runtime measurements continue on the unchanged
third-freeze product and harness; final acceptance requires a narrow documented
file/hash bridge and exact full-suite node coverage. Collection alone establishes
no pass. Maximum structures, paired measurements and installed artifacts remain
separate required reviews.


### 6.4 Exact test-only qualification bridge

The corrected complete regression uses aggregate executable digest
`309c0a1d2c4cfaf27abd4e1f708306263ecb7d5f9e5fecf005b6fe3455169f1a`.
Its product build and example identities are identical to the third capture.
An independent comparison verifies 1,357 scoped tracked/nonignored files and
exactly one changed file: `tests/core_target/test_payload_preparation_reuse.py`.
The old test-file SHA-256 is
`f970884f03abcc6f359395cb1183b7faee409fb6a5dde0de07e5cec59270c0d1`;
the corrected SHA-256 is
`eb73160f23e8acdeecee5f7314c9188eb0b209309d9a9d0c9426b12465d8eb18`.
The full diff and per-file inventory remain in the independently verified bridge
record. Its exact schema, source hashes and allowed file are checked again by
the execution-trace reviewer.

| Production group | Equal SHA-256 in captures 03 and 04 |
|---|---|
| `src/**` | `a0bf970045273bd780578c49cdc5d4ee0116fa189249816f07591411cec49a44` |
| `scripts/**` | `87986a4edac618dc006f2ae6b1fa0fc5965067acc0ee6c61e49e4db404c9c70b` |
| `examples/**` | `152eae4faaeef56f8422382eaf86f5297d9e36d4e53e0569df012bb5ae068174` |
| `pyproject.toml` | `2392bdb20759279421ff797268f986a97c8244fba25c087c9bae947d95f02acc` |

This is a specific test-synchronization disposition. It does not waive arbitrary
source differences. The complete fourth-capture suite and final installed
package checks must pass. Earlier runtime measurements retain their actual
third-capture provenance and qualify the byte-identical product and measurement
harness. The third-capture failed suite remains failed.

The third-capture 120-cycle profile passes all eleven checks, including strict
restored projection equality. It makes 61 HTTP 200 and 59 HTTP 304 responses,
transfers 249,856 bytes, runs 121 maintenance/cursor checks and thirteen prunes,
and reopens once. The final cut is 901, with 17 hot rows and 15,381 logical
bytes. Its verified package has 1,692 files, 7,719,000 bytes and 123 external
dependencies totaling 249,856 bytes. The original-limit stress also passes:
15,000 observations with 50 and 4,000 exact source links, under the original
1 MiB journal and 4 KiB source-row ceilings, with largest facts of 1,610 bytes.

Map executes 10,000 actual accepted child results; its largest fact is 1,623
bytes and its aggregate membership event is 687 bytes. Dispatch verifies and
selects from 10,000 alternatives, executes the selected child once and commits
one accepted child result; the largest fact is 1,625 bytes. Collect resolves
10,000 selected members with a 690-byte aggregate event and a 1,204-byte largest
fact. The three runs release all transient work reservations. Their remaining
durable pending-projection charges are respectively 10,000, one and zero records;
those charges correctly protect future projection work and are distinct from a
leaked transient reservation. Repeat's final predecessor-edge proof remains a
separate required capture.

## 7. Environmental scope

The qualification is for finite offline execution on the tested local Linux
environment with one cooperating SQLite writer. Process interruption tests do
not establish storage-hardware power-loss guarantees. Memory retention remains
session-local. External provider dependencies remain explicitly declared in
recovery packages. Live publisher access, notebook environments and application
surfaces require their own qualification; this record makes no such claim.

The historical 35-issue forms input set and 197-publication DBF workload are
unavailable in this workspace. Their qualification remains explicitly outside
the available real-fixture scope. The other listed historical sizes require
their actual input sets before a corresponding real-workload claim is made.
Synthetic scaling fixtures establish bounded architecture and exact scientific
preservation for their stated inputs; they do not establish those historical
notebooks' full workload service levels. Available domain fixtures, including
the literal FNS and Minfin multi-issue restart routes, have their own executed
evidence and are not used to relabel an unavailable fixture as completed.


The SORS CLI's synthetic source bundle is deliberately incomplete for the full
publisher-admission contract. Its observed `sors.source_validation_failed` is an
expected refusal scope, not a successful end-to-end publication route. The
separate successful standard strict kernel and crosswalk/product checks establish
their precise numerical entrances and outputs. No admission rule is relaxed to
turn that incomplete bundle into a claimed full-source pass.
