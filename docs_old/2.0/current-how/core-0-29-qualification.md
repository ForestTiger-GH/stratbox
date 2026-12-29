# Core 0.29: Wave I closure qualification

This revision completes the remaining foundational contracts in the existing
Stratbox runtime. The implementation scope is Wave I, F01–F07, with closure
packages R01–R10. It preserves the single execution service, the 105-action
vocabulary and the five existing domains. It does not introduce a new scheduler,
an independent diagnostic database or a second compiler.

**Qualification status: passed within the documented local scope.** The final
sweep passes 2,288 tests with seven explicit real-data skips. All 49 original and
closure criteria pass their 571 mapped executable cases and required tool gates.

The original comparison baseline is
`29ba9aecba1a5a7e0328e6102fdfb86823cabecb` (0.27). The closure starts at
`6493b2ded117bf5e3fe35ecdb7ace6fc6ae25db8` (0.28). The first integrated closure
checkpoint is `0690bb2b6056d3dda351f8de3a6f1601ef08e876`. The final qualified
code/test/script checkpoint is `c57d39617bcb49834b973cfa789909087dca15a5`.
Subsequent evidence publication preserves those exact trees. Historical
[0.28 evidence](core-0-28-qualification.md) remains a separate qualified slice.

## 1. Implemented behavior

| Package | Result and executable evidence |
| --- | --- |
| R01 — inventory | Reproducible action, domain, CommandSpec, error-site, context, consumer, locator and portable-type inventories. AST candidates, actual raise sites, explicit typed references, dynamic adapters and scientific findings are separate classifications. The inventory never equates a catalog entry with a tested failure path. |
| R02 — error meaning | Authored failure conditions replace generic descriptions. Source evidence, form 102, layout, acceptance, admission, HTTP, storage and quota failures retain bounded semantic coordinates and actual limits. Reference, dependency and scientific failure boundaries preserve stable codes and safe causes. |
| R03 — applicability | Explicit execution features determine system errors. Own occurrences are checked against direct plus applicable system errors; transitive membership permits propagation of an existing child occurrence. Namespace prefixes never authorize unrelated errors. |
| R04 — scopes | Every prepared scope carries selected direct/transitive/system errors, target and stage metadata. Commands, domain specializations and nested templates contribute to the actual resolved closure. Scope contracts, required work and dynamic controls participate in sealing and catalog correspondence validation. |
| R05 — registration | Commands, scopes, acceptance, admission and effect boundaries use one occurrence registration path. Normal facts expose the exact diagnostic ID to journal and notification consumers. Emergency drain remains independent of a failed journal. Root failure references select the actual mandatory cause. |
| R06 — compilation | Unselected statically invalid ports and parameters fail catalog assembly. Recipes preserve required entrances/checks/effects. Re-sealing cannot remove required work or widen authored Map/Repeat/Dispatch/Collect controls. Declared deferred constraints distinguish unresolved placeholders from accepted errors. |
| R07 — snapshots | One selected immutable snapshot follows intent, preparation, binding, admission, execution, diagnostics and public formatting. Custom actions/errors/domain overlays work after a session starts. Weak ownership and explicit capacities release abandoned overlays while live artifacts retain their exact snapshot. |
| R08 — stages | Functional action stage, output data stage and action family are independent. The standard route index derives from authored definitions. Journal replay reads the factual bound data stage and never reinterprets old facts through a current catalog lookup. |
| R09 — machine API | Selected target contracts, resources, errors, scope and task details, nested template continuation and bounded readiness reports are explicit. Descriptions distinguish verified integrity, pending admission, deferred work and incomplete projection. Typed result formatting uses the result's retained catalog. |
| R10 — integration | Full local tests, every installed locator, isolated wheel/ZIP metadata, reference resources, real offline SDK routes, all portable types, material carriers, concrete baseline plans and repeated performance/lifetime measurements qualify the implementation. |

The public API and authoring guides are [fundamental contracts](actions-and-fundamental-contracts.md),
[typed diagnostics](typed-errors-and-diagnostics.md), [stage ownership](standard-data-stages.md)
and the [versioned cutover boundary](wave-i-storage-cutover.md).

### Important runtime boundaries

