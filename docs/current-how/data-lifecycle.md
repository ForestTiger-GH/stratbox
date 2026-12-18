# Qualified data lifecycle and selective work

Stratbox keeps the expected composition of data, observed material, scientific
qualification, exact accepted occurrence and current usefulness as separate
facts. A historical result can remain readable while a later source edition or
method makes it stale for a latest-data request. Pure assessments describe what
the available evidence supports; canonical acceptance supplies authority.

This guide describes the implemented core interfaces and their scientific
limits. Publisher observation, numerical computation, physical retention,
external delivery and notification delivery retain their separate obligations.

Contents:

1. Independent identities and time — distinguish bytes, editions and knowledge.
2. Expected membership — compare a declared finite universe with observations.
3. Intake and qualifications — bind actual material and scientific competence.
4. Basis, currentness and impact — explain relevant changes and historical use.
5. Selective work — prepare finite work through the ordinary action language.
6. Domain competence — understand the available scientific scope.
7. Storage transition and qualification — preserve exact historical evidence.

## 1. Independent identities and time

| Identity | Meaning | Evidence boundary |
|---|---|---|
| Material identity | Exact physical bytes and size | A matching digest permits physical sharing. |
| Publication coordinate | Publisher series, issue and logical asset | A URL or filename requires competent attribution. |
| Revision identity | A particular logical edition | Equal bytes can belong to distinct editions. |
| Scientific value identity | Exact typed data and semantic content | Scientific rules, precision and missing statuses remain part of the value. |
| Accepted use | One exact result occurrence in one canonical stream | The occurrence carries its own producer, witnesses and dependencies. |
| Qualification | A scoped rule outcome about a precise subject | Its accepted producer and immutable proof establish competence. |
| Processing basis | Actual consumed data, methods, rules and references | A caller-created comparison key alone establishes no consumption claim. |

Reporting date, measurement interval, publication time, observation time,
evaluation time and canonical knowledge cut are independent. Publication time
known only to a date retains that precision. Observing an old file today leaves
its earlier availability unproven unless qualified chronology establishes it.

`KnowledgeCut` binds stream, sequence, generation and retained floor. Cursors
bind the original query and cut. A later append can coexist with a pinned paged
query; a strict latest assessment requires the adequate current canonical cut.

## 2. Expected membership

`ExpectationSet` declares an explicit scope, basis identity, required members,
optional members, alternatives and closure. `MemberKey` uses typed coordinate
axes. An alternative group can require one of XLS/XLSX, while two independent
assets remain two separate required obligations.

```python
from stratbox.shared.data.expectations import (
    ExpectationSet, MemberKey, evaluate_coverage,
)

jan = MemberKey("issue", "example.series", (("issue_id", "2026-01-01"),))
feb = MemberKey("issue", "example.series", (("issue_id", "2026-02-01"),))
expected = ExpectationSet("example.series", "reviewed-calendar-identity",
    required=(jan, feb), closed=True)
coverage = evaluate_coverage(expected, (jan,), phase="acquired",
    observation_closed=True)
assert coverage.status == "partial"
assert coverage.counts.missing == 1
```

An open observation records positive membership and reports absent members as
`not_observed`. Only an adequate closed observation supports a missing-member
claim. A closed empty expectation can complete; an empty failed listing stays
unknown. The phase distinguishes observed, acquired, retained, interpreted,
validated and accepted membership. Bounded examples accompany counts; the
comparison identity binds full membership rather than just examples.

The `expected_coverage` qualification establishes full required membership.
`coverage_evaluated` instead establishes an exact known closed comparison,
including a partial result. An explicit partial-use policy can rely on the
latter while its missing counts remain visible. Open or unknown comparison
supplies neither a full-membership claim nor known partial membership.

`box.sources.calendar(source_id)` reads a declared immutable rule.
`box.sources.expectations(...)` enumerates a finite date window using an explicit
`evaluated_at` and `max_items`. These calls access the selected catalog and
perform calendar arithmetic. They perform no publisher request.

