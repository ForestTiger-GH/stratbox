# Plugins and provider startup

For Stratbox `26.1229.1437`, [choose how the session will find a provider](01-Discovery-and-activation/01-Current-provider-discovery.md) before opening the first client. The guide covers the public Python interface and trusted source packages.

- [Count packages and factory declarations](01-Discovery-and-activation/01-Current-provider-discovery.md#2-which-candidates-count) when two locations appear to supply the same thing.
- [Identify the notebook or application path](01-Discovery-and-activation/01-Current-provider-discovery.md#3-which-path-is-active) before adding a startup call.
- [Explain an empty result](01-Discovery-and-activation/01-Current-provider-discovery.md#4-why-did-an-empty-lookup-block-startup) when a later choice gives `provider.binding_conflict`.
- [Find the last completed step](01-Discovery-and-activation/01-Current-provider-discovery.md#5-how-far-did-activation-get) and [recover after a change](01-Discovery-and-activation/01-Current-provider-discovery.md#6-recovery-after-a-conflict) without assuming that earlier effects were reversed.
- [Read a provider operation check](01-Discovery-and-activation/02-Current-provider-operation-checks.md) when the HTTP role is ready but the report shows `http.streaming_provider_required`.
