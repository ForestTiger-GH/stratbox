# Typed error contracts and diagnostic occurrences

This guide describes the implemented error contract shared by catalog discovery,
preparation, execution, results, journal facts and SDK projections. It covers
normalization, public disclosure, causal references and bounded retention. An
error definition identifies a class of failure. A diagnostic identifies one
observed occurrence of that failure, with its execution location and causes.

The executable owners are `shared/errors`, `actions/catalog` and
`core/observability/diagnostics`. Pure failure contracts belong to
`shared/errors/failures.py`; the diagnostic registry normalizes and retains
occurrences through scoped execution ports. Common definitions are neutral
metadata; domain definitions belong to their respective domains.
Scientific assessment findings remain a separate kind of domain evidence.

Contents:

1. Definitions and catalog composition — author a stable error contract.
2. Typed context and safe disclosure — decide which values can be published.
3. Action contracts — declare direct errors and resolve their closure.
4. Exceptions and occurrences — preserve causes without publishing messages.
5. Results and recoverable diagnostics — inspect individual events and outcomes.
6. Bounded retention — understand omitted history and emergency capacity.
7. HTTP acquisition — preserve transport failures, statuses and 304 semantics.
8. Quotas, effects and journal refusal — distinguish rejected writes and certainty.
9. Scientific findings and optional observers — preserve separate meanings.
10. Authoring and verification — extend the implementation consistently.

## 1. Definitions and catalog composition

`ErrorRef` contains a stable, lowercase, qualified code such as
`http.forbidden`. The code names a semantic condition. Concrete HTTP statuses,
member ordinals, run identities, exception messages and source addresses belong
to qualified context or other typed records. The code cannot contain a dynamic
suffix such as `http.response_failed:403`.

| Contract | Responsibility |
| --- | --- |
| `ErrorDefinition` | Code, category, title, description, owner, context schema, default severity, default retry advice and disclosure. |
| `ErrorRef` | A validated reference to one stable code. |
| `ContextField` | A bounded typed field admitted by one definition. |
| `ErrorCatalog` | An immutable, ordered mapping of codes to definitions, with explicit overlays and reference validation. |
| `DiagnosticContract` | Direct, transitive and system errors resolved for an action or prepared scope, plus dynamic action references. |
| `Diagnostic` | A particular occurrence, identified independently of its code. |

`standard_error_catalog()` returns the common metadata catalog. Its explicit
manifest imports common definitions without importing execution, domains or
optional numerical backends. A selected domain supplies its own `errors`
definitions. `catalog_snapshot()` combines the action, domain and error catalogs,
validates references, and derives the action contracts. `StrategyBox` uses that
snapshot for preparation and execution.

```python
from stratbox.shared.errors import ErrorRef, standard_error_catalog

errors = standard_error_catalog()
forbidden = errors.resolve(ErrorRef("http.forbidden"))
assert forbidden.default_retry.value == "after_access_check"

public_definition = errors.describe("http.forbidden")
validated_context = forbidden.validate_context({"status_code": 403})
```

A catalog rejects duplicate definitions in its constructor, conflicting overlay
definitions and mismatched mapping keys. `with_definitions()` returns a new
catalog; it never mutates a process-wide registry. Identical explicit overlays
can reuse the existing definition. `ErrorCatalog.identity` hashes the complete
metadata, including restricted field declarations, in deterministic code order.
The aggregate `CatalogSnapshot.identity` also covers actions and selected
domains; these two identities have different scopes.

To add an extension error, create an explicit definition, include it in the
catalog snapshot, and use its reference in the action or specialization:

```python
from stratbox.shared.errors import (
    ContextField, ErrorCategory, ErrorDefinition, RetryAdvice,
    standard_error_catalog,
)

invalid_range = ErrorDefinition(
    "example.range_invalid",
    ErrorCategory.INPUT,
    "Invalid range",
    "The requested lower bound exceeds its upper bound.",
    "example.range",
    context_schema={
        "lower": ContextField("int", required=True),
        "upper": ContextField("int", required=True),
    },
    default_retry=RetryAdvice.AFTER_CORRECTION,
)
errors = standard_error_catalog().with_definitions((invalid_range,))
```

