"""Denominators and controls for independently selected statistical tables."""
from dataclasses import dataclass

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.errors import StratboxValueError


def identifiers(values, *, required=False):
    """Freeze explicit ordered names without splitting a single string."""
    if (type(values) not in (tuple, list) or (required and not values)
            or any(type(value) is not str or not value.strip() for value in values)
            or len(set(values)) != len(values)):
        raise StratboxValueError('statistics.invalid_names')
    return tuple(values)


@dataclass(frozen=True, slots=True)
class StatisticalCoverage:
    """A closed scope accounts for each requested coordinate exactly once.

    Exclusions are outside the request. Controls prove checks separately and
    never expand the primary selection. An unresolved control stays pending.
    """
    __semantic_type_id__ = 'statistics.coverage'
    scope: str
    expected: tuple[str, ...] | None = None
    observed: tuple[str, ...] = ()
    missing: tuple[str, ...] = ()
    disputed: tuple[str, ...] = ()
    withheld: tuple[str, ...] = ()
    excluded: tuple[str, ...] = ()
    unavailable: tuple[str, ...] = ()
    controls: tuple[str, ...] = ()
    eligible_uses: tuple[str, ...] = ('source',)
    pending_controls: tuple[str, ...] = ()

    def __post_init__(self):
        identifiers((self.scope,))
        outcomes = ('observed', 'missing', 'disputed', 'withheld', 'unavailable')
        for field in (*outcomes, 'excluded', 'controls', 'pending_controls', 'eligible_uses'):
            object.__setattr__(self, field, tuple(sorted(identifiers(getattr(self, field)))))
        accounted = tuple(item for name in outcomes for item in getattr(self, name))
        if (len(set(accounted)) != len(accounted) or set(accounted).intersection(self.excluded)
                or set(self.controls).intersection(self.pending_controls)):
            raise StratboxValueError('statistics.coverage_conflict')
        if self.expected is not None:
            object.__setattr__(self, 'expected', tuple(sorted(identifiers(self.expected))))
            if set(accounted) != set(self.expected):
                raise StratboxValueError('statistics.coverage_conflict')

    @property
    def complete(self):
        return self.expected is not None and self.expected == self.observed and not self.pending_controls

    @property
    def identity(self):
        return fingerprint(self)

    def supports(self, members, *, use, controls=()):
        """A subset can be qualified even when the publication is open."""
        return (use in self.eligible_uses
                and set(identifiers(members, required=True)) <= set(self.observed)
                and set(identifiers(controls)) <= set(self.controls))
