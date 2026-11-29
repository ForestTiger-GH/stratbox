# Core 0.28: Actions and fundamental-contract qualification

Stratbox 0.28 implements Wave I across the existing core repository. The baseline
is core 0.27 at `29ba9aecba1a5a7e0328e6102fdfb86823cabecb`. The callable namespace
transition is recorded in `77fe4cb6`; the integrated implementation is recorded
in `db4b3c4b`; diagnostic fixes are recorded in `17eb5001`; exact compact
diagnostic identity is recorded in `6554a5fb97d6e32e4c6375dd5540b5d0eaa18339`.
These are the original local qualification revisions. The final full run and
optimized preparation measurements use this last frozen source revision.
The publication table below maps them to identical-content GitHub commits. The implementation preserves the existing single execution service
and adapts its callers to the new fundamental contracts.

Contents:

1. Implemented scope — the seven foundational workstreams.
2. Local qualification — behavioral, architectural and installed-package checks.
3. Exactness and failure evidence — important regression boundaries.
4. Measured cost — value identity and preparation comparisons.
5. Operating limits — format cutover and unqualified external environments.

## 1. Implemented scope

| Workstream | Implemented behavior |
| --- | --- |
| F01: baseline | Exact initial revision, five-domain/action/error/type inventories, full local test baseline and representative preparation/identity timings. |
| F02: Actions | `stratbox.actions`, action terminology and consumers throughout source, SDK, tests, scripts, examples and maintained current documentation. Retired callable paths have no aliases. |
| F03: shared contracts | Focused semantic owners, explicit portable type registry, `stratbox.value/2`, streaming exact identity, bounded material semantics, scientific dtype/precision preservation and SORS continuation schema cutover. |
| F04: typed errors | Shared/domain error catalogs, owned/transitive/system refs, bounded typed diagnostic occurrences, safe context/causes, exact HTTP and quota facts, journal failure preservation and typed machine reporting. |
| F05: individual actions | 105 individual definitions, explicit manifests, typed caller parameters, source/carrier policies, stage metadata and local recipe ownership. |
| F06: coherent assembly | Immutable actions/domains/errors snapshots, reference/cycle/port validation, derived effect/provider/error/resource envelopes, bounded recipes and a compiler independent of standard action IDs. |
| F07: intent and admission | Strict requests, normalized goals, sealed final plans, actual runtime bindings, root/instance/effect admission, coherent SDK snapshots and bounded explicit discovery/preflight descriptions. |

The action inventory remains 68 commands, 32 operations, three scenarios and two
cascades. The five domain owners remain CBR, FNS, Frank RG, Minfin and Rosstat.
The selected error snapshot contains 1,897 definitions: 1,200 common and 697
domain definitions. These counts describe declared metadata, not independently
certified scientific methods or external-service guarantees.

The standard action count stays at 105. Splitting the definitions into individual
modules changes their ownership and contract completeness; it does not create
105 additional operations. The domain target inventory is preserved:

| Domain | Series | Calculations | Products |
| --- | ---: | ---: | ---: |
| CBR | 57 | 12 | 6 |
| FNS | 2 | 2 | 2 |
| Minfin | 13 | 5 | 2 |
| Frank RG | 14 | 0 | 0 |
| Rosstat | 3 | 1 | 2 |
| Total | 89 | 20 | 12 |

Publication feeds are a separate domain collection and remain covered by the
commissioned-source architecture inventory. The packaged Python source count
increases from 502 to 819 through explicit action/error declarations and focused
contract owners. Retired owners include the callable `capabilities` package,
the four aggregate `standard.py` definition modules, `shared.data.values`,
`shared.data.frame_codec` and `shared.data.value_identity`. Their maintained
consumers use the new owners directly.

A complete authored-structure comparison covers all 37 composite actions. Their
graphs and acceptance obligations match the baseline after the callable field
rename and normalization of newly introduced empty dispatch fields. All 68
command methods, effect/provider/resource requirements and reuse policies also
match. Seventeen declared recipes retain their presence and move to their local
owners. The additional passport ports and three explicit entrances expose
conditional paths that were already present in baseline recipes. Plan seals
intentionally differ because the new schema includes intent, catalog and
complete normalized contract identities.