Repeated assessment of one permanently failed scope constraint reuses its
diagnostic ID. Independent runs, attempts and dynamic instances retain independent
occurrences. An undeclared own occurrence is preserved, together with a separate
contract-violation occurrence whose cause reference points to it. Both use normal
journal publication when that publisher is available.

Diagnostic retention is a payload budget, not an alternative outcome policy.
When the buffer omits an occurrence, task and scope findings keep a compact
ID/code pointer. A recovered command remains successful even when its diagnostic
payload exceeds the budget. The public `CommandContext.diagnostic()` still
returns a normalized `Diagnostic`; completed findings compact before retention.
Omitted-ID deduplication is a bounded recent window, not an unbounded historical
set. Cause IDs can therefore outlive retained occurrence payloads.

Mandatory publication failure withholds acceptance and preserves actual effect
certainty. An already confirmed external receipt remains confirmed. Unknown
effects retain reconciliation requirements. Coordinator and input-preparation
failures finish every admitted run and release claims even when the diagnostic
publisher itself is unavailable.

Catalog correspondence is validation of declared authority. It does not provide
a sandbox for arbitrary Python methods. Static controls are checked against the
selected declaration, including template inputs and explicit parameters. Recipe
controls are checked against their authored calls, ports, obligations and finite
bound envelopes; admission does not run recipe code again. Static dispatch may
retain a subset of branches because preparation legitimately rejects branches
whose selected specialization is inapplicable.

## 2. Inventories and actual plan comparison

The standard action inventory remains **68 commands, 32 operations, three
scenarios and two cascades**. Domain targets remain 89 series, 20 calculations
and 12 products, with publication feeds recorded separately. Each command has
one authored declaration owner. No retired callable namespace or compatibility
aliases are reintroduced.

The [complete inventory](core-0-29-evidence/inventory.json) records the final
counts, exact source identity, domain records, individual definitions, concrete
emission/reference sites, context schema checks, consumers, test references,
unresolved dynamic expressions and their explicit dispositions. A dynamic
factory is not counted as a statically enumerated set of possible failures.
Python bootstrap/constructor checks, ordinary lookup exceptions, native I/O
causes and deliberately consumed scientific/control signals remain identified
as such. They are not silently counted as typed operational failures.

The frozen inventory contains 2,080 ErrorDefinitions, 1,012 domain command
bindings, 3,074 actual raises and 245 separately counted factory candidates.
All 168 executable locators resolve, and all eight violation categories are
empty. Actual raises comprise 2,680 statically identified typed references,
45 dynamic adapters, 318 native/external exceptions and 31 propagations of an
existing exception. The 92 native local guards have explicit dispositions and
remain outside claims of typed semantic coverage.

Static inventory and executed qualification establish different facts. Literal
test references exist for 234 definitions; the other 1,846 have catalog-schema
and static traceability. A literal reference alone does not prove that a
negative case executed. The inventory cannot prove arbitrary Python control
flow, every dynamic context value or numerical correctness. The executed cases
and scientific fixtures below supply the corresponding bounded runtime evidence.

Expected CBR source, model and product refusals now retain authored conditions:
escrow hierarchy and dates; corporate table layout, geography, period selection
and workbook shape; reporting-form formulas, model hierarchy and pivot keys;
SORS configuration, linear solver boundaries, publication constraints and
crosswalk mapping. Finite condition enums distinguish cases within a family.
The migration preserves the existing rejection predicates and scientific
calculations. Failed numerical findings that are consumed by a scientific
algorithm retain that control-flow role.

The readable inventory and plan reports accompany lossless compressed full
evidence. Each summary records its companion filename, SHA-256 and byte count.
The companions are ordinary gzip-compressed JSON and can be read with Python's
`gzip.open`; complete rows and normalized plans remain available without
duplicating large repeated contracts in the checked-in text summaries.

The [prepared-plan comparison](core-0-29-evidence/prepared-plans.json) uses
53 concrete requests and covers every one of the 37 standard composite action
IDs. It validates each current plan against its selected catalog. The baseline
source is verified against all 563 tracked source blobs at the exact 0.27
revision; matching a copied version string alone is insufficient.

