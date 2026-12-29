# Core 0.30: Functional Core qualification

This revision gives each runtime mechanism one functional owner while retaining
the existing action vocabulary, domain methods and scientific contracts. The
comparison baseline is `164dc3a471e99655c299970f8f4243b48ce69ce5` (0.29.0).
Implementation checkpoints `fb447b13ab84d5c44a60288ebdc1431a31435091` and
`4dd6c7b0ea39c0c3eec2506b1e593691976d57b6` and
`db935f3f2cf8d85e3296653943ebda0eb6873455` are intermediate captures.
The runtime capture checkpoint is
`d47a6472f3432de45003e1ed4f7d8fcb1ad3eeaf`. The final full-suite checkpoint is
`b4f9f566442d4dbec911696fe7bd84811a50dbfd`: only deterministic scheduling test
fixtures changed between them. The two checkpoints have identical runtime source
and qualification scripts. The [capture-basis verification](core-0-30-evidence/capture-basis.json)
also identifies the later benchmark-only acquisition barrier correction and
the paired recapture of that one workload; the qualified runtime stays unchanged.

These checkpoint IDs identify the original local captures. The
[publication basis](core-0-30-evidence/publication-basis.json) maps all six
checkpoints to published equivalents with the exact same full Git trees,
including source, tests, scripts and evidence. The publication API generates
new commit identities; the reports retain their original capture IDs, source
trees and build identities. Preserved
[raw commit records](core-0-30-evidence/original-commit-records.json) allow the
original IDs to be reconstructed after fetching the equivalent published trees.

**Qualification status: passed for the recorded local Functional Core scope.**
All 28 Wave II criteria, 49 retained Wave I criteria and 14 representative route
groups pass the executed traceability reconciliation. The full regression passes
2,499 tests with seven explicit real-data skips. The 50-case performance
comparison records two accepted contract-verification costs and the limited
sample basis of the actual 10,000-item execution. A source edit
after a capture requires the affected gate again. Historical
[0.29 qualification](core-0-29-qualification.md) remains a separate result.

## 1. Independent functional ownership

| Mechanism | Current owner and responsibility |
| --- | --- |
| Composition and lifecycle | `core.execution.service.ExecutionService` creates the bounded owner set and starts one coordinator. Public methods delegate to the appropriate owner. |
| Coordination | `core.execution.coordinator` owns admitted run/task transitions, cancellation, terminal publication and failure drain. It consumes independent admission, scheduling, runner, graph, acceptance, value and effect owners. |
| Admission and scheduling | `core.execution.admission` binds the exact selected catalog, providers, constraints and plan resources. `core.execution.scheduling` owns the sole core worker pool, resource claims and fairness tickets. |
| Values and acceptance | `core.execution.values` owns physical values, generations and reuse. `core.execution.acceptance` owns logical accepted uses, per-input provenance, scopes and mandatory output commitments. |
| Materials | `core.materials` owns readable carrier access, verified references, acquisition, attribution and representations. `core.storage.streams` owns provider-neutral byte reading and exact byte scans. |
| Effects | `core.effects` owns one receipt contract, one bounded authority cache, durable claims, settlement, evidence admission and reconciliation. Provider mutation belongs to the exact live occurrence. |
| Processing and publication | `core.processing` owns processing decisions and availability assessment. `core.publication` owns retained artifacts and release publication. Material maintenance owns coordinated generic file changes. |
| Diagnostics and facts | `core.observability` owns typed normalization/registration, mandatory fact append, optional observers and durable source-state projection. |
| Runtime and recovery | `core.runtime.profiles` owns durable operating resources and its one service. `core.recovery` owns checkpoint orchestration, dependency verification, export and fenced restore. SDK `LocalProfile` composes this owner with the ordinary `StrategyBox` facade. |
| Pure data mechanisms | `shared.data` owns exact isolation, dataset derivation/calculation and time-series operations. `shared.errors.failures` holds failure values without importing execution. |

Command modules are invocation adapters. Domain methods retain source-specific
interpretation, formulas, selection and scientific evidence. A command receives
copied invocation identity, resource accounting and scoped callable ports;
mutable service/run/task objects are absent from its context. Result handles
retain future/cancellation/snapshot capabilities, and result values retain one
release capability.

