# Coordinated recovery

Recovery composes qualified checkpoints and transfers one local writer after
verifying the exact package, surviving owner history and immutable dependencies.

- [Export](export.py) pauses admission and assembles one verified cut.
- [Verification](verification.py) checks complete bounded package contents.
  It holds canonical ledger and source snapshots together and validates every
  retained projection binding against its immutable accepted or observation proof.
- [Owner validation](owner_validation.py) independently checks receipt counters,
  pending intents and cross-owner delivery obligations in read-only snapshots.
- [Dependencies](dependencies.py) preserves exact physical and logical references.
- [Restore](restore.py) coordinates owner verification, replay and fencing.
- [Artifact restoration](artifacts.py) uses the common effect protocol for an
  explicitly identified immutable repair occurrence.

Journal, effect and notification owners verify their own checkpoint histories.
Recovery v4 contains the canonical ledger, immutable evidence closure,
normalized projection and exact payload codec requirements. Packages declare
their storage epoch and external provider requirements;
old package formats fail closed before destination publication.
Journal markers declare any required shared-proof encoding feature. Recovery
preserves that marker, and readers reject unsupported features before writable
access. Exact scientific values and proof authority survive shared storage.
See [persistent operating profiles](../../../../docs/current-how/persistent-operating-profile.md)
for the public usage and qualified local environment.