```python
from datetime import date, datetime, timezone
from stratbox.sdk import StrategyBox

with StrategyBox() as box:
    expected = box.sources.expectations("cbr.reporting_forms.f102",
        date_from=date(2024, 1, 1), date_to=date(2025, 12, 1),
        evaluated_at=datetime(2026, 12, 1, tzinfo=timezone.utc), max_items=100)
```

An issue calendar and a publication due window require separate knowledge.
Expected issue dates can therefore be known while `due_at` remains unknown.
`PublicationObservation` carries the observed source/window scope, proof and
finite validity interval. A transport access failure establishes no closed
negative observation. `IssueQuery` and `SelectionReport` preserve selected and
parent scope independently.

## 3. Intake and qualifications

The material owner resolves buffered material, complete staged material,
immutable references and identified wrappers through one bounded readable
entrance. Physical inspection describes recognized format and readiness.
Declared extension, recognized carrier and supported scientific layout remain
separate. Unsupported or corrupt interpretation can coexist with an
independently accepted preserved original.

`QualificationClaim` names kind, exact subject, scope, competent `RuleRef`,
consumed basis, outcome and immutable proof. A pending output subject is bound
to its accepted occurrence by the acceptance transaction. Session subjects
remain confined to their declared lifetime. Equal content supplies no authority
for a sibling occurrence.

`QualificationRequirement` restricts the allowed outcomes and assumptions.
`conditional` requires explicit permitted assumptions; `unknown`, `conflicted`
and `fail` retain their meaning. Numerical success alone establishes no
publisher validity or economic comparability.

`OperandSemantics` carries the actual quantity, unit, scale, period, grain,
perimeter, methodology, reference and value status. Pure comparability and
applicability checks evaluate these actual operands. Method rules allow
intentionally different metrics for a compatible ratio or formula. Stock,
flow, cumulative values, missing predecessors, changed perimeter and unknown
reference membership require their appropriate explicit rule. Decimal values,
raw tokens and withheld values retain their exact scientific representation.

## 4. Basis, currentness and impact

`BasisManifest` records consumed `BasisUse` entries and separate build
provenance. Typed keys distinguish data, source asset, method, semantic rule, calendar,
reference, selection, revision policy, format and rendering profile. Data uses
bind exact accepted operands; selection uses can describe a set whose future
membership changes even before a new member has a data edge.

A `source_asset` use identifies the exact logical source coordinate and the
observed byte edition within its representation namespace. Recognizing a file
with the same name supplies no equivalent scientific attribution. Competing
qualified byte editions remain unresolved until their relationship is
reconciled; they cannot silently establish a latest current result.

Equal bytes can belong to distinct acquisition occurrences. A fresh observation
of an earlier byte edition after a different known edition still requires
reconciliation. The source frontier follows evidenced acquisition chronology;
replaying an older transition with a new change ID or a later commit supplies
no newer source observation.

The canonical journal commits basis uses and claims with their accepted output
group. Indexed rows point to immutable verified proof. Source-state summaries
remain derived evidence views. Historical acceptance stays immutable when
currentness changes.

| SDK entrance | Scope and principal bounds |
|---|---|
| `box.evidence.knowledge_cut()` | Current canonical stream cut. |
| `box.evidence.basis(BasisQuery(...))` | Exact forward or typed reverse basis lookup; explicit row, byte and scan limits. |
| `box.evidence.qualifications(ref, ...)` | Paged claims for one exact accepted occurrence; explicit cut and continuation. |
| `box.evidence.changes(ChangeQuery(...))` | Qualified changes for one logical basis key under a fixed horizon. |
| `box.evidence.source_change(previous_ref, candidate_ref, ...)` | Read-only builder for an observed change between two exact qualified source-asset witnesses. |
| `box.evidence.result_supersession(old_ref, new_ref, ...)` | Read-only builder for a qualified scientific successor in the same known analytical slot; explicit scan and byte limits. |
| `box.evidence.currentness(CurrentnessRequest(...))` | Latest, pinned or as-of decision for a specified accepted occurrence and scope. |
| `box.evidence.impact(ImpactRequest(...))` | Bounded reverse traversal of actual basis and direct dependencies. |
| `box.evidence.dependencies(ref, ...)` | Paged exact direct dependency edges in either direction. |

