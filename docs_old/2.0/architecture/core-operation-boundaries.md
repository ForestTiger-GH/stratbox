# Technical command boundaries

A standard command has explicit input and output ports, resource demands, provider requirements, effects, reuse policy and acceptance. Its bound method receives typed inputs, narrow settings and `CommandContext`. Interpretation performs no implicit acquisition, storage or notification.

An operation exposes a reusable local transformation. A scenario defines a complete purpose with required checks and effects. A cascade coordinates independent scenarios. All four callable kinds are prepared into one plan representation and use `core.execution.service.ExecutionService`.

Source-neutral standard definitions live in `actions`; publisher specializations live in domain command maps. The executor contains no source-specific command dispatch.

`CommandContext` contains invocation identity, resource accounting and scoped
callable ports. Its provider view exposes only declared operations. Mutation
requires a matching live effect grant, exact resource and admitted intent;
staged writers are finalized before that grant settles. Capturing a provider
method or stream does not extend mutation authority beyond the occurrence.

`LogicalOutputPolicy` is a finite authored contract for physical reuse and
logical attribution. Bound plans seal it together with trusted domain-method
selection. The work and acceptance owners consume that declaration, so adding
another supported command does not require branching on its action ID in the
coordinator. Domain-specialized methods preserve their exact settings, target
and parameter identity.