The baseline prepares 51 of these requests; the current implementation prepares
all 53. The generic archive-member route previously recursed without bounded
leaf dispatch. The analysis-release cascade previously rejected its collected
member port. The current routes resolve both cases. Twenty concrete execution
structures remain equal after the documented normalization.

Every actual difference is retained and dispositioned individually. Intentional
changes include typed target records for the same target ID, mandatory proof of
a selected physical entrance, typed retained-dataset entrances, explicit
result-collection admission, optional in-memory product output when entering
through an existing retained artifact, preserved derived/integrated dataset
types, and consuming recipe controls before command binding. No unexplained
semantic difference is accepted. The full normalized plans remain in the file;
this comparison is stronger than matching action counts and is separate from
scientific-result execution tests.

## 3. Type, carrier and scientific qualification

The neutral codec fixture matrix covers **all 105 standard registered portable
classes** with explicit valid values. The real CBR extension matrix covers **all
24 admitted classes**, including 23 domain-only classes that fail restoration
without explicit extension admission. Tests validate a portable tree, cross a
JSON wire boundary, restore through the chosen registry and compare exact
fingerprints and complete canonical trees. Domain evidence is validated before
and after replay. Neutral datasets containing domain native values and lineage
also round-trip.

Existing negative tests retain unknown schema/type rejection, derived-field
forgery rejection, immutable registry rules, session-local staging rejection,
bounded depth/cycles and exact scientific scalar semantics. Decimal scale,
signed zero, IEEE NaN payloads, NumPy scalar/array dtype and bytes, dataframe
axes, temporal values and scientific continuation remain significant.

Malformed JSON, text encoding and excessive parser nesting have exact portable
entrance failures. A registered dataclass whose constructor rejects restored
field types or values emits `codec.value_invalid` with the admitted type, schema
and failure kind. Constructors that already raise a typed semantic failure keep
their original code. Real SDK tests verify primary-cause selection and prevent
raw input contents from entering public diagnostics.

| Physical format | RAM | Live staging | Confirmed immutable retention | Qualification and limit |
| --- | --- | --- | --- | --- |
| XLSX | Qualified | Qualified | Qualified | Same workbook cells, lexical evidence, original identity and source use. Seekable package reading does not require a second compressed input buffer. |
| CSV | Qualified | Qualified | Qualified | Same literal fields and coordinates; streaming input with bounded collected rows. |
| JSON | Qualified | Qualified with explicit materialization bound | Qualified with explicit materialization bound | Same Decimal values and raw numeric tokens; complete buffer bounded by the admitted byte limit. |
| DBF | Qualified | Qualified | Qualified | Same exact field/record lexemes, encoding and header evidence; separate DBF-to-CSV tests preserve deleted-record evidence. |
| DOCX | Qualified | Qualified | Qualified | Same supported body paragraphs/tables and original identity; assessment retains interpretation limits. |
| ZIP | Qualified | Qualified | Qualified | Same selected original member bytes, lineage, source uses and inventory. |

These six fixtures execute 18 actual SDK routes. They exposed and fixed loss of
`SourceClaim` on the buffered path: RAM, staged and retained decoding now preserve
the same assertion/qualification instead of silently stripping the wrapper.
The fix also preserves logical consumer claims when a neutral physical decode
is shared. Existing tests separately qualify RAR/ZIP streamed output, XLS/XLSB
limitations, PDF/DOCX interpretation bounds, wrong digest/source/issue, foreign
session, contradictory outer context and unqualified retention. They do not
claim every real publisher workbook or every PDF layout has been qualified.

The available scientific portfolio covers the five existing domains, CBR
escrow and corporate lending, reporting forms, selected DBF exports, bounded
Rosstat KEP2 interpretation/products, delivered Frank RG file lifecycle,
FNS/Minfin routes, SORS exact numeric and continuation rules, and journal,
notification, recovery and uncertain-effect behavior.

## 4. Executed local gates

Final source provenance, full test counts and environment are recorded in
[the pytest summary](core-0-29-evidence/pytest-summary.json). Individual cases
are preserved in [JUnit XML](core-0-29-evidence/pytest.xml). The
[traceability matrix](core-0-29-traceability.json) maps all 24 original criteria
and all 25 closure criteria to actual test node IDs and tool gates. Collection
checks establish that the named tests exist; final statuses require executed
evidence.