Pass this catalog as `errors` when constructing the appropriate
`catalog_snapshot(...)` or `StrategyBox(...)`. Domain-owned definitions are
supplied through `DomainSpec.errors`. Every declared `direct_errors` reference
must resolve during snapshot validation.

## 2. Typed context and safe disclosure

`ContextField` supports booleans, integers, finite numbers, bounded text, opaque
references, enumerations, calendar dates, and small sequences of references or
integers. Its contract can require a field, admit null, restrict enumeration
values, bound string length and item count, or bound numeric values.

Validation distinguishes `bool` from `int`, including numeric enumerations.
Dates normalize to ISO calendar dates. Numeric integers are bounded to 256 bits.
An already normalized ISO date is admitted only when its exact canonical
calendar representation round-trips; re-normalization preserves the value.
Reference fields admit a restricted opaque-name grammar; URLs, path separators
and query strings cannot pass as generic references. A text field is an explicit
authoring decision, not permission to copy an arbitrary exception message.

| Bound | Implemented maximum |
| --- | --- |
| Context fields | 32 |
| One context key | 64 characters |
| One text scalar | 2,048 characters, or a smaller authored bound |
| One scalar sequence | 64 items, or a smaller authored bound |
| Encoded public context | 8,192 bytes |
| One error code | 192 characters |
| One safe message | 2,048 characters |
| Cause references on an occurrence | 32 |

`ErrorDefinition.validate_context()` is a strict authoring and validation API.
It rejects undeclared fields, absent required fields, invalid values and an
oversized context. It returns an immutable public mapping; restricted fields
are excluded.

Runtime normalization has a preservation responsibility as well. It keeps the
original stable code and retains only fields accepted by that definition's
schema and the aggregate byte bound. Unknown, unsafe, restricted or oversized
fields are omitted, and `Diagnostic.omitted_context_fields` reports the
qualification. Missing required fields also contribute to that count. An
invalid context cannot substitute a raw object tree or exception message into
the public occurrence.

`diagnostic_view()` and `error_definition_view()` are explicit projections.
They do not reflect arbitrary runtime attributes. Error occurrences contain no
exception objects, traceback frames, locals, request headers, credentials,
complete request URLs, table payloads or absolute infrastructure paths. Public
`safe_message` comes from authored metadata. `SafeCauseSnapshot` contains the
exception class and, when available, its bounded logical `module:function`
origin.

## 3. Action contracts resolve direct, transitive and system errors

`ActionDefinition.direct_errors` describes failures of that action's own
implementation or composition contract. `CommandSpec.direct_errors` adds the
domain specialization's errors. A recipe's direct errors cover its own
construction and validation; nested action failures enter through the declared
call closure.

Catalog descriptions expose the conservative `possible_transitive_errors` of
permitted nested actions, including recipe alternatives. A prepared
`BoundCommand` or `PreparedScope` carries its resolved `DiagnosticContract`:

- `direct_errors` identifies its own possible failures.
- `transitive_errors` describes the known nested closure.
- `system_errors` is derived from applicable execution responsibilities.
- `dynamic_actions` retains references to branches awaiting expansion.

The executor reads this prepared contract. It does not rebuild a catalog call
graph for each task. Dynamic instances use the ordinary preparation,
instantiation and admission boundaries.

System applicability is composed from explicit execution responsibilities:
lifecycle and mandatory publication, value ports, selected provider capabilities,
budgets, effects, acceptance, Map and Repeat. A namespace prefix never admits
every error in that namespace. Own emissions are checked against the direct and
applicable system partitions. A propagated child occurrence retains its ID and
is represented by the transitive closure; transitive membership cannot authorize
an unrelated new failure emitted by the parent.