The architecture checker resolves absolute, relative and function-local imports,
literal dynamic imports and aliases. It retains exact module cycles, context
accesses, declared/assigned state fields and mutation inspection sites. It rejects
retired modules, cross-command helpers, lower-owner dependencies on command or
execution implementations, core dependencies on SDK/domains, broad context
access, and concrete action-ID branches in the universal executor. Event metadata
may still carry the factual action ID. Dynamic Python remains outside a claim of
complete static isolation.

The [qualification tooling](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/qualification_wave_ii.py),
[symbol/state migration verifier](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/qualification_wave_ii_migration.py)
and [contract comparator](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/qualification_wave_ii_contracts.py)
retain the full inspected evidence rather than substituting directory names for
proof that the mechanisms moved.

| Source inventory | Baseline 0.29 | Qualified 0.30 |
| --- | ---: | ---: |
| Python modules | 830 | 907 |
| AST function/class definitions | 3,015 | 3,312 |
| Target-rule boundary findings | 377 | 0 |
| Consumer imports of retired owners | 47 | 0 |
| Exact module strongly connected components | 9 | 5 |

The five retained module cycles remain within their existing storage, domain
or shared owner. No cycle crosses the qualified core functional owners. The
[baseline inventory](core-0-30-evidence/inventory-baseline.json) and
[current inventory](core-0-30-evidence/inventory-current.json) preserve complete
import edges, local/dynamic import sites, context accesses, state writes and
cycle members in their compressed companions.

## 2. Preserved vocabulary and explicit changes

| Contract surface | Baseline and qualified comparison |
| --- | --- |
| Standard actions | 105: 68 commands, 32 operations, three scenarios and two cascades. |
| Composite plans | All 37 composite action IDs have concrete fixtures among the 53 baseline requests. Both implementations prepare all 53; new plan fields remain visible in the comparison. |
| Domains and targets | Five domains, 89 series, 20 calculations and 12 products. Publication feeds remain explicit domain records. |
| Domain command bindings | All 1,012 exact CommandSpec contracts are preserved. |
| Executable locators | All 168 baseline executable locators resolve; command adapters keep their authored entry points while functional implementations move. |
| Portable values | All 105 neutral type contracts are preserved. The installed qualification also exercises 24 admitted domain classes and explicit extension-admission refusals. |
| Function/class ownership | All 3,014 distinct baseline function/class locators have a target or a reviewed removal. The 3,203 assigned/declared state-field rows have separate owner dispositions. |
| Errors | The original 2,080 codes remain. Four explicit material-policy failures and one durable output-authority failure extend the catalog. Owner/prose updates remain visible; category, severity, retry, disclosure and context fields are compared separately. |

Every action now carries a finite `LogicalOutputPolicy`; every bound command
seals that policy and whether its method was selected from the trusted domain
catalog. The executor consumes the admitted declaration. Acquisition, carrier
attribution and validation authority therefore work for supported renamed or
custom declarations without introducing a concrete action-name branch.

Scoped provider, effect and HTTP failure profiles follow the capabilities
actually declared by the command. Existing input/source metadata limits belong
to the shared acceptance lifecycle. Real SDK overflow cases establish the
primary budget diagnosis, absence of a spurious `diagnostic.contract_violation`,
empty unsuccessful outputs, no accepted fact, released owned bytes and a
successful following call in the same session.

Material-binding policies select the finite retained/staged reader error
profiles from the declared input carrier types. Buffered-only inputs receive
neither profile. Validation authority selects its existing certificate-binding
refusal independently of the command name. The actual SDK carrier tests retain
the exact primary storage refusal, including completed and in-flight reuse
attempts with an unconfirmed or altered retained reference.

`command.notification.reconcile` now declares the existing
`notification.deliver` effect kind so that receipt observation passes scoped
effect admission. This grants reconciliation under the declared contract; it
does not add a resend.

The complete reviewed moves are retained in
[symbol mappings](core-0-30-evidence/reviewed-migrations.json) and
[state mappings](core-0-30-evidence/reviewed-state-migrations.json).
Static error references are inspection evidence. They do not count as executed
negative cases; the final traceability report links the actual JUnit node IDs
and independent gate reports.

## 3. Logical use and durable authority

Equal physical content can serve several logical consumers while each accepted
use keeps its own source coordinate, producer, qualification and output role.
The acceptance registry is keyed by accepted-use identity. Content and origin
indexes support lookup; equal bytes do not overwrite a different qualification.
An explicit input reference selects the producing use that established its
authority. An ambiguous detached value cannot choose among several equal
payloads with different producing occurrences.

