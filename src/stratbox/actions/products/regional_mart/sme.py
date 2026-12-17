"""Reconcile one register row without ever imputing a missing component."""

_SIZES = ('micro', 'mini', 'normal')
_SUMS = {
    **{f'cnt_{kind}_total': tuple(f'cnt_{kind}_{size}' for size in _SIZES) for kind in ('ul', 'ip')},
    **{f'all_{size}': (f'cnt_ul_{size}', f'cnt_ip_{size}') for size in _SIZES},
    'cnt_total': ('cnt_ul_total', 'cnt_ip_total'),
}
_SIX = _SUMS['cnt_ul_total'] + _SUMS['cnt_ip_total']


def reconcile(values):
    """Check all independent identities on integer counts, including the direct six-way sum."""
    derived, checks = {}, {}
    known = dict(values)
    for key, members in _SUMS.items():
        if not all(name in known for name in members):
            checks[key] = 'unverified'
            continue
        value = sum(known[name] for name in members)
        if key in values:
            if values[key] != value:
                raise ValueError(f'Inconsistent SME register counters for {key}.')
            checks[key] = 'verified'
        else:
            derived[key] = value, members
            checks[key] = 'derived'
            known[key] = value
    checks['total_from_six'] = 'unverified'
    if all(name in values for name in _SIX) and 'cnt_total' in values:
        if sum(values[name] for name in _SIX) != values['cnt_total']:
            raise ValueError('Inconsistent SME register counters for all six components.')
        checks['total_from_six'] = 'verified'
    return derived, checks