Each resolved scope includes the selected domain `CommandSpec`, actual nested
commands and dynamic template contracts. Its contract, target, action stage,
selected output data stages and required obligations participate in plan sealing.
SDK execution also rebinds the submitted declarations against the selected
snapshot before admission, so recalculating a seal cannot authorize a different
method or the removal of a required check or effect.

An undeclared typed failure is retained under its original code and ID. The
executor also retains `diagnostic.contract_violation` with the offending code,
action identity and a cause reference to the original occurrence. This preserves
both the actual failure and the defect in its declaration. An unknown code has
a safe fallback message; it cannot inject its own free-form text. Unexpected
`internal.error` and the contract-violation mechanism are always admitted system
conditions.

A declaration violation does not itself rewrite the real command outcome.
A command that recovered and completed successfully keeps that outcome while
its diagnostics remain visible.

An exact immutable `DiagnosticContract` exposes a computed `fingerprint` over
all four fields, including `dynamic_actions`. Plan sealing uses that content
identity instead of expanding hundreds of reference records into a temporary
tree for each command. The full refs remain available in the contract, portable
codec and SDK pages. Field partitions, counts, order and contents participate in
the digest; it is recomputed on access. Subclasses, mutable values and unexpected
fields fall back to complete structural canonicalization. This identity is a
contract-content fact, not a diagnostic occurrence ID or proof of run authority.

## 4. Typed exceptions become located occurrences

`StratboxError` carries an `ErrorRef`, bounded scalar context, optional cause
references and outcome qualification. Builtin-compatible subclasses distinguish
value, type, key and runtime failures. `OperationFailure` and `ExecutionFailure`
use the same canonical contract and can wrap an existing `Diagnostic` while
preserving its identity.

```python
from stratbox.shared.errors import ErrorRef, StratboxValueError

raise StratboxValueError(
    ErrorRef("http.forbidden"),
    context={"status_code": 403, "stage": "response"},
)
```

Use Python's explicit causal chaining when wrapping a lower-level exception:

```python
from stratbox.shared.errors.failures import ExecutionFailure

try:
    transport_operation()
except TimeoutError as cause:
    raise ExecutionFailure(
        "http.timeout", context={"reason": "timeout", "stage": "body"}
    ) from cause
```

`normalize_exception()` creates a bounded causal sequence with the primary
occurrence last. Ordinary normalization retains at most eight exceptions; an
explicit bound can range from one to 32. It follows `__cause__` or unsuppressed
`__context__`, detects cycles, and preserves safe class/origin snapshots. It
reuses an occurrence already attached to a physical exception, so a repeated
consumer can refer to the same failure instead of inventing a new physical
occurrence. Existing wrappers are deduplicated by diagnostic ID.

`error_code()` reads the typed exception contract, or an explicit code field on
a repository-owned technical exception. It never interprets `str(error)`.
For example, `ValueError("http.forbidden")` becomes `internal.error`; its message
cannot impersonate a typed transport failure. Cancellation and fatal service
cleanup retain their dedicated control-flow paths.

Execution adds an immutable `DiagnosticLocation` containing the available
`action_id`, `intent_id`, `run_id`, `scope_id`, `task_id`, `attempt_id`,
`physical_work_id` and `stage`. Preparation can legitimately have no run or task
identity. A failed dependency or acceptance obligation has its own occurrence
and links back to the responsible task diagnostics.

## 5. Read results and preserve successful recovery

`RunResult.diagnostics` contains typed occurrences. Its ordering is a retained
view, not a promise that every event was persisted. `diagnostic_codes` is a
simple display projection and keeps repeated codes. `diagnostic(id)` resolves
one retained occurrence and raises `KeyError` when it is absent.

```python
from stratbox.shared.errors import diagnostic_view

for occurrence in result.diagnostics:
    print(occurrence.diagnostic_id, occurrence.code, occurrence.location.task_id)
    for cause_id in occurrence.cause_refs:
        try:
            cause = result.diagnostic(cause_id)
        except KeyError:
            continue  # Consult the explicit truncation state and available facts.
        print("cause", cause.code, cause.safe_cause)

public_rows = [diagnostic_view(item) for item in result.diagnostics]
print(result.diagnostics_truncated, result.diagnostics_omitted_count)
```