Literal control scalars, including numeric and temporal scalar families, do
not acquire provenance from an unrelated equal accepted value. This keeps
ordinary repeated controls reusable after the first result closes. An explicit
`ValueRef` still selects the producing use even when its output is scalar.
Typed material and scientific values retain their qualified detached lookup
inside ordinary containers; scalar siblings contribute no incidental authority.

Reusable semantic work includes the accepted input qualification basis in its
key. The keyed command context exposes the same occurrence-independent
qualification view; repeated equivalent uses do not create a different basis.
A mutable ambient `source_state` provider causes semantic work to bypass
completed/shared reuse because this profile has no immutable global read
revision. Material-binding work and sole-input acquisition can still share
their source-neutral physical computation. Deterministic handlers keep run and
occurrence IDs out of result data. A physical material key also preserves the
exact access descriptor: equal bytes do not bypass a staged session or a
retained reference's provider, scope, location and confirmed receipt.

A committed output container keeps bounded component-to-use links for its
provenance-bearing members. A selected member or subtree receives only its own
source uses; its parent's typed validation authority does not promote that
member. Component inspection has a 10,000-distinct-node bound for one
provenance-bearing output and a 100,000-link aggregate bound. Links follow the
parent's pin and eviction lifetime. Scientific dataclass payloads remain opaque
to this component walk, and existing sealed descriptors provide identities
without reading or hashing material bytes again.

Output acceptance prepares a private candidate, appends its mandatory fact, and
publishes that candidate to the in-process authority registry only after append
succeeds. Each output fact is an independent durable commitment. If a later
output append fails or cancellation intervenes, the unsuccessful logical result
does not expose the interrupted candidate as an ordinary successful output.
Explicitly declared diagnostic reports may remain available under their
separate outcome/report contract; they confer no successful source authority.
The current private candidate remains unavailable. Earlier
committed outputs remain qualified history and may be used by a fresh source
projection. The change does not invent group rollback or a journal transaction
marker.

New accepted-value facts eligible for source-state projection carry
`accepted_value_id`, `value_identity`, `output_authority_epoch=1`,
`producer_authority` and `producer_action_id`. Structural output facts have
their own payload and do not claim this accepted-value authority. Fresh replay consumes the committed producer authority;
it does not reinterpret a renamed handler through the currently installed
catalog. Facts with all three producer-authority fields absent
(`output_authority_epoch`, `producer_authority`, `producer_action_id`) use the
frozen pre-epoch interpretation. Those historical accepted-value facts already
carry `accepted_value_id` and `value_identity`. An incomplete or unsupported authority payload fails before the
source-state checkpoint or journal acknowledgement advances.

Effects retain their durable uncertainty. A lost external acknowledgement can
leave an unknown receipt; another logical consumer does not receive a fresh
mutation grant. Confirmed durable receipts survive subsequent journal failure.
Reconciliation, intent refinement, mutable provider methods and writer lifetime
are qualified against the exact occurrence and admitted intent. Within the
scoped adapter contract, resource locks cover deferred factory/entry, staged
writes, commit and finalization. Bounded complete-call reservations drain replay
preparation and acknowledgement before receipt settlement. Conditional
move/remove fallbacks retain the matching live guard until the physical call
returns. Event-driven tests cover helper threads blocked at these boundaries.
A short cache publication lock keeps independent coordinator snapshots and
cancellation separate from slow durable ledger I/O.

## 4. Executed evidence and scope

The independently repeated baseline passes **2,288 tests with seven explicit
real-data skips**. Its [JUnit evidence](core-0-30-evidence/pytest-baseline.xml)
retains the actual node IDs. The 989.85-second elapsed time includes concurrent
development probes and is functional verification, not a throughput benchmark.

The final full collection passes **2,499 tests with the same seven explicit
skips** at the test checkpoint above. The
[current JUnit](core-0-30-evidence/pytest-current.xml) and
[full-suite record](core-0-30-evidence/full-suite.json) retain the executed cases,
source binding and exact skip reasons. The ten recorded warnings and
539.05-second full-run time belong to this functional gate; the run overlapped
the heavy map qualification.

The [final traceability report](core-0-30-evidence/traceability.json) records
**28/28 Wave II criteria, 49/49 retained Wave I criteria and 14/14 representative
route groups passed**, with zero blocked or failed criteria. It binds the
actual current JUnit cases to the independent gates. Missing cases, failed cases
and missing independent gates remain blocking in the
[traceability tool](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/qualification_wave_ii_traceability.py).
Unavailable real-data cases remain explicit skips.