`current`, `historical`, `stale`, `superseded`, `disputed`, `invalidated` and
`unknown` describe use in the requested context. Pinned historical basis can
remain usable after an ordinary method revision. A competent invalidation
blocks reliance while preserving the original facts and effect receipts.
Incomplete proof, retired authority, inadequate cut or exhausted query budget
produces an explicit conservative outcome.

```python
# Given an exact reference returned by result.accepted_use(...):
from datetime import datetime, timezone
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.data.qualifications import ScopeRef

cut = box.evidence.knowledge_cut()
decision = box.evidence.currentness(CurrentnessRequest(
    reference, ScopeRef("source", selected_source_id), cut,
    datetime(2026, 12, 1, tzinfo=timezone.utc), policy="latest"))
```

The request scope must match the competent claim. Constructing a reference,
scope or report does not establish that claim. Bounded traversal may return
continuation or an explicit limit reason. A partial page supplies only its
reported affected occurrences.

For two independently accepted and qualified observations of the same logical
source asset, build the observed change and submit it through the ordinary
action path:

```python
change = box.evidence.source_change(previous_reference, candidate_reference)
result = box.invoke("command.lifecycle.observe_change", inputs={"change": change})
```

The builder checks both exact witnesses and performs no mutation. The action
commits the canonical change under its declared effect and supports exact
idempotent reconciliation after lost acknowledgement. An observed byte change
establishes neither an official revision number nor an official publication or
effective date. Different logical assets, missing attribution and revoked or
incomplete qualification are refused.

### 4.1. Scientific result supersession

A newer source observation can make an existing calculation stale. Establishing
a scientific successor additionally requires an exact accepted result with full
current qualification in the same known analytical slot. The comparison checks
producer, output port, value type, source and issue, target, selection, method,
settings, parameters and logical input bindings. Known row meaning must agree;
equal bytes, row counts or stage labels establish no successor relation.

```python
change = box.evidence.result_supersession(
    old_ref, new_ref, max_scan=10_000, max_bytes=4 * 1024**2)
committed = box.invoke("command.lifecycle.observe_change", inputs={"change": change})
assert committed.outcome == "succeeded", committed.diagnostic_codes
```

The builder performs bounded canonical reads and returns a candidate without
changing the journal. The ordinary action admits the relation and commits its
proof. The default comparison clock comes from the canonical acceptance facts;
it supplies no publisher revision order or publication date. Missing evidence,
unknown scientific meaning or an exhausted comparison budget produces a typed
refusal.

Under `policy="latest"`, the exact old result reports `superseded` and
`CurrentnessAssessment.successor` names the unique qualified, active and current
terminal occurrence. A proven chain A → B → C resolves A and B to C. An unresolved
branch or incomplete chain search exposes no successor; inspect `status`,
`reasons`, `complete`, `scanned` and `bytes_used`, then retry with explicit query
limits when appropriate. A relation whose terminal authority has retired remains
unknown. Retained relation proof can preserve a successor route after the old
occurrence retires.

Results consuming the old occurrence become `stale`; they receive no successor
on its behalf. Pinned and as-of requests preserve qualified historical use and
expose no successor. Qualification-only checks retain their separate revocation
semantics. Original acceptance and direct dependencies remain immutable.
For a local acquisition, a historical inquiry can verify the exact
`ReadEvidence` accepted alongside the selected material. Its observation
clock sets the earliest evidenced date of the acquired bytes. This witness
supplies local acquisition evidence. Publisher order has its own proof.

