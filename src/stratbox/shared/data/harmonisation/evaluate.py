"""One deterministic column evaluation per property and native occurrence."""
from dataclasses import replace
from decimal import Decimal
from fractions import Fraction

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import identifiers
from stratbox.shared.data.datasets.statistical import StatisticalTable
from stratbox.shared.data.harmonisation.proof import PropertyReceipt, exact, positive_scale
from stratbox.shared.data.space.statistical_csv import validate_table
from stratbox.shared.errors import StratboxValueError


def convert(value, unit, scale, target_unit, target_scale):
    """Preserve exact counts. A non-terminating result requires a different, explicit policy."""
    if unit != target_unit or not exact(value):
        raise StratboxValueError('statistics.invalid_quantity')
    if scale == target_scale:
        positive_scale(scale)
        return value
    ratio = Fraction(value) * Fraction(positive_scale(scale)) / Fraction(positive_scale(target_scale))
    n, d = ratio.numerator, ratio.denominator
    if d == 1:
        return n
    places = 0
    while d != 1 and places < 4096:
        if d % 2 == 0:
            n, d = n * 5, d // 2
        elif d % 5 == 0:
            n, d = n * 2, d // 5
        else:
            raise StratboxValueError('statistics.invalid_quantity')
        places += 1
    if d != 1:
        raise StratboxValueError('statistics.invalid_quantity')
    return Decimal((int(n < 0), Decimal(abs(n)).as_tuple().digits, -places))


def basis(table):
    if type(table) is not StatisticalTable or table.kind == 'derived':
        raise StratboxValueError('statistics.native_basis_required')
    validate_table(table)
    return table if table.kind == 'native' else replace(
        table, kind='native', additions={}, receipts=(), native_identity='')


def closure(rules, properties):
    """Stable independent of caller order. Reject cycles even for direct use."""
    todo = list(identifiers(properties, required=True))
    needed = set()
    while todo:
        key = todo.pop()
        if key not in rules:
            raise StratboxValueError('statistics.unknown_rule')
        if key not in needed:
            needed.add(key)
            todo.extend(rules[key].prerequisites)
    ordered = []
    while needed:
        ready = sorted(k for k in needed if not needed.intersection(rules[k].prerequisites))
        if not ready:
            raise StratboxValueError('statistics.cycle')
        ordered.extend(ready)
        needed.difference_update(ready)
    return tuple(ordered)


def apply(table, rules, properties, *, describe, produce):
    """Bind the proof to actual dependency outputs. A changed parent invalidates its children."""
    native = basis(table)
    identity = native.identity
    previous = {item.property_id: item for item in table.receipts}
    wanted = tuple(dict.fromkeys((*identifiers(properties, required=True), *previous)))
    additions, receipts = {}, {}
    for key in closure(rules, wanted):
        rule = rules[key]
        context = describe(native, rule)
        parents = {name: receipts[name].identity for name in rule.prerequisites}
        args = dict(native_identity=identity, subset=native.coverage.scope, property_id=key,
                    method_digest=rule.identity, coverage_identity=native.coverage.identity,
                    prerequisites=parents, **context)
        old = previous.get(key)
        if old is not None and all(getattr(old, name) == value for name, value in args.items()):
            additions[key], receipts[key] = table.additions[key], old
            continue
        column = tuple(produce(native, rule, {name: additions[name] for name in parents}))
        if len(column) != len(native.rows):
            raise StratboxValueError('statistics.receipt_mismatch')
        additions[key] = column
        receipts[key] = PropertyReceipt(output_identity=fingerprint(column), **args)
    result = replace(native, kind='aligned' if 'comparable' in additions else 'enriched',
                     native_identity=identity, additions=additions, receipts=tuple(receipts.values()))
    return table if result == table else result
