# Standard action language

This package owns commands, operations, scenarios and cascades. A command declares
an action's ports, typed parameters, owned error refs, acceptance, resource demands,
providers, effects and reuse policy. Individual modules own definitions; explicit
manifests assemble the catalog. Local recipes declare their finite call envelopes. The other callable kinds compose these actions into purposeful graphs.

Use the [model](model/) when authoring contracts, the [catalog](catalog/) to
resolve standard definitions and domain records, and [preparation](preparation/)
to bind methods and select the required graph closure. The resulting
[plan](plan/) retains logical acceptance scopes alongside executable work.

The [route](route/) defines processing roles and legal transitions. Publisher
facts and scientific methods come from [domains](../domains/); the
[execution service](../core/execution/) runs an already prepared plan.

See [composition](../../../docs_old/2.0/current-how/executable-composition.md) and
[action execution](../../../docs_old/2.0/architecture/action-execution.md).

See [Actions and fundamental contracts](../../../docs_old/2.0/current-how/actions-and-fundamental-contracts.md)
for coherent catalog snapshots, normalized intents, sealed plans and actual admission.
