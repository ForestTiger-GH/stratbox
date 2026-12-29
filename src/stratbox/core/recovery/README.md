# Coordinated recovery

Recovery composes qualified checkpoints and transfers one local writer after
verifying the exact package, surviving owner history and immutable dependencies.

- [Export](export.py) pauses admission and assembles one verified cut.
- [Verification](verification.py) checks complete bounded package contents.
  It holds the canonical store and Source State snapshots together and verifies
  retained projection bindings against immutable acceptance or observation proofs.
- [Owner validation](owner_validation.py) independently checks receipt counters,
  pending intents, product proofs and cross-owner delivery obligations in read-only
  snapshots. It uses Journal for retained positions and Evidence for group members.
- [Dependencies](dependencies.py) preserves exact physical and logical references.
- [Restore](restore.py) coordinates owner verification, replay and fencing. It
  transfers the open `store` and providers to the caller.
- [Artifact restoration](artifacts.py) uses the common effect protocol for an
  explicitly identified immutable repair occurrence.

The State & Evidence owner verifies and replays its own checkpoint history.
The `journal/` block in recovery v4 holds its ledger, fact stream, immutable
evidence closure, storage marker and payload codec requirements. Source State,
Effects and Notifications provide their own snapshots.
See [persistent operating profiles](../../../../docs_old/2.0/current-how/persistent-operating-profile.md)
for the public usage and qualified local environment.