| Gate | Executed result |
| --- | --- |
| Full pytest sweep | **2,288 passed, 7 skipped, 0 failed/error cases**, 2,295 total; 327.424 seconds in JUnit, using four local workers. |
| Criterion traceability | **49 criteria, 194 unique node-ID prefixes, 571 executed cases, all passed**; no missing mapped cases. |
| Release, import and documentation integrity | All four checks passed: release integrity, internal imports, maintained links and pinned source links. |
| Inventory | 105 actions, five domains, 1,012 domain bindings, 2,080 definitions; **zero violations**, 168 resolved locators. |
| Concrete plan comparison | **53/53 current plans admitted**, 37/37 composite IDs covered, zero unexplained differences; verified 0.27 baseline prepares 51/53. |
| Portable type matrices | All **105 neutral** and **24 admitted CBR** classes preserve exact fingerprints and canonical trees; 23 domain-only classes require explicit admission. |
| Representative physical carriers | Six formats across RAM, live staging and confirmed retention: **18 actual SDK routes**. |
| Distribution contents | Wheel and sdist each contain **852 exact checked members, including 22 resources**. |
| Installed and ZIP metadata | Isolated `-I -S` interpreters pass; source, installed wheel and ZIP implementation identities agree. |
| Installed runtime smoke | All 168 handler/recipe signatures resolve; exact Decimal round-trip, DBF/CSV preservation and CSV evidence routes pass outside the checkout. |
| Repeated measurements | Five timing samples; **28 current closure cases measured**, no failed or unsupported current case; baseline has 26 comparable cases and two explicitly unsupported APIs. |

The environment is CPython 3.12.14 on Linux x86-64, with the tested dependency
versions retained in the pytest summary. Ten warnings comprise five AnyIO/pytest
deprecation notices across coordinator/workers and five existing workbook-style
notices. They do not represent failing cases.

| Qualified owner | Exact identity |
| --- | --- |
| Source/test/script checkpoint | `c57d39617bcb49834b973cfa789909087dca15a5` |
| Source tree | `f7d91c73da58e05482f2c42b0c3070e3a6c57497` |
| Test tree | `8dac6df99bb48eda7baf0edafdf6067b4c17aea0` |
| Script tree | `829e494645ee95e3ab3208bc494025e99fdd0b22` |

The exact packaged implementation identity is
`stratbox:0.29.0:fecf74676b9ea7141761c43fcaeb6e086d5b8c4d83d928fa3c2696ffc009fa64`.
Inventory, plan comparison, release and measurement reports agree on the
qualified source. Source before/after checks pass and the qualified code,
tests and scripts are clean. [Publication provenance](core-0-29-evidence/publication.json)
records the checkpoint chain and tree-preservation rule.

The [release report](core-0-29-evidence/release.json) records build, archive
inspection, isolated installed and ZIP imports, source/wheel build identity
equality, resources and installed locator/SDK smoke routes. The installed smoke
uses an isolated interpreter outside the checkout, resolves every handler and
recipe signature, round-trips an exact Decimal dataset and exports/decodes a DBF
fixture with preserved deleted-record evidence. It starts no network provider.

All verification is local. Commits use the CI-skip directive. No development
branch, pull request or GitHub Actions run is part of this qualification.

## 5. Measured costs and finite growth

The closure comparison uses the same 0.28/0.29 fixtures and environment. The
following medians are milliseconds. Allocation peaks come from one separate
tracemalloc execution and are expressed in KiB, where 1 KiB is 1,024 bytes.

| Comparable closure fixture | 0.28 median ms | 0.29 median ms | Timing change | 0.28 peak KiB | 0.29 peak KiB |
| --- | ---: | ---: | ---: | ---: | ---: |
| Standard catalog assembly | 378.743 | 276.513 | −27.0% | 38,388.12 | 39,546.74 |
| Action description page | 0.739 | 2.388 | +223.0% | 66.17 | 104.45 |
| Scope fingerprint, chain | 0.032178 | 0.048162 | +49.7% | 9.16 | 10.23 |
| Ten-row plan page, 1,000 explicit commands | 0.019540 | 433.272 | Changed verification semantics | 17.89 | 16,586.00 |
| Plan page, 10,000-item map | 0.006680 | 6.394 | Changed verification semantics | 2.91 | 163.09 |
| Preflight, 1,000 explicit commands | 569.220 | 789.720 | +38.7% | 15,795.37 | 16,586.32 |
| Preflight, 10,000-item map | 5.603 | 41.141 | +634.3% | 162.20 | 163.40 |
| Diagnostics, 1,000 submissions | 8.251 | 7.565 | −8.3% | 63.98 | 94.32 |
| Diagnostics, 10,000 submissions | 81.132 | 75.867 | −6.5% | 63.92 | 94.40 |
| Forty temporary overlays | 1,693.579 | 1,726.346 | +1.9% | 8,843.29 | 3,876.60 |