The [complete action comparison](core-0-28-action-comparison.md) lists every
composite action, recipe relocation and conditional passport change. The
[machine-readable evidence](core-0-28-evidence.json) retains inventories,
normalized graph digests, measurements and qualification results.

The public guides are [Actions and fundamental contracts](actions-and-fundamental-contracts.md),
[typed diagnostics](typed-errors-and-diagnostics.md),
[portable value identity](../ldd/portable-value-identity.md), and
[storage cutover](wave-i-storage-cutover.md).

## 2. Local qualification

The qualified local environment uses Python 3.12.14, SQLite 3.53.1 and Linux.
The same interpreter and dependency environment qualified the baseline and the
new repository. Test imports explicitly select the current repository's `src`
directory. Installed-package checks use isolated interpreters.

The original complete suite passed 1,616 tests, skipped seven and emitted six
warnings in 910.62 seconds. Its 1,623 collected cases establish the comparison
baseline. The final suite collects 1,817 cases: 1,810 pass, 7 are
skipped, zero fail, and 6 warnings are emitted in 968.64 seconds.
The source and package qualification results follow.

| Gate | Evidence |
| --- | --- |
| Internal imports and owner boundaries | Passed with zero failures. |
| Release integrity and coherent catalog assembly | Passed with zero failures. |
| Maintained README/current-document links | Passed. |
| Revision-pinned source paths | Passed: 174 maintained documents, zero invalid paths, full local Git history available. |
| Source/wheel build | Passed for `stratbox-0.28.0.tar.gz` and `stratbox-0.28.0-py3-none-any.whl`. |
| Archive/resource inspection | Passed: 841 package members, 22 packaged resources in each distribution. |
| Installed and zip-import metadata | Passed through isolated `-I -S` interpreters; all five domains and reference families loaded without numerical backend imports. |
| Full current suite | Passed: 1,810 tests, 7 real-data skips, zero failures, 6 environment/fixture warnings; 968.64 seconds. |

All verification runs locally. The development process creates no branch/PR and
starts no GitHub Actions workflow. Commits include the CI-skip directive.

The seven opt-in real-data skips retain their original causes:

- One real 1 July 2026 multiscope SORS case requires its fixture directory.
- Two real SORS snapshot cases require configured source workbooks.
- Four real SORS performance cases require the source workbooks and explicit
  `STRATBOX_SORS_RUN_PERFORMANCE=1` selection.

They are not counted as passing qualifications. The six observed warnings come
from one installed `anyio` pytest-plugin deprecation and five workbook fixtures
without a default style. No test is disabled to accommodate the migration.

### Published source provenance

