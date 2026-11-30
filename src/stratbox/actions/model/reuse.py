"""Reuse permission and exact dependency fingerprints."""
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import dataclass
from stratbox.actions.model.immutable import fingerprint

@dataclass(frozen=True, slots=True)
class ReuseContract:
    """Permission to share equivalent physical work.

    A deterministic shared handler must not turn run/task/accepted-occurrence
    identifiers or changing ambient state into result data. Semantic input
    qualification is part of work identity. Physical logical-output policies
    receive neutral qualification ports and bind consumer evidence afterward.
    """
    deterministic: bool = True
    shareable: bool = True
    completed: bool = True
    mutation: str = 'immutable'
    observation_scoped: bool = False

    def __post_init__(self):
        if self.mutation not in {'immutable','isolated','exclusive'}:
            raise StratboxValueError('reuse.invalid_mutation')
        if any(type(getattr(self,name)) is not bool for name in
               ('deterministic','shareable','completed','observation_scoped')):
            raise StratboxTypeError('reuse.boolean_policy_required')

    @property
    def inflight_eligible(self):
        return self.shareable and (self.deterministic or self.observation_scoped) and self.mutation != 'exclusive'

    @property
    def completed_eligible(self):
        return self.inflight_eligible and self.completed