The six closure timing increases above 15% and the additional diagnostic-buffer
allocation increases were investigated against the corresponding code paths.
The large plan-page ratios reflect a material change: the baseline sliced a
page, while the current public API first selects the retained snapshot and
verifies the entire submitted and normalized plan seals. The dense case is
about 22,174 times the former unchecked page-slicing cost; the map case about
957 times. Absolute current costs are 433 ms and 6.394 ms respectively. Returned
JSON is also richer: 6,147 to 54,570 bytes for the dense page, and 1,291 to 5,162
bytes for the map page. These are explicit costs of the changed trust contract.

Readiness additionally validates correspondence with the selected catalog's
declaration. Matching a map's explicit item tuple traverses its 10,000 values
even though the prepared graph remains compact. The extra observed map
preflight median is 35.538 ms. The code establishes this additional work; the
measurements do not separately attribute time among binding, sealing and
projection. Action descriptions expose selected identity, diagnostic contracts,
deferred constraints and resource information and enforce serialized bounds;
their median increases by 1.649 ms. Scope fingerprints now include resolved
contracts and stage/target metadata, adding 15.984 microseconds in this fixture.

**Projection bounds do not make complete-plan verification constant-time.**
The ordinary dense preflight returns 1,001 checks and no diagnostics, with
`conditional` status and `admissible=true` in both versions. The new bounded
fixture uses `max_commands=25`, `max_checks=100`, `max_diagnostics=16` and
`max_bytes=32768`. It returns 26 checks, including its terminal capacity check,
one diagnostic, `blocked`, `truncated=true` and `admissible=false`. Its median
is 786.997 ms, with a 16,984,701-byte peak. Full verification precedes the
assessment budget, so its cost remains close to the ordinary 789.720-ms case.
Paging bounds returned content and readiness bounds assessed commands; total
input structure still determines preceding verification cost and memory.

| Growth or lifetime fixture | Observed finite behavior |
| --- | --- |
| Diagnostics, 1,000 to 10,000 submissions | 128 retained occurrences and 52,370 retained payload bytes at both sizes. The ID index stays at 128; the recent-omission window stays at 144. Omissions grow from 872 to 9,872. |
| Diagnostic allocation cost | The new bounded omission index adds about 30.4 KiB versus baseline. Current peaks stay at 94.32/94.40 KiB across the tenfold submission increase. |
| Forty overlays, three live plans | Current observed peak is five registry entries, four while three plans remain live, and one after release. Baseline retains 41 throughout. Peak traced allocation decreases 56.2%. |
| Map inputs, 1 / 1,000 / 10,000 | Every size has one root task/scope and one template task/scope. Current preparation medians are 0.890 / 3.572 / 30.332 ms. |
| Explicit map-input retention | Retained allocations are 38,612 / 46,412 / 118,412 bytes. Growth from 1,000 to 10,000 is eight bytes per explicit item; current-minus-baseline overhead is a fixed 4,648 bytes at each size. |

The standard catalog has 2,080 definitions versus 1,897, while action/domain
counts remain 105/five. A simple fixture command's system references narrow
from 423 to 35. Standard catalog assembly improves 27.0%, with a 3.0% allocation
increase. Reduced repeated contract breadth is consistent with this result;
the benchmark does not establish a causal timing share for each change.
Dataframe, dataset, processing and four-MiB material identity medians change
by +1.8%, +9.3%, +1.7% and +9.5%; allocation peaks remain essentially unchanged.

