"""Goal constraints carried from a request to every actual execution boundary."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class ExecutionConstraints:
    """Caller restrictions within the effects declared by an action.

    ``None`` admits the action's declared effect envelope. Empty effects request
    read-only work. Destination scopes are exact logical resource names or
    slash-delimited subtrees; provider credentials never belong here.
    """
    allowed_effects: frozenset[str] | None = None
    destination_scopes: tuple[str, ...] = ()
    allow_replacement: bool = True
    allow_deletion: bool = True

    def __post_init__(self):
        if self.allowed_effects is not None:
            if not isinstance(self.allowed_effects, (tuple, list, set, frozenset)):
                raise StratboxTypeError('intent.effects_invalid')
            values = frozenset(self.allowed_effects)
            if any(not isinstance(value, str) or not value for value in values):
                raise StratboxValueError('intent.effects_invalid')
            object.__setattr__(self, 'allowed_effects', values)
        if not isinstance(self.destination_scopes, (tuple, list, set, frozenset)):
            raise StratboxTypeError('intent.destination_scopes_invalid')
        values = tuple(self.destination_scopes)
        if any(not isinstance(value, str) or not value or len(value) > 2048 for value in values):
            raise StratboxValueError('intent.destination_scopes_invalid')
        if any(type(value) is not bool for value in (self.allow_replacement, self.allow_deletion)):
            raise StratboxTypeError('intent.effect_policy_invalid')
        object.__setattr__(self, 'destination_scopes', tuple(sorted(set(values))))

    def permits_destination(self, resource):
        if not self.destination_scopes:
            return True
        if not isinstance(resource, str):
            return False
        resource = resource.replace('\\', '/')
        if any(part in {'.', '..'} for part in resource.split('/')) or '\x00' in resource:
            return False
        return any(resource == scope.replace('\\', '/')
                   or resource.startswith(scope.replace('\\', '/').rstrip('/') + '/')
                   for scope in self.destination_scopes)