| Independent gate | Recorded result at the frozen checkpoint |
| --- | --- |
| [Architecture and runtime inventory](core-0-30-evidence/inventory-current.json) | Passed: zero boundary violations, retired consumer imports and runtime contract violations. |
| [Symbol/state migration](core-0-30-evidence/migration.json) | Passed: 3,014 symbol dispositions and 3,203 state-field dispositions; zero unresolved rows. |
| [Published contracts](core-0-30-evidence/contracts.json) | Passed: complete action, domain, binding, error, locator and portable-type comparison. |
| [Prepared requests](core-0-30-evidence/prepared-plans.json) | Passed: all 53 requests and 37 composites prepare; every added policy/qualification field remains visible. |
| [Full plan metadata](core-0-30-evidence/plan-metadata-review.json) | Passed: 1,118 passport and diagnostic-contract records reviewed; zero unexplained changes. |
| [Installed distribution](core-0-30-evidence/release.json) and [sdist installation](core-0-30-evidence/sdist-installation.json) | Passed: source, wheel, ZIP and actual isolated installation from the source archive; exact resources, all executable locators, portable-value and carrier matrices. |
| [Bounded rich-state failures](core-0-30-evidence/limits-current.json) | Passed: the ordinary projection and both quota/rollback cases retain their expected outcomes. |
| [Actual cross-revision cutover](core-0-30-evidence/cutover.json) | Passed: 15 checks through a separately created baseline profile and the frozen current implementation. |
| [Full local suite](core-0-30-evidence/full-suite.json) | Passed: 2,499 tests, seven explicit real-data skips and ten warnings. |
| [Performance comparison](core-0-30-evidence/performance-comparison.json) | Passed: 50 cases, 49 repeated timing/allocation pairs, one explicitly limited actual 10,000-item pair; two reviewed median increases and zero unexplained regressions. |
| [Current documentation](core-0-30-evidence/documentation.json) | Passed: current ownership and scope review, exact measurement tables, resolved local links/anchors and SHA-256 evidence. |

Installed qualification resolves every executable locator and runs real SDK
routes outside the checkout. It exercises exact portable-value round trips,
domain extension admission, all 18 format/carrier combinations, persistent
profile reuse and recovery fencing. The release driver checks source, wheel and
ZIP build identity, complete archive members/resources, metadata imports and
reference manifests. It selects the current checkout explicitly even when the
interpreter owns an editable comparison baseline.
An additional check builds the source archive from the exact runtime commit,
installs it in a temporary destination, and repeats the installed smoke outside
the checkout with the same build identity.

Fixtures qualify the existing CBR escrow, corporate/APK, reporting-form and
bounded SORS mechanisms; FNS legal-entity/SME interpretation; Minfin budget/fund
period and exact-value semantics; Rosstat reviewed KEP2/population/industry
boundaries; and Frank RG supplied-file selection/maintenance. Offline excerpts
and synthetic witnesses do not establish full live historical coverage or new
parser support. Form 102 still requires an explicitly qualified flow period.

## 5. Repeated measurements and remaining storage limits

The [performance comparison](core-0-30-evidence/performance-comparison.json)
passes all **50 cases with zero unexplained regressions**. Forty-nine cases have
one warmup, five timing samples and a separate allocation repetition on each
revision. The actual 10,000-item map has one completed execution per revision
under concurrent load; its timing is a descriptive observation with a separate
qualified limit.

The [fixed runtime driver](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/benchmark_wave_ii.py) exercises actual
command/chain/map execution, four-MiB carriers, shared acquisition/decode, 15,000
observations, independent DBF conversions, durable effect reservations and
cancellation, slow observers, recovery and overlay lifetime. The
[format driver](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/benchmark_wave_ii_formats.py) adds four complete
DBF-to-CSV-to-ZIP pipelines under one and four worker/resource slots. It verifies
all CSV bytes, 59 deleted-record ordinals and the names/content digests of the
three archive members. Both revision pairs produce the same complete archive
SHA-256, with four CSV commands and four ZIP commands per sample. Four admitted
slots establish concurrency; these small Python fixtures do not promise parallel
CPU speedup.

The [metadata/identity driver](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/benchmark_wave_i_closure.py)
repeats all 28 preserved fixtures, including 10,000-item preparation,
verification and preflight. Those cases start no action handler or execution
session; actual map execution is measured separately.

### 5.1. All repeated cases

