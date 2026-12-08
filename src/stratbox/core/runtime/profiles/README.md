# Operating profiles

[OperatingProfile](local.py) owns local provider construction, state handles,
schema admission, writer exclusion and one lazily constructed execution service.
The profile opens and closes one [State & Evidence store](../../storage/evidence/)
and exposes its Journal view for history.
[PersistentLimits](contracts.py) supplies explicit capacity and reserve settings.
[MaintenancePolicy](contracts.py) binds one finite projection, canonical
retirement and journal-pruning request. Canonical retirement uses a preview
identity and rechecks scientific, observation and pending external obligations.

The [SDK profile](../../../sdk/profile.py) composes its catalog facade around
that same service. [Maintenance](../maintenance.py) coordinates bounded
projection, receipt and journal work while each state owner keeps its own
retention algorithm.
