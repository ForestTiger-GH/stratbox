# Shared transport and source requests

Domain request methods return explicit `RequestSpec` values: URL, HTTP method, headers or form data, source attribution, response limit and observation scope. The technical fetch command owns transport. Read-only POST requests remain distinguishable from mutations.

Equivalent transport work can be shared within its declared observation scope. The physical body remains separate from each consumer's source attribution. Future update checks perform a new observation; completed scientific computation reuse does not make an old HTTP response fresh.

Transport providers enforce actual byte and time limits. Received bytes, status and observation evidence are recorded separately from successful source interpretation. Source selection and domain validation still run on their own logical scopes.

Standard fetch and receive commands use the scoped `http` role selected by
their runtime. Direct low-level calls to `exchange()` and `exchange_into()`
require an explicit `transport=`. An admitted request without a transport
returns `HttpFailure("capability_missing", "admission")`. The caller owns a
direct transport and closes it after outstanding exchanges finish.

For large retained originals, `command.material.receive` uses a streaming transport and content staging. `operation.material.receive` composes request preparation with this explicit network/storage action. Acknowledged reception returns an immutable reference and exact fetch evidence. A lost staged-commit acknowledgement keeps the intent and expected bytes for reconciliation after restart.

## Selecting a provider for a managed request

```python
from stratbox.core.runtime import ProviderPolicy
from stratbox.sdk import DataSpace

policy = ProviderPolicy(http="routed_only")
with DataSpace.open("workspace", provider_policy=policy) as space:
    plan = space.prepare("operation.series.acquire", target="cbr.service_network.bank_offices")
    review = space.preflight(plan, discover=False)
    print(review.http_readiness, review.counts)
```

A deferred role is resolved when a request actually needs it. The optional
`stratbox.runtime` group accepts one `default` entry point returning a
`Providers` declaration. An omitted role permits a policy-approved default.
Explicit `None` disables the role. A failed factory or a conflicting entry
point stops selection. Use `LazyProvider` to open independent resources only
on demand. A caller owns its explicitly supplied objects. One space owns the
discovered pool across previews, submissions, batch children and analyses.

The default HTTP policy is `auto`. The `routed_only` policy requires a ready
binding with a stable scope and a routed capability. Every exchange must
match the described route. Local reads, offline work and rebuilds can run
without a transport. The managed writer reserves its file store, state and
dataset roles. Pass external destinations explicitly to a transfer. Place
the working directory on persistent local storage.

## Rechecking retained originals

Use `reuse="validate"` to recheck eligible resources. A conditional GET
requires a matching representation, route, scope, request and verified
bytes. Enable `conditional_get=True` only for routes that support validators.
Otherwise a fresh response is required. An accepted 304 creates a new
observation for an existing material. The index and its attachments have
independent identities. A provider with buffered reads alone cannot perform
a streaming receive.

Inspect `space.audit_observations()` before using
`space.audit_observations(apply=True)` to repair a missing local index
from verified acquisition evidence. The index is a projection. An arbitrary
file with the same name supplies no observation authority.

Banking workbooks include the effective preset in both product reuse keys.
Changing another preset leaves the selected workbook reusable. A historical
run retains its issued workbook.

## Downloads and recoverable handoff

The context returned by `space.offer(...)` owns temporary transfer bytes.
A ZIP leaves the data hierarchy unchanged. Save the attempt ID and an
independent persistent journal before sending. Use
`space.transfer_plan(destination, journal=journal, attempt_id=attempt_id)`
to recover a frozen selection after restart. A recipient must acknowledge
the requested level, content and scope. Check unknown outcomes with the
recipient before retrying. A prepared download alone proves no receipt.