The ordinary baseline and current captures run sequentially after the heavy
qualification processes have exited, with one interpreter, fixed fixtures and
matching finite admission settings. Tracemalloc is absent from timed samples;
its peak is measured in one separate repetition. Process RSS remains a
cumulative process high-water observation. The
[recorded environment](core-0-30-evidence/environment.json) and the complete
comparison retain dependency versions, source/build identities, every sample,
exact outcome checks and owned-resource counts. Values in the following tables
are rounded for display; percentages use the original unrounded measurements.

The 19 runtime and two format cases compare as follows:

| Case | Baseline median, ms | Current median, ms | Median change | Peak traced bytes change |
| --- | ---: | ---: | ---: | ---: |
| `PERF01_chain` | 13.062 | 14.050 | +7.56% | +6.00% |
| `PERF01_direct_fresh_catalog` | 57.374 | 57.059 | -0.55% | +0.23% |
| `PERF01_direct_selected_catalog` | 7.477 | 7.436 | -0.55% | +5.08% |
| `PERF02_map_1` | 22.202 | 22.714 | +2.31% | +4.23% |
| `PERF02_map_1000` | 22,301.370 | 4,908.051 | -77.99% | -1.93% |
| `PERF03_material_ram` | 1,621.790 | 1,584.275 | -2.31% | +1.57% |
| `PERF03_material_retained` | 1,726.242 | 1,679.163 | -2.73% | +1.57% |
| `PERF03_material_staged` | 1,692.958 | 1,525.987 | -9.86% | +1.57% |
| `PERF04_shared_acquisition` | 57.343 | 61.876 | +7.91% | +0.74% |
| `PERF04_shared_decode` | 92.143 | 80.445 | -12.70% | +0.24% |
| `PERF05_large_acceptance` | 3,737.730 | 3,706.921 | -0.82% | +0.09% |
| `PERF06_dbf_parallel` | 709.572 | 739.830 | +4.26% | +0.55% |
| `PERF06_dbf_serial` | 614.559 | 636.476 | +3.57% | +0.55% |
| `PERF07_concurrency_cancellation` | 21.103 | 20.734 | -1.75% | +7.18% |
| `PERF07_effect_reservations` | 59.048 | 57.602 | -2.45% | -0.32% |
| `PERF08_diagnostics_1000` | 754.789 | 831.017 | +10.10% | -0.50% |
| `PERF08_diagnostics_10000` | 7,791.797 | 7,796.496 | +0.06% | +0.00% |
| `PERF09_recovery` | 97.271 | 99.883 | +2.68% | +0.40% |
| `PERF10_overlay_lifetimes` | 1,553.535 | 1,685.812 | +8.51% | +1.18% |
| `PERF06_dbf_csv_zip_parallel` | 267.165 | 263.078 | -1.53% | -2.07% |
| `PERF06_dbf_csv_zip_serial` | 245.939 | 250.127 | +1.70% | -4.69% |

The repeated 1,000-item map falls from **22.301370 to 4.908051 seconds**
(77.99% lower median) while retaining the exact workload and bounded window.
The implementation removes repeated scans of completed tasks and captured
expansion values and pins newly captured values incrementally. The measured
outcome keeps the original physical-call and owned-identity counts and releases
all owned values after result closure.

The 28 preserved metadata and identity cases compare as follows:

| Case | Baseline median, ms | Current median, ms | Median change | Peak traced bytes change |
| --- | ---: | ---: | ---: | ---: |
| `action_description_page` | 3.085 | 2.840 | -7.92% | +2.83% |
| `bounded_diagnostics_1000` | 11.189 | 11.610 | +3.76% | +0.00% |
| `bounded_diagnostics_10000` | 117.622 | 108.024 | -8.16% | +0.00% |
| `bounded_preflight_dense1000` | 1,125.172 | 1,088.860 | -3.23% | +5.48% |
| `dataframe_identity_3000` | 13.333 | 13.559 | +1.70% | +0.02% |
| `dataset_identity_3000` | 72.425 | 68.980 | -4.76% | +0.00% |
| `error_lookup_1000` | 0.094 | 0.094 | +0.47% | +0.00% |
| `fixture_catalog_assembly` | 30.036 | 29.460 | -1.92% | +0.85% |
| `material_identity_4mib` | 8.888 | 8.684 | -2.29% | +0.00% |
| `plan_page_dense1000` | 563.588 | 674.799 | +19.73% | +5.48% |
| `plan_page_map10000` | 9.540 | 9.900 | +3.77% | +0.17% |
| `preflight_dense1000` | 1,098.065 | 1,126.937 | +2.63% | +5.48% |
| `preflight_map10000` | 55.654 | 57.295 | +2.95% | +0.17% |
| `prepare_chain` | 1.615 | 1.738 | +7.64% | +2.46% |
| `prepare_direct` | 0.730 | 0.759 | +3.99% | +3.19% |
| `prepare_map1` | 1.206 | 1.230 | +2.00% | +2.97% |
| `prepare_map1000` | 5.049 | 5.225 | +3.49% | -0.03% |
| `prepare_map10000` | 46.329 | 43.085 | -7.00% | -0.00% |
| `processing_identity_3000` | 96.428 | 90.986 | -5.64% | +0.00% |
| `scope_diagnostic_identity_chain` | 0.014 | 0.014 | -0.28% | +0.00% |
| `scope_fingerprint_chain` | 0.069 | 0.071 | +2.68% | +0.00% |
| `standard_catalog_assembly` | 394.939 | 373.093 | -5.53% | +0.51% |
| `temporary_overlay_lifecycle_40` | 2,446.703 | 2,389.333 | -2.34% | +1.00% |
| `verify_chain` | 0.999 | 1.077 | +7.89% | +3.95% |
| `verify_direct` | 0.501 | 0.449 | -10.39% | +4.63% |
| `verify_map1` | 0.664 | 0.769 | +15.92% | +4.09% |
| `verify_map1000` | 1.520 | 1.508 | -0.75% | +0.65% |
| `verify_map10000` | 8.845 | 8.648 | -2.23% | +0.17% |

The [replacement manifest](core-0-30-evidence/benchmark-row-replacement.json)
keeps the original `PERF04_shared_acquisition` failure visible. The initial
fixture released the held provider after four submissions, before all followers
necessarily joined. Fetch permits live sharing and disables completed reuse;
a second physical fetch after that early release was therefore legitimate.
The corrected fixture waits for three committed `work.joined` facts before
releasing the held response. Both revisions were recaptured with this same
barrier, yielding one provider call and four logical results. The derived runtime
reports replace only that case; the other 18 case values remain identical to
the original captures. Runtime code and resource limits stayed unchanged.

### 5.2. Two measured verification costs are explicitly accepted

The 15% review threshold applies to median time and peak Python allocation.
It triggers investigation rather than defining a universal performance SLA.
Two median increases cross the threshold; no peak-allocation increase does.
The [performance review](core-0-30-evidence/performance-review.json) retains their
absolute costs, ranges, exact contract changes and accepted dispositions.

For `plan_page_dense1000`, the median rises from **563.588 to 674.799 ms**:
**+111.211 ms, +19.73%**. Describing a ten-item page still verifies all 1,000
commands and 1,001 scopes before slicing the result. The new path checks policy
type, declared ports and qualified-method status and fingerprints the sealed
policy fields. The page grows by exactly **2,280 bytes, or 10 × 228 bytes**.
That establishes the page-size increase; it does not isolate the whole latency
increase. The five-sample ranges overlap (533.136–718.381 ms versus
585.416–715.397 ms), and the measured median cost remains explicit. Peak traced
allocation rises 5.48%.

For `verify_map1`, the median rises from **0.663529 to 0.769163 ms**:
**+105.634 microseconds, +15.92%**. The new policy, port and qualification checks
and sealed fields occur on this path. Its five-sample ranges do not overlap
(0.656438–0.682928 ms versus 0.697996–0.861641 ms). Larger verification fixtures
do not slow monotonically, so the review assigns no exact causal share to each
new field. Peak traced allocation rises 4.09%. This fixture performs contract
verification without provider I/O or action execution.

Changed exact bytes, unexpected additional physical work, missing or failed
workloads, additional owned identity traversals and live owned values after
result closure remain blocking conditions. The two accepted metadata costs do
not waive those checks.

### 5.3. Returned allocation is distinct from owned-value lifetime

The original single allocation repetitions retain the following traced bytes
at operation return:

| Carrier case | Baseline bytes at return | Current bytes at return | Baseline peak bytes | Current peak bytes |
| --- | ---: | ---: | ---: | ---: |
| `PERF03_material_ram` | 884,803 | 5,600,853 | 48,253,905 | 49,013,515 |
| `PERF03_material_staged` | 884,693 | 1,407,124 | 48,253,994 | 49,013,338 |

