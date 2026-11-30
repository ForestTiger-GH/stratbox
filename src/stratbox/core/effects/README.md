# Authoritative effects

Effects owns exact external-action claims, receipt certainty and reconciliation.
[Execution](execution.py) accepts immutable [bound occurrence ports](contracts.py)
and calls providers outside coordinator and effect-state locks. Logical scope
acceptance remains in the execution owner.

- [Evidence](evidence.py) qualifies direct results and exact occurrence lookups.
- [State](state/) owns bounded receipt caching, persistent claims, retention,
  checkpoint verification and closed-namespace fencing.
- [Reconciliation](reconciliation.py) settles uncertainty without creating a new
  mutation grant.

An unknown receipt keeps its occurrence identity. Confirmed evidence survives a
later journal failure; a mandatory fact is a separate acceptance obligation.

An active grant records the exact immutable resource and intent for one claim
activation. Provider resources register bounded finalizers with that owner.
Action completion revokes new mutation access and finishes those resources
outside state locks before evidence admission or receipt persistence. A cleanup
failure therefore leaves uncertainty visible instead of publishing confirmation
while buffered mutation remains outside the occurrence.
