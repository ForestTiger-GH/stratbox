# Runtime providers and optional dependencies

Runtime bindings select technical implementations by declared role and readiness.
[Provider contracts](capabilities.py) own that selection boundary;
[provider discovery](discovery.py) loads configured implementations;
[local composition](providers.py) supplies the default technical adapters.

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

[Operating profiles](profiles/) own durable local resources and one execution
service. [Maintenance](maintenance.py) applies capacity admission and coordinates
bounded retention work across independently owned state.

See [the SDK](../../sdk/) for supplying providers to an execution service.
