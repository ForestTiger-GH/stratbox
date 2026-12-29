"""Arithmetic of one SME register observation, independent of delivery or presentation."""
from dataclasses import dataclass
from typing import Mapping


_SIZES = ('micro', 'mini', 'normal')
_SUMS = {
    **{f'cnt_{kind}_total': tuple(f'cnt_{kind}_{size}' for size in _SIZES) for kind in ('ul', 'ip')},
    **{f'all_{size}': (f'cnt_ul_{size}', f'cnt_ip_{size}') for size in _SIZES},
    'cnt_total': ('cnt_ul_total', 'cnt_ip_total'),
}
_SIX = _SUMS['cnt_ul_total'] + _SUMS['cnt_ip_total']


@dataclass(frozen=True, slots=True)
class CounterCheck:
    identity: str
    target: str
    status: str
    operands: tuple[tuple[str, int | None, str], ...]
    candidate: int | None
    published: int | None
    basis: str


def reconcile(values: Mapping[str, int], *, protected=()) -> tuple[CounterCheck, ...]:
    """Report each identity independently. Never infer a component from an aggregate."""
    protected = set(protected)
    if protected.intersection(values) or any(type(n) is not int or n < 0 for n in values.values()):
        raise ValueError('Expected disjoint published counts and protected fields.')
    known = dict(values)
    checks = []
    for identity, members in (*_SUMS.items(), ('total_from_six', _SIX)):
        direct = identity == 'total_from_six'
        target = 'cnt_total' if direct else identity
        source = values if direct else known
        operands = tuple((name, source.get(name),
                          'published' if name in values else 'derived' if name in source else
                          'withheld' if name in protected else 'missing') for name in members)
        actual = values.get(target)
        candidate = None
        if target in protected:
            status = 'withheld'
        elif not all(name in source for name in members):
            status = 'unverified'
        else:
            candidate = sum(source[name] for name in members)
            if actual is not None:
                status = 'verified' if candidate == actual else 'conflict'
            elif direct:
                # A cross-check of a published grand total does not create another subtotal.
                status = 'unverified'
            else:
                status = 'derived'
                known[target] = candidate
        checks.append(CounterCheck(identity, target, status, operands, candidate, actual,
                                   'direct_six' if direct else 'sum'))
    return tuple(checks)


def require_consistent(values, *, protected=()):
    checks = reconcile(values, protected=protected)
    for check in checks:
        if check.status == 'conflict':
            raise ValueError(f'Inconsistent SME register counters for {check.identity}.')
    return checks


def eligible_subtotal(check, member, group, profile):
    """Share the exact derivation guard between standalone calculations and period views."""
    from stratbox.domains.russia.fns.common.bindings import OPERANDS

    return (check.status == 'derived' and member in OPERANDS and member not in group
            and (member not in ('M02', 'M03') or profile == 'R4')
            and all(name in group and group[name]['value_status'] == 'reported'
                    for name in OPERANDS[member]))