The published qualified source is [a8035be1d900abed11a83e15b2e88e56fc8111e9](https://github.com/ForestTiger-GH/stratbox/commit/a8035be1d900abed11a83e15b2e88e56fc8111e9).
The tests and measurements ran on the original local revision
`6554a5fb97d6e32e4c6375dd5540b5d0eaa18339`. Publication through the Git Data API
assigns commit metadata, so the commit IDs differ. Each complete published tree
was checked against its corresponding local tree before advancing `main`.

| Original local revision | Published revision | Identical complete tree SHA |
| --- | --- | --- |
| `77fe4cb6` | [1a89a5c1](https://github.com/ForestTiger-GH/stratbox/commit/1a89a5c19aa2fd4ffc9c26dd35dc6f3482965d24) | `3b9cc5659a128caa1614424a0d7b1f46a1d7fb06` |
| `db4b3c4b` | [4898662e](https://github.com/ForestTiger-GH/stratbox/commit/4898662e35ffcac8403a0bf85b0641454c391796) | `dfadd9310a5ba08fda4b031bdaddd176a3f6f95b` |
| `17eb5001` | [8b6e539c](https://github.com/ForestTiger-GH/stratbox/commit/8b6e539c92ea435dba6405ea9cd8ceaca9075f4d) | `8364e0a1d693c6052d2b8c5f8ad5bc58016b0eef` |
| `6554a5fb` | [a8035be1](https://github.com/ForestTiger-GH/stratbox/commit/a8035be1d900abed11a83e15b2e88e56fc8111e9) | `5026c2df7b1ba53f7d0c3f75818267a5dd2854b2` |
| `c0d97cc6` | [6f676449](https://github.com/ForestTiger-GH/stratbox/commit/6f67644940d1022983b99b2b6a798213cfff2f21) | `b99705c1a2a934c86af6d98d73d1b230bb41f9c5` |

The qualified `src` tree is `6e8a0d67f7699c1433fb4b0f472d31ec2adc4413`. Its build identity is
`stratbox:0.28.0:36888d43f8d4e7e7270068450e762ddf37572d11d064415afb4bfb5cafb6b9e6`.
The final follow-up only records this publication provenance in documentation;
it changes neither the qualified source nor the test suite. The machine-readable
`publication` section retains the full commit mapping and content verification.

## 3. Exactness and failure evidence

### Scientific representations

Tests exercise portable shared/domain values, material provenance, dataframe
axes and dtypes, exact Decimal representation, negative zero, IEEE NaN payloads,
NumPy scalar/array dtype and bytes, and scientific continuation. New regressions
cover mixed NumPy object cells, extended-precision scalars, float32 signaling
NaNs in cells/axes and SORS arrays with explicit endianness. SORS continuation,
product replay in a fresh process and narrow coupled restoration pass in the
focused scientific suite.

An identified inner material cannot erase a contradictory outer table-evidence
source/issue. Staged and immutable carriers retain physical/session/provider
verification; a decoded value is not treated as persistently retained merely
because its original bytes were retained.

### Contract and recipe boundaries

The catalogue/preparation regressions check unknown inputs/parameters/outputs,
finite call envelopes, immutable overlays, source restriction intersections,
explicit-null/default semantics, required providers and semantic build identity.
Adversarial recipe tests prove four closed failure paths:

- A recipe cannot erase authored source requirements, predicates, coverage,
  qualifications, requiredness, acceptance or source/carrier/stage policies.
- Nested repeat bodies count toward authored graph limits.
- An undeclared entrance cannot cut an obligatory check into an empty plan.
- Nested compilers carry expansion ancestry, so declared recursive routes stop
  with a typed bound error rather than an unbounded Python recursion.

Explicit and dynamically discovered archives obey the same depth limit. Format
branches receive only their declared parameters. Nested archive selection adds
archive members only while the finite depth budget permits another level.

### Intent, binding and admission

Plans are checked after complete normalization. Mutating scopes, acceptance,
nested templates, constraints or identity-bearing inputs invalidates the seal.
Foreign snapshots fail SDK admission before session creation. Inline overlays
remain usable after the base session starts. Caller effect restrictions reach
concrete destination, replacement and delete/move admission before the effect
claim; physical expected-state checks remain with the provider.

Relative selection tests distinguish actual temporal queries from a literal
value named `latest`. Explicit calendar axes can be bounded by an intent anchor;
opaque issue identifiers and issue order retain deferred discovery semantics.

### Diagnostics and recovery

The diagnostic suite covers more than ten independent failures, multiple
occurrences sharing a code, causal propagation, safe projection of supplied
Diagnostic values, emergency buffer limits and structured quota measurements.
Buffered/staged HTTP status, timeout, connection and 304 recovery paths retain
matching cause semantics. A journal failure retains the original diagnostic and
actual confirmed/unknown effect state rather than inventing a clean rollback.

Storage-cutover cases compare exact file bytes before and after rejected opens.
Unmarked databases/directories, foreign owners/epochs and unindexed WAL evidence
fail without rewriting prior data. Current-format recovery tests retain receipt
identity, unknown-effect status and writer-namespace fencing.

## 4. Measured cost

These are local comparisons on finite synthetic fixtures, not platform SLAs.
Identity figures are medians of seven samples. Preparation figures use five
samples and a fixed build token to separate preparation from source scanning.
The ordinary SDK retains its immutable selected snapshot. All raw samples and
before/after source identities are in the qualification JSON.

### Exact scientific identity

| Exact identity fixture | Baseline | Wave I | Peak measured memory, baseline → Wave I |
| --- | ---: | ---: | ---: |
| Dataset, 3,000 rows | 51.263 ms | 48.826 ms | 498,546 → 499,791 bytes |
| Processing basis | 66.123 ms | 62.793 ms | 1,062,482 → 1,063,221 bytes |
| Material, 4 MiB | 6.448 ms | 6.047 ms | 4,394,226 → 4,395,234 bytes |
| DataFrame, 3,000 rows | 9.351 ms | 8.857 ms | 425,298 → 426,144 bytes |

An intermediate frame implementation increased hashing time by about 60% because
it emitted redundant NumPy wrappers for every homogeneous numeric cell. The
final approach retains exact scalar bytes for object/narrow-float cases while
using the declared column dtype for ordinary homogeneous integer/float64 cells.
The final measurements above include this correction.

### Preparation and seal verification

| Prepared work | Baseline mean | Wave I mean | Baseline median | Wave I median |
| --- | ---: | ---: | ---: | ---: |
| One command | 0.519 ms | 0.389 ms | 0.227 ms | 0.387 ms |
| Two-command operation | 0.713 ms | 0.925 ms | 0.652 ms | 0.914 ms |
| Map with 1,000 input items | 3.542 ms | 3.253 ms | 2.980 ms | 3.225 ms |

Both statistics matter with five samples: the baseline direct-command mean
includes a 1.580 ms observation, while its median is 0.227 ms. A mean-only
comparison would therefore overstate a general speed improvement. Median
preparation rises by about 0.16 ms for a command, 0.26 ms for the chain and
0.25 ms for Map. The command/chain increases exceed the proposed 15%
investigation signal. Their remaining fixed cost accompanies normalized
intent, selected-snapshot consistency and complete content sealing; it is
accepted and recorded rather than described as a universal acceleration.

Before the compact identity correction, SDK means were 1.088, 2.334 and
3.909 ms on the same fixtures. The final implementation removes repeated
expansion of diagnostic-reference metadata while retaining its complete
identity. The correction and memory attribution are described below.

Creating a fresh custom snapshot for each preparation measured about
15.4–19.9 ms; the first cold snapshot including catalog imports measured
121.2 ms. Normal SDK operation retains coherent snapshots. Median complete seal
verification over five samples was 0.369, 0.809 and 1.009 ms for the three
respective fixtures.

Reproduce the current preparation and verification measurements with:

```bash
python scripts/benchmark_fundamental_contracts.py --samples 5 --output report.json
```

The report records the actual Git revision and build identity before and after
measurement, all timing samples and equivalent-plan checks. It runs no command
handlers and creates no execution session. A fixed fixture build token excludes
source-tree hashing from timed preparation; source identity is checked separately.

### Preparation memory and the implemented correction

Separate `tracemalloc` runs measure additional Python allocations during
preparation. Five repetitions follow three warm-ups; each sample starts a fresh
tracer after garbage collection. Existing fixtures, SDK and retained snapshot
are outside the measurement. These figures exclude native allocations and RSS.

| Prepared work | Baseline peak | Initial Wave I peak | Final Wave I peak | Final live allocations at return |
| --- | ---: | ---: | ---: | ---: |
| One command | 23,709 bytes | 298,513 bytes | 40,643 bytes | 29,010 bytes |
| Two-command operation | 51,982 bytes | 593,666 bytes | 81,456 bytes | 52,588 bytes |
| Map with 1,000 items | 265,058 bytes | 313,528 bytes | 258,810 bytes | 41,852 bytes |

The initial small-plan peak was unacceptable for a metadata-only expansion.
The fixture command has 423 applicable system error refs; the old canonical
form expanded its diagnostic contract into 42,933 JSON bytes and hundreds of
intermediate dictionaries. An isolated attribution experiment explained about
95% of the preparation-peak increase through this expansion. Both static chain
commands already shared the same live contract: the waste was temporary
serialization, rather than retained copies.

The implemented correction gives an exact immutable `DiagnosticContract` its
own computed content identity. The digest includes separate field names,
element counts, UTF-8 lengths and stored contents of all four fields:
`direct_errors`, `transitive_errors`, `system_errors`, and `dynamic_actions`.
It is recomputed rather than cached, so held-reference mutation changes the
identity. Exact-class/container/string and complete-dataclass-field guards
restrict the compact path. Subclasses, mutable/foreign values or future extra
fields fall back to complete structural traversal.

The plan seal includes this exact nested identity. The complete references
remain in the live contract and portable representation, and SDK diagnostic
pages retain their contents. Tests exercise every field, partition, order,
held-reference mutation, root/nested plan tampering, portable round trips and
machine paging. The memory experiment's empty-contract counterfactual was only
an attribution control; production does not remove metadata from the seal.

The correction removes 93.84% and 94.56% of the initial direct/chain excess over
baseline. Final residual increments are 16,934 and 29,474 bytes, respectively;
Map1000 is 6,248 bytes below baseline. Live allocations at return include all
surviving allocations made by the call, not an exact deep size of the plan.
A fresh snapshot inside each call still raises traced peak to about 2,461,483
bytes (2.35 MiB), a separate catalog-assembly cost avoided by the retained SDK
snapshot.

Map templates remain bounded and shared. Static inspection at 1, 1,000 and
10,000 selected items finds one MapTask, one template command and one template
scope in every case. An already sealed template contributes its fingerprint to
the parent's seal rather than expanding diagnostic metadata per selected item.
This does not establish a universal runtime or native-memory SLA.

## 5. Operating limits and transition

Core 0.28 intentionally rejects old executable metadata and persisted owner
formats. Existing original files and published user artifacts remain user data;
the release supplies a drain, preserve, reconcile, fresh-profile and requalify
procedure. It does not automatically convert or resend old unknown effects.

In-process intents remain explicitly ephemeral. A valid content identity does
not prove durable job recovery, current external state or scientific suitability.
Preflight establishes local readiness and marks deferred checks; actual provider
state, selected material, acknowledgement and scientific acceptance are checked
at their owning runtime boundaries.

The local qualification does not establish live coverage for every remote
publisher layout, unconfigured real SORS workbooks, a universal peak-memory SLA,
a native Windows/Android application, or an authenticated remote host. Those
remain their own evidence scopes. This implementation changes the `stratbox`
core and its current repository consumers.

### Known operational findings and later waves

| Finding or workstream | State after Wave I |
| --- | --- |
| Material carrier mismatch | Bounded semantic resolution now accepts supported RAM, staged and retained carriers while retaining source, issue and byte-identity checks. Focused representation-equivalence and contradictory-evidence cases qualify this correction. |
| Capacity/journal failures | Typed diagnostics expose the measured quota dimension and preserve primary failure and confirmed/unknown effects. Compact storage and a general solution to long-running state growth belong to the storage wave. |
| Reporting form 102 and publication calendars | Existing domain qualification and regression cases remain in scope; the new contracts retain typed refusal and explicit temporal/deferred-selection facts. This release makes no blanket claim that every live publisher variant is repaired. |
| Colab workloads | The repository has baseline/current local measurements. Seven notebooks, real Colab resource limits and the published end-to-end timing goals require their own later qualification. |
| Runtime ownership | A separate complete Materials/Effects ownership split and decomposition of the execution service remain Wave II work. The current service already applies the new contracts and admission hooks. |
| Storage and observability | Normalized Source State, compact retained facts, extended causal evidence and operational maintenance continue in later waves using the new schemas. |
| Product and hosts | Product lifecycle expansion and native/remote application qualification remain separate work. The core exposes the common contracts needed by those consumers. |