The separate fundamental benchmark uses three fixture actions, while the
closure fixture uses five, so their assembly rows remain separate. Its review
candidates are fresh post-import catalog assembly, 16.772 to 20.596 ms (+22.8%);
direct preparation with a fresh snapshot, 18.453 to 22.045 ms (+19.5%); and direct
preparation with a reused snapshot, 0.4273 to 0.5419 ms (+26.8%, or 0.1147 ms).
Direct SDK preparation with reuse changes 0.4327 to 0.4905 ms (+13.3%). Chain
preparation changes −8.2%/−4.6%/+1.8% for fresh/reused/SDK reuse; map-1,000 changes
−4.5%/−6.8%/−9.6%. Direct/chain/map plan verification medians improve
25.3%/21.2%/15.9%. All three preparation paths produce equivalent plans within
their measured revision. The varied sample ranges and distinct workloads do
not support a claim of uniform preparation acceleration or regression.

The repeatable reports are
[baseline preparation](core-0-29-evidence/benchmark-fundamental-baseline.json),
[current preparation](core-0-29-evidence/benchmark-fundamental-current.json),
[baseline closure measurements](core-0-29-evidence/benchmark-closure-baseline.json)
and [current closure measurements](core-0-29-evidence/benchmark-closure-current.json).
The [derived comparison](core-0-29-evidence/benchmark-comparison.json) preserves
all 28 case rows and flags each comparable increase above the review threshold.
They record every sample, environment, source/build identity and separate
Python allocation measurements. Tracemalloc excludes native allocations and
process RSS. The 15% comparison signal triggers investigation, not a universal
latency guarantee. Old APIs absent from 0.28 are explicitly unsupported in the
baseline report rather than given invented zero costs.

The fixed preparation fixtures exclude implementation-tree hashing from timed
work. Map item counts grow from one to 1,000 to 10,000 while the root graph keeps
one structural task/template. Item identity still requires an honest traversal
of the selected values. Projection output is byte bounded, readiness reports
an explicit incomplete/blocked status when its own limit is reached, and
overlay retention follows live artifact ownership. These are local synthetic
measurements, not a throughput claim for historical publisher workloads.

## 6. Remaining qualification and later-wave work

Seven opt-in real-data SORS cases remain explicit skips when the required source
workbooks and performance selection are absent:

1. Real 1 July 2026 multiscope case for Udmurtia, activity class 47, overdue FX.
2. Real June 2026 snapshot.
3. Real July 2026 snapshot.
4. Full structural pass and workbook.
5. Strict 100-target budget.
6. Strict 1,000-target budget.
7. Crosswalk feasibility gate.

Synthetic scientific tests do not replace those gates. The exact skip reasons
and environment variables are retained in the full test evidence. Windows,
Android, host integration and complete Colab deployment workloads are outside
this core qualification.

| Previously observed concern | Status after this revision |
| --- | --- |
| Lost primary failure or ambiguous successful result | Typed registration, root-cause selection, bounded context and emergency completion are implemented and tested. |
| RAM/staged/retained mismatch | Supported representative physical routes preserve equivalent meaning and source qualification; ownership and exact identity checks remain active. |
| Form 102 without an explicit valid period | The refusal has exact typed context, and a valid explicit period is tested. Automatic YTD period inference remains a later domain change. |
| Historical publication calendars and expected missing issues | Technical HTTP facts remain exact. Historical calendar reconstruction remains outside Wave I. |
| Large accepted facts and duplicated Source State metadata | Quota dimensions/limits, primary causes, rejection and effect certainty are visible. A normalized state/evidence layout remains later work; limits are not increased to make the scenario pass. |
| Full historical collection performance and notebook lifecycle | Foundational costs and representative routes are measured. Complete historical workload optimization and Colab notebook/profile redesign remain separate work. |
| Core owner decomposition | The existing execution service is adapted. Independent Materials/Effects ownership, richer causal/evidence infrastructure and coordinator decomposition remain later waves. |

Version 0.29 changes prepared in-process contracts and their build/catalog seal.
Requests must be prepared again against the new build. Unchanged storage,
portable-value and recovery owners retain their existing epochs; old schema or
foreign owner rejection still preserves prior bytes, WAL evidence and unknown
effects. See the exact [cutover boundary](wave-i-storage-cutover.md).