`box.describe_lifecycle(...)` exposes the successor as an opaque
`stream_id` / `accepted_value_id` / `value_identity` reference. It reports the
canonical query's completeness and read cost separately from display pagination.
Scientific bodies, acquisition locations and implementation locators remain
outside this view. Its `max_bytes`, `offset` and `limit` bound the projection;
they do not enlarge the underlying relation search.

This relation governs accepted scientific results. Product editions, publication
withdrawal, destination replacement and delivery remain separate lifecycles.

### 4.2. Positive reliance on accepted inputs

A command satisfies a positive input qualification through an explicit
canonical reference or graph binding to the exact accepted occurrence, with
the required rule, scope, outcome and permitted assumptions. A detached value
remains available for ordinary inspection under the input contract. Scientific
commands also check the positive qualifications they rely on for actual data
operands. A scientific method may return a preliminary result when the input
contracts allow it and the available evidence is insufficient to support a
positive output claim.

The canonical reader evaluates a package of obligations on one knowledge cut
with one evaluation time and a shared reading budget. A relevant revocation,
dispute or incomplete proof prevents positive use when that package is checked.
A scope outside the change still has its own assessment. Historical inspection
can still read the stored body and its claims. A later source issue or method
revision can affect freshness independently of reliance on the pinned version.
[Canonical package verification](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/src/stratbox/core/storage/evidence/reliance.py)

