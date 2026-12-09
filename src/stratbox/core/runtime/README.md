# Runtime providers and optional dependencies

[Runtime configuration](configuration.py) records the settings and supplied
roles for one environment. [Runtime activation](activation.py) owns the
resolved adapters and gives execution stable references to the selected roles.
[Provider contracts](capabilities.py) describe readiness and guarantees.
[Discovery](discovery.py) caches factory metadata. Each activation that needs
an installed factory opens its own bundle. [Local defaults](providers.py)
open adapters by role. Explicit providers remain under the caller's ownership.

[Scoped access](access.py) exposes the declared role's public method contract to
each command occurrence. Read methods remain available within that binding.
Mutation methods require a live Effects grant for the same occurrence, effect
kind, destination and admitted intent. [Argument binding](grants.py) also checks
conditional revisions, notification channel/intent identity and dataset content.
Commands use qualified staged or conditional storage operations; unconditional
host writer methods remain outside command access. Staged bytes are hashed as
they are written and must match the admitted identity before commit.
Conditional move/remove fallbacks also require the source-parent guard to remain
active on that exact scoped provider and effect lease. Guard exit and owner
finalization revoke that authority, including exceptional exits.

The effect owner reserves each resource before its provider factory runs and
finalizes remaining resources before receipt settlement. Finished or retried
claims cannot revive retained writers. One resource lock covers entry, staged
I/O, commit and finalization. Complete mutations retain a bounded reservation
until their physical return, including idempotent reconciliation calls. Helper
threads cannot move physical completion beyond receipt settlement; these waits
hold no execution or effect-owner locks. Conditional fallback calls also hold
the matching directory guard's resource lock until they return.
Ordinary private attribute access cannot
unwrap the provider, manager, stage or stream. HTTP entry points accept typed
read requests, including explicitly qualified read-only POST requests. Provider
selection and immutable scope metadata stay separate from command access.

Built-in role contracts keep their fixed meaning. Additional provider roles can
declare a `ProviderAccess` contract containing read methods, mutation methods and
their effect kinds. These additional operations return detached portable data,
so an adapter result cannot carry an untracked writer. Only explicitly declared idempotent acknowledgement methods
can use a reconciliation lease; notification delivery requires a fresh admitted
delivery claim. These contracts delimit trusted adapter operations within the
application; they do not provide isolation from arbitrary Python code.

Optional numerical and format libraries are loaded through
[dependency admission](dependencies.py) at the operation that needs them.
Applications configure providers and their environment; domain catalogs retain
only source facts and method settings.

[Operating profiles](profiles/) own durable local resources and attach one
execution service to their activation. [Maintenance](maintenance.py) applies
capacity admission and coordinates bounded retention across state owners.

See [the SDK](../../sdk/) for supplying providers to an execution service.
