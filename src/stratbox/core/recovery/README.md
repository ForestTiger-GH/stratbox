# Coordinated recovery

Recovery composes qualified checkpoints and transfers one local writer after
verifying the exact package, surviving owner history and immutable dependencies.

- [Export](export.py) pauses admission and assembles one verified cut.
- [Verification](verification.py) checks complete bounded package contents.
- [Dependencies](dependencies.py) preserves exact physical and logical references.
- [Restore](restore.py) coordinates owner verification, replay and fencing.
- [Artifact restoration](artifacts.py) uses the common effect protocol for an
  explicitly identified immutable repair occurrence.

Journal, effect and notification owners verify their own checkpoint histories.
See [persistent operating profiles](../../../../docs/current-how/persistent-operating-profile.md)
for the public usage and qualified local environment.