Fifteen independent forbidden responses produce fifteen IDs even when every
code is `http.forbidden`. Grouping by code is a reporting operation: retain the
count and the underlying IDs. Repeating one retained ID does not create another
occurrence.

`result.require()` raises `ExecutionFailure` for an unsuccessful result. It uses
the root acceptance and required-obligation `failure_refs`, preserving a retained
primary occurrence's ID and causes. An earlier optional failure does not displace
the actual reason the requested result failed. If all primary payloads were
omitted, a bounded unsuccessful-result summary retains the available causal IDs.
Closing a result releases owned outputs; its immutable diagnostics, selected
`error_catalog` and identity metadata remain ordinary inspectable values.

A command can return `CommandCompletion(outputs, outcome, findings)`.
`findings` is a bounded tuple of `ErrorRef` or `Diagnostic`, with a maximum of
1,024 items. String findings and arbitrary objects are rejected. A reference is
normalized at the command boundary; a diagnostic retains its identity and
causes. Findings are retained and checked against the action contract even when
the outcome is `succeeded`.

`CommandContext.diagnostic(error, stage=...)` records an actual recovered
exception at the current execution location. A command can return that same
occurrence in its completion when it should also appear among task findings.
Outcome selection remains the command's acceptance/effect responsibility.

`box.describe_diagnostic(result, occurrence_id)` and `format_diagnostic()` use
that result's exact immutable error catalog. The catalog can differ from the
current default session catalog. Error metadata is never silently replaced by
a newer overlay when formatting a completed run.

Scope failures use the same registration path as command failures. A permanently
failed predicate or obligation is registered once for that scope constraint;
later readiness checks reuse its occurrence. Independently instantiated scopes
and attempts retain independent IDs. Normal registration publishes
`diagnostic.emitted`, including contract-violation occurrences, for journal and
notification consumers. Emergency registration explicitly avoids the failed
mandatory publisher.

## 6. Retention and emergency diagnostics have finite bounds

The run-level `DiagnosticBuffer` bounds both ordinary entries and their encoded
projection bytes. `ExecutionSettings` exposes the ordinary limits:

| Setting or reserve | Default |
| --- | --- |
| `diagnostic_capacity` | 1,024 ordinary occurrences |
| `max_diagnostic_bytes` | 1 MiB of ordinary projected diagnostics |
| Emergency occurrence reserve | 16 occurrences |
| Emergency byte reserve | 64 KiB |

The emergency reserve is separately bounded and exists for failures such as
mandatory-journal refusal, effect acknowledgement persistence and service
failure. The total possible retention is the ordinary budget plus this explicit
reserve. Filling one class does not silently disable the other. A direct
`DiagnosticBuffer` caller can set both reserve bounds.

Rejected retention increments `omitted_count`; `RunResult` exposes it as
`diagnostics_omitted_count` and sets `diagnostics_truncated`. Public context and
cause-chain limits apply before retention. The emergency path does not create
an independent error database or an unbounded retry queue.

Task findings and scope caches keep a compact ID/code reference when the run
buffer omits the payload. They cannot bypass its byte bound by retaining another
copy of the full diagnostic. Scope caches are bounded by admitted graph
constraints and are released on completion. Duplicate retained IDs and recently
omitted IDs are deduplicated; the omitted-ID window is explicitly bounded by
ordinary plus emergency occurrence capacity. It is not a permanent global
ledger of every historical ID.

A cause reference can identify an occurrence outside the retained result view.
Applications must report that limit and use actually available journal facts
when possible. A missing occurrence is not reconstructed from its code. Journal
failure does not promise that omitted facts are durable or replayable.

`MemberOutcome` keeps ordinal, value availability and completion outcome
separate from diagnostics. It carries `diagnostic_refs` and
`diagnostics_omitted_count`; the reference list is bounded to 256 entries.
Strings such as `map.unit:4:failed` are not diagnostic identities.

