# Error contracts and occurrences

This package owns immutable error definitions, bounded typed context,
canonical diagnostic occurrences and explicit public projections. Common
metadata stays independent of runtime and optional scientific backends;
domains contribute their definitions through catalog composition.

Use `ErrorRef` and `StratboxError` when raising a declared failure. Execution
adds occurrence identity, location and causal references through the same
contract. Scientific assessment findings keep their separate domain meaning.

See the archived [typed errors and diagnostics guide](../../../../docs_old/2.0/current-how/typed-errors-and-diagnostics.md)
for authoring, catalog overlays, disclosure, result inspection and retention.