Both peak changes are about +1.57%. The much larger returned-current differences
remain published rather than being substituted by another allocation sample.
A separate, allocation-only
[baseline diagnostic](core-0-30-evidence/retained-allocation-baseline.json) and
[current diagnostic](core-0-30-evidence/retained-allocation-current.json) repeat
these two cases once and record values before and after explicit collection:

| Carrier case | Baseline before GC, bytes | Current before GC, bytes | Baseline after GC, bytes | Current after GC, bytes |
| --- | ---: | ---: | ---: | ---: |
| RAM | 5,364,799 | 831,240 | 4,795,796 | 241,669 |
| Staged | 896,050 | 1,412,934 | 360,575 | 359,295 |

The RAM increase does not reproduce in that diagnostic; its direction reverses
both before and after collection. Staged post-collection levels are nearly
equal. The original and diagnostic cases all report zero live library-owned
values, owners, resident bytes and working bytes after result closure. Those
counters establish release of the measured owned state. The single allocation
diagnostics do not establish a universal leak bound or attribute the original
variation solely to garbage collection.

### 5.4. Actual 10,000-item execution uses an explicit finite envelope

The heavy actual map needs an explicit admission envelope. Admission accumulates
six enclosing/template nodes and three nodes for each concrete instance
(plan, scope and command): **30,006 nodes**. Both the default 10,000-node
allowance and an initial 20,001-node allowance are insufficient. The latter
attempt stopped with `admission.plan_nodes` after 1,185.26 seconds; an earlier
run exceeded the default 64 MiB plan-byte allowance. A subsequent 40,000-node
run reached final output publication and stopped after 2,496.50 seconds under
the default one-MiB journal-record allowance. These refusals remain finite-envelope
observations, separate from completed execution evidence.

The [admission-budget probe](core-0-30-evidence/map10000-admission-budget.json)
records 21 concrete instance footprints and a conservative longest-ID bound of
112,796,352 bytes, including the full enclosing plan. The final fixed workload
selects **40,000 nodes, 256 MiB per plan and 512 MiB aggregate plan bytes**, with
a map window of four. The final aggregate fact occupies 1,358,467 serialized
bytes; the [journal-budget probe](core-0-30-evidence/map10000-journal-budget.json)
derives that exact record from a real map fact and appends and reads it under
a selected four-MiB record cap. The benchmark retains 150,000 records and a
512-MiB total journal bound. These workload settings preserve the ordinary
operating defaults and rich Source State refusal probe. The
[envelope review](core-0-30-evidence/map10000-envelope-review.json) records all
selected settings and earlier failure captures.

| Actual execution observation | Baseline | Current |
| --- | ---: | ---: |
| Completed elapsed time, seconds | 2,674.576314 | 336.644135 |
| Timing samples | 1 | 1 |
| Physical command calls | 10,000 | 10,000 |
| Journal facts | 50,006 | 50,006 |
| Owned exact identity passes | 10,008 | 10,008 |
| Process high-water RSS, KiB | 204,024 | 216,608 |
| Live values / owners / resident bytes / working bytes after close | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |

The [baseline execution](core-0-30-evidence/performance-map10000-baseline.json)
and [current execution](core-0-30-evidence/performance-map10000-current.json)
overlap the full regression and each other. Their elapsed and RSS values
establish observed completion under those conditions, without supporting a
controlled repeated speedup estimate. This case has no warmup or tracemalloc
repetition. The repeated 1,000-item execution and 10,000-item preparation and
verification fixtures supply the repeated timing/allocation evidence. A compact
prepared template does not establish constant execution state.

### 5.5. Rich Source State remains a Wave III operating limit

The [baseline stress capture](core-0-30-evidence/limits-baseline.json) uses 15,000
observations and finite source-use sets. Fifty uses produce 50 rich source-state
records occupying 1,022,490 logical bytes. A 4 KiB per-record source-state limit
refuses a 20,449-byte record with `source_state.capacity_exhausted`; the
transaction rolls back to zero records and checkpoint zero. With 4,000 uses, the
accepted fact requires 1,544,819 bytes and exceeds the 1 MiB journal record
limit. The result reports `journal.record_limit` through
`journal.publication_failed` and publishes no accepted output.

