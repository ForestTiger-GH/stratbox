"""Explicit work reuse permissions and authored dependencies."""
from dataclasses import dataclass
from typing import Literal

from stratbox.shared.errors import StratboxTypeError, StratboxValueError


@dataclass(frozen=True, slots=True)
class WorkDependency:
    """An exact input, setting, parameter or shipped rule revision."""

    name: str
    kind: Literal['input', 'setting', 'parameter', 'revision']
    ref: str

    def __post_init__(self):
        if (type(self.name) is not str or not self.name.strip() or len(self.name) > 128
                or type(self.ref) is not str or not self.ref.strip() or len(self.ref) > 256
                or type(self.kind) is not str or self.kind not in {'input', 'setting', 'parameter', 'revision'}):
            raise StratboxValueError('reuse.invalid_dependency')


@dataclass(frozen=True, slots=True)
class ReuseContract:
    """Permission to share equivalent physical work.

    A deterministic shared handler must not turn run/task/accepted-occurrence
    identifiers or changing ambient state into result data. Semantic input
    qualification is part of work identity. Physical logical-output policies
    receive neutral qualification ports and bind consumer evidence afterward.
    """
    deterministic: bool = False
    shareable: bool = False
    completed: bool = False
    mutation: str = 'immutable'
    observation_scoped: bool = False

    def __post_init__(self):
        if type(self.mutation) is not str or self.mutation not in {'immutable', 'isolated', 'exclusive'}:
            raise StratboxValueError('reuse.invalid_mutation')
        if any(type(flag) is not bool for flag in
               (self.deterministic, self.shareable, self.completed, self.observation_scoped)):
            raise StratboxTypeError('reuse.boolean_policy_required')
        if (self.shareable and not (self.deterministic or self.observation_scoped)
                or self.observation_scoped and (not self.shareable or self.deterministic)
                or self.completed and (not self.shareable or not self.deterministic)):
            raise StratboxValueError('reuse.inconsistent_policy')

    @classmethod
    def deterministic_work(cls, *, completed: bool = False, mutation: str = 'immutable') -> 'ReuseContract':
        """Allow sharing live deterministic work and optionally its completion."""
        return cls(deterministic=True, shareable=True, completed=completed, mutation=mutation)

    @classmethod
    def observation(cls, *, mutation: str = 'immutable') -> 'ReuseContract':
        """Allow joining live work within the same observation."""
        return cls(shareable=True, mutation=mutation, observation_scoped=True)

    @property
    def inflight_eligible(self) -> bool:
        return self.shareable and (self.deterministic or self.observation_scoped) and self.mutation != 'exclusive'

    @property
    def completed_eligible(self) -> bool:
        return self.inflight_eligible and self.completed


def validate_command_reuse(reuse: ReuseContract, effects: frozenset[str], *, settlement_only: bool) -> None:
    if not isinstance(reuse, ReuseContract):
        raise StratboxTypeError('reuse.contract_required')
    if reuse.inflight_eligible and (settlement_only or effects and (
            not reuse.observation_scoped or not effects <= {'network.read', 'network.receive'})):
        raise StratboxValueError('reuse.incompatible_effects')
