# Runtime providers and optional dependencies

Runtime bindings select technical implementations by declared role and readiness.
[Provider contracts](capabilities.py) own that selection boundary;
[provider discovery](discovery.py) loads configured implementations;
[local composition](providers.py) supplies the default technical adapters.

[Scoped access](access.py) exposes the declared role's public method contract to
each command occurrence. Read methods remain available within that binding.
Mutation methods require a live Effects claim for the same occurrence and effect
kind. Returned writers and staged commits retain the exact claim activation, so
a finished claim or a later retry cannot authorize a retained handle. Provider
selection and immutable scope metadata stay separate from command access.

Built-in role contracts keep their fixed meaning. Additional provider roles can
declare a `ProviderAccess` contract containing read methods, mutation methods and
their effect kinds. Only explicitly declared idempotent acknowledgement methods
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
