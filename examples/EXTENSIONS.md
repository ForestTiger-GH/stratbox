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
| secrets | SecretProvider and per-session ownership through Providers |
| delivery | TransferIntent, TransferPayload, HandoffEvidence and byte identity |
| styles | ExcelStylesRegistry and immutable style definitions |

Use one default `stratbox.runtime` factory per environment. Resolve addresses in
the host, keep credentials outside notebook options, and close every session.
Only public relative paths cross the directory interface. See [shared data](SHARED_DATA.md).
Changes to internal modules must retain these exports and their semantics for
generation 2. Adding optional functionality may add a capability. Removing a
contract or changing its required arguments requires a new generation.