## 7. HTTP acquisition keeps transport facts exact

Buffered acquisition explicitly distinguishes `HttpResponse` from
`HttpFailure`. Staged acquisition requires `HttpStreamResponse` and handles
`HttpFailure` before reading response attributes. A failure object cannot fall
through to an assumed successful HTTP status or an empty successful material.

| Observation | Stable diagnostic |
| --- | --- |
| HTTP 401 | `http.unauthorized` |
| HTTP 403 | `http.forbidden` |
| HTTP 404 | `http.not_found` |
| HTTP 429 | `http.rate_limited` |
| HTTP 5xx | `http.server_error` |
| Other unsuccessful status | `http.response_failed` |
| Transport timeout | `http.timeout` |
| Connection failure | `http.connection_failed` |
| Response byte limit | `http.response_limit` |
| Malformed provider result | `http.invalid_response` |
| Truncated body | `http.truncated` |
| Transport cancellation | `http.cancelled`, with cancelled outcome |

Transport reason and stage remain typed context. Status failures retain the
exact integer status. A numeric `Retry-After` is bounded to 86,400 seconds.
Response-limit diagnostics preserve observed and allowed bytes where those
values are available. Provider capability, destination, redirect and staging
failures have separate codes.

Status definitions enforce their actual status ranges (for example, 403 for
`http.forbidden` and 500–599 for `http.server_error`). When available, request,
source and issue references connect the occurrence to its input. Unsafe logical
identifiers are represented by an exact-string SHA-256 reference; full request
URLs, credentials and arbitrary object representations never enter the context.

A lightweight functional acquisition provider may explicitly return `bytes`
or `Material`; the adapter marks its synthetic response as provider-reported.
That evidence has the assurance of the provider contract, not independently
observed transport status.

HTTP 304 is a retained-representation validation path. The implementation
checks the original representation, its confirmed retention, acquisition
evidence, validators, Vary semantics and readable bytes. It verifies the bytes
again after the request. A valid 304 can use that retained representation; it
cannot establish an unrelated destination effect.

An unsolicited or unusable 304 triggers at most one unconditional retry.
Another 304 produces `http.retained_body_required`. A 304 body is rejected as
`http.304_body_forbidden`. These rules apply to both buffered and staged routes.
A 404 remains a technical response fact. Source calendars separately determine
whether an absent publication is expected, delayed or missing.

## 8. Quota rejection, effect certainty and journal refusal

Source-state writes raise `SourceStateCapacityExceeded`, a typed exception with
code `source_state.capacity_exhausted`. Context reports `dimension`, `current`,
`required`, `projected` and `limit`. Dimensions distinguish live record count,
live bytes, one record's bytes, archive record count and archive bytes. Checks
precede the committed mutation, preserving atomic rejection. `BudgetExceeded`
also preserves its finite resource dimension and available usage/limit values.

The canonical store distinguishes record capacity and byte capacity. The record
limit reports exact `actual_bytes` when serialization is known. Its bounded
preflight instead reports `observed_minimum_bytes` and `limit_bytes`, making
clear that the scan stopped after proving rejection. Event kind remains safe
context in both cases. Memory and disk apply the same compact fact-size contract.
Immutable evidence and logical payloads have their own admission budgets.

Read bounded diagnostic selectors from compact facts in `box.session.journal`.
When an event carries a `details_ref`, call `box.evidence.fact(fact, max_bytes=...)`
to verify the committed envelope and load the expanded context.

After execution begins, failure to publish a mandatory journal fact sets the
run's journal-failed state and saves the actual primary cause through the
emergency reserve. A separate `journal.publication_failed` occurrence records
the event kind, stage, effect status and cause reference. It does not repeatedly
append its own failure to the broken journal. Before admission/work begins, a
mandatory publication failure can reject the call directly.

