# Core 0.30: Functional Core qualification

This revision gives each runtime mechanism one functional owner while retaining
the existing action vocabulary, domain methods and scientific contracts. The
comparison baseline is `164dc3a471e99655c299970f8f4243b48ce69ce5` (0.29.0).
Implementation checkpoints `fb447b13ab84d5c44a60288ebdc1431a31435091` and
`4dd6c7b0ea39c0c3eec2506b1e593691976d57b6` and
`db935f3f2cf8d85e3296653943ebda0eb6873455` are intermediate captures.
The frozen executable checkpoint under final qualification is
`d47a6472f3432de45003e1ed4f7d8fcb1ad3eeaf`.

**Qualification status: final local gates are in progress.** The implementation
and evidence below distinguish completed captures from the remaining final
regression, installed-package and performance comparisons. A source edit after
a capture requires the affected gate again. Historical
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
| Processing and publication | `core.processing` owns processing-basis and availability assessment. `core.publication` owns retained artifacts and release publication. `core.maintenance` owns coordinated generic file changes. |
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

The [qualification tooling](../../scripts/qualification_wave_ii.py),
[symbol/state migration verifier](../../scripts/qualification_wave_ii_migration.py)
and [contract comparator](../../scripts/qualification_wave_ii_contracts.py)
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
has no outputs and the current private candidate remains unavailable. Earlier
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

The final report will reconcile all 28 Wave II criteria, all 49 retained Wave I
criteria and the 14 representative route groups with the current full JUnit
result. Missing cases, failed cases and missing independent gates remain
blocking in the [traceability tool](../../scripts/qualification_wave_ii_traceability.py).
Unavailable real-data cases remain explicit skips.

| Independent gate | Recorded result at the frozen checkpoint |
| --- | --- |
| [Architecture and runtime inventory](core-0-30-evidence/inventory-current.json) | Passed: zero boundary violations, retired consumer imports and runtime contract violations. |
| [Symbol/state migration](core-0-30-evidence/migration.json) | Passed: 3,014 symbol dispositions and 3,203 state-field dispositions; zero unresolved rows. |
| [Published contracts](core-0-30-evidence/contracts.json) | Passed: complete action, domain, binding, error, locator and portable-type comparison. |
| [Prepared requests](core-0-30-evidence/prepared-plans.json) | Passed: all 53 requests and 37 composites prepare; every added policy/qualification field remains visible. |
| [Full plan metadata](core-0-30-evidence/plan-metadata-review.json) | Passed: 1,118 passport and diagnostic-contract records reviewed; zero unexplained changes. |
| [Installed distribution](core-0-30-evidence/release.json) | Passed: source, wheel and ZIP identity; exact resources, all executable locators, portable-value and carrier matrices. |
| [Bounded rich-state failures](core-0-30-evidence/limits-current.json) | Passed: the ordinary projection and both quota/rollback cases retain their expected outcomes. |
| [Actual cross-revision cutover](core-0-30-evidence/cutover.json) | Passed: 15 checks through a separately created baseline profile and the frozen current implementation. |
| Full local suite | Final run in progress. |
| Repeated performance comparison | Final quiet-window measurements in progress. |

Installed qualification resolves every executable locator and runs real SDK
routes outside the checkout. It exercises exact portable-value round trips,
domain extension admission, all 18 format/carrier combinations, persistent
profile reuse and recovery fencing. The release driver checks source, wheel and
ZIP build identity, complete archive members/resources, metadata imports and
reference manifests. It selects the current checkout explicitly even when the
interpreter owns an editable comparison baseline.

Fixtures qualify the existing CBR escrow, corporate/APK, reporting-form and
bounded SORS mechanisms; FNS legal-entity/SME interpretation; Minfin budget/fund
period and exact-value semantics; Rosstat reviewed KEP2/population/industry
boundaries; and Frank RG supplied-file selection/maintenance. Offline excerpts
and synthetic witnesses do not establish full live historical coverage or new
parser support. Form 102 still requires an explicitly qualified flow period.

## 5. Repeated measurements and remaining storage limits

The [fixed runtime driver](../../scripts/benchmark_wave_ii.py) exercises actual
command/chain/map execution, four-MiB carriers, shared acquisition/decode, 15,000
observations, independent DBF conversions, durable effect reservations and cancellation, slow observers,
recovery and overlay lifetime. The
[format driver](../../scripts/benchmark_wave_ii_formats.py) adds four complete
DBF-to-CSV-to-ZIP pipelines under one and four worker/resource slots. It verifies
all CSV bytes, 59 deleted-record ordinals and the names/content digests of the
three archive members.

The preserved metadata/identity benchmark additionally repeats all 28 original
fixtures, including 10,000-item preparation, verification and preflight, with
unchanged fixed inputs. Actual execution remains a separate workload.

Ordinary cases use one warmup, five timed repetitions and a separate allocation
repetition. Tracemalloc is absent from timing samples. Process RSS is reported
as a separate cumulative high-water observation. The
[environment](core-0-30-evidence/environment.json),
[baseline runtime measurements](core-0-30-evidence/performance-baseline.json)
and [baseline format measurements](core-0-30-evidence/performance-formats-baseline.json)
retain exact source/build identity and every sample.

The 10,000-item actual map needs an explicit finite admission envelope.
Admission accumulates six enclosing/template nodes and three nodes for each
concrete instance (plan, scope and command): **30,006 nodes**. Both the default
10,000-node allowance and an initial 20,001-node allowance are insufficient.
The latter attempt stopped with `admission.plan_nodes` after 1,185.26 seconds;
an earlier run exceeded the default 64 MiB plan-byte allowance. A subsequent
40,000-node run reached final output publication and stopped after 2,496.50
seconds under the default one-MiB journal-record allowance. These refusals are
preserved as finite-envelope observations, not completed throughput.

The [admission-budget probe](core-0-30-evidence/map10000-admission-budget.json)
records 21 concrete instance footprints and a conservative longest-ID bound.
The bound is 112,796,352 bytes, including the full enclosing plan. The final
fixed workload selects **40,000 nodes, 256 MiB per plan and 512 MiB aggregate
plan bytes**, with a map window of four. The final aggregate fact for 10,000
members occupies 1,358,467 serialized bytes; the
[journal-budget probe](core-0-30-evidence/map10000-journal-budget.json) derives
that exact record from a real map fact and appends and reads it under a selected
four-MiB record cap. The benchmark retains 150,000 records and a 512-MiB total
journal bound. These workload-specific settings leave the ordinary operating
defaults and rich Source State refusal probe unchanged. The
[complete envelope review](core-0-30-evidence/map10000-envelope-review.json)
records the selected settings, bounded subsystems and failure-capture check.
Its heavy actual-execution sample
retains completion count, physical-call count, released owned state and process
RSS. It omits a warmup and tracemalloc repetition; the repeated 1,000-item
workload and separate 10,000-item preparation/verification cases remain the
stronger timing/allocation evidence. A compact prepared template does not
establish constant execution state.

The final comparison reviews every latency or Python-allocation increase above
15%, retaining the absolute difference, observed range and concrete disposition.
This threshold is an investigation trigger, not a universal performance SLA.
Unexpected extra physical calls, changed exact fixture bytes, failed workloads
or missing measurements remain blocking.

### Rich Source State remains a Wave III operating limit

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
[reproduction procedure](../../scripts/qualification_fixtures/wave_ii/README.md)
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