Each consuming command captures the cut as it selects its execution route.
The method and logical acceptance have their own recheck boundaries, and a
new canonical publication rechecks the obligations of all its members under
the publication lock. An exact replay preserves its confirmed publication.
[Command admission](core-execution-and-admission.md#canonical-input-reliance-at-command-admission)

## 5. Selective work

`ProcessingGoal` states explicit scoped requirements. Each requirement can
restrict basis, qualifications, expected coverage, currentness, durability,
output port, destination and required effects. The assessor receives an
explicit evaluation time, bounded state and selected route descriptors derived
from action declarations.

`box.assess_processing(...)` invokes the ordinary assessment command.
`box.prepare_processing(...)` prepares explicitly bound actionable decisions
through the same compiler. `operation.processing.apply` compiles a finite
decision set into one ordinary graph. These surfaces preserve one executor and
caller-owned source selection, scientific operands and effect destinations.

The assessment command resolves Source State, accepted occurrences and
qualification evidence at one `KnowledgeCut`, returned as
`ProcessingAssessment.checkpoint`. The supplied state page identifies the
stream. The assessor reads the canonical projection for the requested keys and
requires its applied sequence to match the cut. Advancing projection, retired
history or a read budget that prevents a complete assessment yields an
`incomplete` decision. The selected `AcceptedUseRef` appears on a fulfilled
decision. A planned command records its own actual input use at acceptance.

Qualified originals, physical evidence, tables or observations can provide a
later entrance when the declared route allows it. Exact available accepted
results can satisfy a requirement. A method or reference change can require
downstream processing; a rendering change can require rendering only; a
destination change can require materialization only. Missing qualifications or
uncertain revisions block strict reuse. Relevant unknown effects require
reconciliation before another mutation.

Use `box.evidence.bind(reference)` when a command should consume the canonical
body of an exact accepted occurrence, including after cold restart. This creates
an explicit input binding for ordinary preparation and preserves the exact
input dependency. In a selective plan, `entrance_input` binds the decision's
exact entrance. A step using `decision_inputs` can consume a prior fulfilled
source decision by ordinal. A port explicitly accepting `AcceptedUseRef`
receives the reference itself. The result list retains references for fulfilled
decisions and ordinary outputs for executed steps.

The assessor checks canonical payload availability separately from a retained
file or dataset snapshot. A historical edition retains its acceptance and
qualification when a physical copy disappears. An action requesting data must
use a presently verified entrance.

`processing_basis` remains a direct-command comparison helper. Its returned
fingerprint participates in work matching; exact canonical consumption and
authority checks establish eligibility for reuse.

## 6. Domain competence

Every domain record exposes a `DataLifecycleSpec` through the selected catalog.
The passport describes measurement, expected scope, calendar, revision rule,
scientific limits, references, qualification rules and retained entrances.
`box.sources.lifecycle(target_id)` returns that declaration without a provider
request. A passport describes competence; an accepted actual result establishes
what happened for particular input.

| Domain | Explicit scientific boundary |
|---|---|
| CBR | Reporting-form periods and reviewed layouts; form 102 uses standard YTD intervals for qualified first-day issues. Public quarterly/monthly archive cadence remains separate from individual-bank reporting scope. Escrow cumulative starts remain unknown where absent. |
| Rosstat | Reviewed KEP2 blocks, population stock dates and regional index scopes; historical territorial correspondence requires its own reference evidence. |
| FNS | Snapshot publication and legal-entity row/sheet semantics; supplied scope and historical formats determine completeness. |
| Minfin | Row-declared accumulated budget flows, fund stock and ratio distinctions; flow conversion requires appropriate comparable predecessors. |
| Frank RG | Delivered-file recognition and preservation have an explicit scope. Filename identity alone supplies no reviewed business cell map or analytical validity. |

Calendar or authoritative revision ordering outside the qualified declaration
remains unknown. Missing scientific knowledge restricts the route instead of
manufacturing a cadence, zero, period or complete membership.

## 7. Storage transition and qualification

Storage epoch **4** identifies the current lifecycle-aware persisted owners.
The canonical ledger includes exact product edition indexes, monotonic logical
publication slots and transitions, and product delivery intents/outcomes.
Current editions and pending deliveries protect their accepted evidence and
payload dependencies. Recovery packages use **`stratbox.recovery.v4`** and verify
those indexes and roots together with the independent effect receipts, the first
logical basis bound to each compact retention receipt, source-state projection
and required native payload closure.

An incompatible directory, SQLite owner or older recovery package fails
admission before writes. Preserve the old closed profile, originals, explicitly
exported values, exact receipts and matching package so its own evidence remains
readable through the matching historical runtime. Native payloads require the
exact trusted codec declarations installed for the selected catalog; package
bytes cannot select executable decoders. Missing required codecs, unavailable
payloads and unresolved delivery obligations retain their explicit boundaries.

Create a fresh profile and prepare requests against the current catalog. Admit
preserved material through ordinary supported actions to establish current
accepted references, scientific claims and consumed basis. Reconcile unresolved
external effects using their original evidence before authorizing a repeat.
Validate the new profile and its recovery package, cold restart and writer
fencing. Schema-marker editing cannot convert historical evidence. See the
[persistent profile recovery guide](persistent-operating-profile.md#4-export-a-coordinated-recovery-package)
for the exact package, codec and writer-transfer obligations.

Local verification includes semantic and portable contracts, actual SDK routes,
bounded canonical queries, atomic fault cases, retention, recovery, installed
wheel/sdist behavior and measured synthetic scale. Real publisher fixture
coverage and operational notebook timing retain their separately stated scope.
The original multi-issue Colab runs and optional real SORS inputs require their
actual retained material for an equivalent scientific claim.

The runnable [offline lifecycle example](https://github.com/ForestTiger-GH/stratbox/blob/39380804a4ac96987df7286991da20940c437794/examples/data_lifecycle.py)
combines catalog calendar lookup, independent partial/open coverage, ordinary
portable actions and exact accepted evidence. Its explicit unknown currentness
shows that representation acceptance supplies no scientific publisher claim.

```sh
python examples/data_lifecycle.py
python scripts/benchmark_data_lifecycle.py --output lifecycle-measurements.json
python scripts/probe_lifecycle_cutover.py --baseline /path/to/qualified-prior-checkout --output cutover.json
```

Related guides: [exact state and evidence](core-0-31-state-and-evidence.md),
[selective processing](selective-processing-and-restart.md),
[persistent profiles](persistent-operating-profile.md),
[scientific domain routes](independent-domain-data-routes.md).