Result acceptance depends on mandatory publication. A journal refusal therefore
withholds the affected outputs. External effects retain their independently
known state: an already confirmed receipt stays confirmed even if the subsequent
`effect.settled` fact fails. Unknown effect outcomes retain `reconcile_first`
retry advice.

`EffectReceipt.diagnostic_refs` connects effect outcomes to the actual retained
failures. Acknowledgement persistence failures preserve the external action's
qualification and a causal `effect.acknowledgement_persistence_failed`
occurrence. Durable effect receipts use the explicit `stratbox.effect-receipt/2`
envelope and preserve the reference list. The storage epoch gate rejects
incompatible state instead of guessing old field meanings.

## 9. Scientific findings and optional observer failures

An `Assessment` finding, a source-table `TableDiagnostic`, a SORS reason code,
a selection note and a member outcome can describe scientific qualification or
ordinary domain state. They are not automatically execution failures. A dataset
can be partial because an observed scope is incomplete even though every
requested technical action completed correctly. Keep that scientific evidence
in its typed domain output and apply the output/acceptance contract.

When code raises a typed failure or explicitly returns an execution completion
finding, it enters the canonical runtime diagnostic path. Never infer an error
code by splitting a source note, status string or human-readable finding.

Optional observer delivery is separate from mandatory journal publication.
Observer refusal or queue pressure does not rewrite accepted command outcomes.
`ObserverStatus.diagnostics` contains canonical occurrences for callback
failures, queue overflow and closure. Callback failures include safe normalized
causes; replay coordinates remain in bounded context. The status also reports
failed/dropped counts, history truncation and omitted diagnostics.

The earliest missed coordinate governs replay. An active later delivery cannot
advance that coordinate beyond a previous miss. Optional delivery never starts
an independent unbounded worker lane, and an observer's exception message is
excluded from public health data.

## 10. Authoring and verification

When implementing a new failure condition:

1. Choose one stable code for its semantic meaning and assign its owner.
2. Add one explicit common or domain definition with meaningful category,
   message, retry advice and safe context schema.
3. Add the reference to the owning action or `CommandSpec`. Composition errors
   belong to the recipe; nested failures belong to its permitted call closure.
4. Raise a typed exception with that reference. Wrap actual causes with
   `raise ... from cause`; use bounded context for relevant values.
5. Preserve effect certainty and actual acceptance outcomes independently of
   diagnostic severity or delivery health.
6. Exercise a real preparation/execution path and check the original code, ID,
   task location, safe causes, disclosure and bounded result behavior.

Run the catalog and locator check against a stable source tree with the report
outside the checkout.

```bash
python scripts/qualification_inventory.py --output ../inventory.json --check --qualify-locators
```

The check follows literal alternatives in code arguments. Nested calls have
their own sites, so a stage identifier inside an adapter stays part of that
call. The inventory includes task, scope and scope-parent cycle checks.
Admission reports these as `plan.cycle`, `plan.scope_cycle` and
`plan.scope_parent_cycle`, respectively. For
`processing.canonical_state_mismatch`, an optional `subject` identifies the
mismatched evidence field using a bounded list of names.

Focused verification owners are the shared error-catalog tests and the core
suites for typed diagnostics, HTTP failure diagnostics, journal diagnostic
failure, source-state quota diagnostics and optional observer dispatch. They
cover repeated independent errors, undeclared errors, safe causal chains,
recovered success, strict context schemas, response statuses, buffered/staged
failure preservation, the bounded 304 retry, real journal size rejection and
independent external-effect certainty.

An admission rejection has one `admission.rejected` occurrence containing the
phase, binding reference, bounded reason codes/count, and claims/obligations
identities. Its cause references preserve every admitted independent reason
(at most 32). The raised exception exposes both the full bounded diagnostic
sequence and the structured admission decision. A pre-admission rejection emits
no admitted-work facts and reserves no execution resources.

Related current guides: [execution and admission](core-execution-and-admission.md),
[action notifications](action-notifications.md), and
[effect recovery](effect-recovery-and-stage-events.md).
