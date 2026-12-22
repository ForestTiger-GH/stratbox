# Host API generation 2

Use `from stratbox import extensions as api` and call
`api.require_interface(2, {"directory", "notebook", "history"})` before binding
a host. Request only the capabilities you need. The distribution version
identifies a build. Approve the exact build and dependency set separately.

| Capability | Consumer contract |
| --- | --- |
| http | HttpsRoute, RequestsTransport, RoutedTransport and request/response types |
| directory | SharedRoot with a fresh context manager per connection and stable scope_id |
| binding | RootRequest, bind_local, ObjectGrant for a single authorized resource |
| notebook | install_location_resolver at startup, open_client per task |
| history | DataSpace.saved_runs, open_result and explicit publication |
| settings | One launch file, scoped field reads and safe launch diagnostics |
| secrets | SecretProvider and per-session ownership through Providers |
| delivery | TransferIntent, TransferPayload, HandoffEvidence and byte identity |
| styles | ExcelStylesRegistry and immutable style definitions |

Use one default `stratbox.runtime` factory per environment. Resolve addresses in
the host, keep credentials outside notebook options, and close every session.
Only public relative paths cross the directory interface. See [shared data](SHARED_DATA.md).
Changes to internal modules must retain these exports and their semantics for
generation 2. Adding optional functionality may add a capability. Removing a
contract or changing its required arguments requires a new generation.

## Shared settings capability

Generation 2 consumers can request `settings` and import `selected_settings`,
`resolve_settings`, `bind_settings`, `read_settings` and `LaunchError` from
`stratbox.extensions`. The bound descriptor carries a file identity and
timestamps. Reuse it for each provider, requesting only its own field names.
A missing selection differs from a bound search that found no file.
Only use managed reads after validating the host policy and its explicit
file. Supply fixed public hints to `LaunchError`. Keep private details,
paths and raw exception text out of diagnostics.