The [current stress capture](core-0-30-evidence/limits-current.json) preserves
the same 50 records and 1,022,490 logical bytes in the successful projection,
and the same zero-record/checkpoint rollback under the 4 KiB limit. Its
4,000-use accepted fact is 1,544,931 bytes: the explicit producer-authority
payload adds 112 bytes to this record. The one-MiB refusal retains both the
typed primary cause and `journal.publication_failed`, with no accepted output.
Moving the owners does not normalize rich records or remove repeated source
metadata. Large accepted facts and duplicated source-state content remain
an explicit **P0 operating debt for Wave III**. The fixture does not reproduce a particular
historical notebook failure without its original journal, database and inputs.

## 6. Actual format and profile cutover

| Surface | 0.29 → 0.30 decision |
| --- | --- |
| Prepared plan schema | Epoch 1 → 2 for sealed logical-output policy and method qualification. The identity algorithm remains `stratbox.plan.sha256/1`. Prepare requests again under the exact selected build/catalog; obsolete plans fail admission. |
| Generic portable values | `stratbox.value/2` retained with exact type/field contracts. |
| SORS portable values | `stratbox.sors.value/2` retained with exact scientific representation. |
| Directory and SQLite ownership | `stratbox.storage/1`, owner epoch 1 and SQLite `user_version=1` retained. Current-format durable state may reopen; incompatible or foreign ownership still fails closed. |
| Effect checkpoints | `stratbox.effects.checkpoint.v2` retained. Unknown claim/revision and namespace fences remain authoritative. |
| Recovery packages | `stratbox.recovery.v2` retained with complete dependencies and owner verification. |
| Journal accepted-output payload | Journal envelope retained; new producer-authority payload explicitly uses epoch 1. Historical facts without authority fields follow their frozen interpretation. Malformed new payloads are refused. |

The [cross-revision capture](core-0-30-evidence/cutover.json) creates a real
0.29 profile in one process and reopens it with 0.30 in another. Its 15 checks
preserve 67 exact artifact bytes, a confirmed receipt, the original unresolved
claim/revision/status, committed source authority and four historical accepted
facts. It exports, verifies and restores recovery state, then verifies both the
restored namespace fence and the closed original writer namespace. The
[reproduction procedure](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/scripts/qualification_fixtures/wave_ii/README.md)
uses a fresh temporary profile and publishes no host-specific fixture paths.

An internal Python move does not require destroying a current-format profile.
Original publication bytes, products, explicit exported values, unresolved
receipts and their journals remain evidence. Rebuild prepared plans/caches under
the current selected basis. Preserve the prior build/profile while uncertainty
is reconciled, and never turn an unknown external outcome into permission to
repeat a mutation.

## 7. Qualification limits

Seven opt-in real SORS cases require external workbook/performance selection:
the 1 July 2026 multiscope fixture, June and July snapshots, full structural
workbook pass, 100-target and 1,000-target budgets, and crosswalk feasibility.
Their missing prerequisites remain explicit skips in the current JUnit result.

The measured scope is a local Linux/Python package with the recorded optional
dependencies and fixed offline fixtures. Full Colab workloads, live publisher
coverage, desktop/mobile surfaces, historical calendars, automatic form-102 YTD
inference and the normalized Wave III storage model are separate qualifications.
No remote workflow is part of this release check.

### Explicit later-wave handoff

| Wave | Foundation delivered by the Functional Core | Remaining work |
| --- | --- | --- |
| III — State & Evidence | Separate acceptance, fact-publication, journal, projection, storage and recovery owners. | Normalize Source State around one result record and its source links; compact journal facts; qualify durable evidence, retention and reference lifetime. Group commit requires its own proven protocol. The measured rich-state journal/storage limits remain P0 work. |
| IV — Data Lifecycle | Materials and Processing owners, distinct qualified outputs and source evidence. | Historical calendars, form-102 YTD semantics, independently expected composition, applicability and comparability, impact, currentness and invalidation. |
| V — Product Lifecycle | Publication and Effects owners with separate retained and published outcomes. | Product editions, correction and withdrawal, the complete release lifecycle, delivery and recipient state. Product correction remains distinct from operational recovery. |
| VI — Operational Qualification | One core executor, bounded operating profiles, diagnostics, metrics and exact owner interfaces. | Complete real Colab/Jupyter workloads, notebook operating profiles, concurrent historical issue submission and explicit load targets. |
| VII — Integration | Neutral SDK and machine-readable contracts. | Desktop/mobile/host, MCP, platform observability adapters and automation integration with explicit access boundaries. |

This table is a handoff of the remaining scope. It adds no implementation or
automatic transition into a subsequent wave. Later work keeps infrastructure
algorithms in their functional owners and does not move them back into the
coordinator.
