"""Like-for-like principal controls and exact unreduced operands for overdue shares."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction

from stratbox.domains.russia.cbr.common.workbooks import BOOKS
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalCoverage, StatisticalTable
from stratbox.shared.data.space.statistical_csv import register_formula_verifier


PROFILE = RecordProfile('cbr.overdue_share', 'derived', 'cbr.overdue_share.v1',
    ('coordinate', 'period', 'subject', 'activity', 'unit', 'scale', 'value_status',
     'value', 'operands', 'evidence_ref'), ('coordinate',), ('value',), 'value_status',
    ('parents', 'origin', 'method', 'definition', 'operands'), 'statistical_csv', 'statistical_csv',
    'exact', ('source', 'regional'), formulas=(('share', 'overdue', 'debt', 'half_even_18'),))


def grain(row):
    dims = dict(row['dimensions'])
    subject = dims.get('source_hierarchy', row['subject'])
    activity = row['metric'] if row['subject_namespace'] == 'cbr.published_region' else dims.get('source_activity', '')
    return subject, activity, row['period'], row['unit'], row['scale'], row['perimeter']


def _matched_grain(row):
    from stratbox.domains.russia.cbr.methods.tables.statistics.matching import keys
    subject, activity, *rest = grain(row)
    return (keys(subject)[0], keys(activity)[0], *rest)


def compare(debt, overdue):
    """Match the actual coordinates. No positional zip and no imputation of unpublished zeroes."""
    if (debt.series, debt.issue, debt.edition, debt.table) != (
            overdue.series, overdue.issue, overdue.edition, overdue.table.replace('overdue.', 'debt.')):
        raise ValueError('cbr.sheet.incompatible_principal')
    index = {_matched_grain(r): r for r in debt.rows}
    if len(index) != len(debt.rows):
        raise ValueError('cbr.sheet.duplicate_principal')
    for row in overdue.rows:
        principal = index.get(_matched_grain(row))
        yield row, None if principal is None else (
            principal['value'], principal['value_status'], principal['evidence_ref'])


def _ratio(operands, edition):
    if len(operands) != 2 or any(len(item) != 3 or edition not in item[2] for item in operands):
        raise ValueError('records.operand_basis_required')
    if any(item[1] != 'reported' for item in operands):
        return None, 'missing'
    numerator, denominator = (Fraction(item[0]) for item in operands)
    if numerator < 0 or numerator > denominator:
        return None, 'disputed'
    if denominator <= 0:
        return None, 'unavailable'
    scaled = round(numerator * 10**18 / denominator)
    return Decimal((0, Decimal(scaled).as_tuple().digits, -18)), 'derived'


def share(table):
    if (table.kind != 'native' or not table.table.startswith('overdue.')
            or 'principal' not in table.coverage.controls):
        raise ValueError('cbr.sheet.principal_required')
    result, states = [], defaultdict(list)
    parent = table.identity
    for row in table.rows:
        subject, activity, period, *_ = grain(row)
        operands = ((row['value'], row['value_status'], row['evidence_ref']), row['principal'])
        value, status = _ratio(operands, table.edition)
        key = fingerprint((subject, activity, period))
        states['observed' if status == 'derived' else status].append(key)
        result.append(dict(coordinate=key, subject=subject, activity=activity, period=period,
                           value=value, value_status=status, unit='ratio', scale=1, operands=operands,
                           evidence_ref=fingerprint((parent, key, operands))))
    coverage = StatisticalCoverage(table.coverage.scope, tuple(r['coordinate'] for r in result),
        controls=('principal',), eligible_uses=table.coverage.eligible_uses, **states)
    return StatisticalTable('derived', table.series, table.issue, table.edition,
        table.table.replace('overdue.', 'overdue_share.'), tuple(result), PROFILE.key, coverage,
        origin='cbr.credit.overdue_share', method=PROFILE.identity, definition='cbr.credit.overdue_share.v1',
        parents=(table.identity, table.semantics['principal_identity']))


def verify_share(table, profile=PROFILE):
    if (profile != PROFILE or table.method != PROFILE.identity or table.kind != 'derived'
            or table.definition != 'cbr.credit.overdue_share.v1' or table.origin != 'cbr.credit.overdue_share'
            or not table.table.startswith('overdue_share.') or len(table.parents) != 2 or not table.rows
            or table.table.replace('overdue_share.', 'overdue.') not in BOOKS[table.series].roles):
        raise ValueError('records.operand_basis_required')
    for row in table.rows:
        key = fingerprint((row['subject'], row['activity'], row['period']))
        if (row['coordinate'] != key or row['unit'] != 'ratio' or row['scale'] != 1
                or (row['value'], row['value_status']) != _ratio(row['operands'], table.edition)
                or row['evidence_ref'] != fingerprint((table.parents[0], key, row['operands']))):
            raise ValueError('records.operand_basis_required')


register_formula_verifier(PROFILE, verify_share)


_AXES = ('total', 'rub', 'source_fx')
_AMOUNT_ROLES = ('debt', 'overdue', 'issued', 'balance', 'acquired', 'including_rights')


def _triples(tables):
    groups = defaultdict(dict)
    for table in tables:
        role, _, axis = table.table.rpartition('.')
        if table.kind != 'native' or axis not in _AXES or role not in _AMOUNT_ROLES:
            continue
        if not all(role + '.' + a in BOOKS[table.series].roles for a in _AXES):
            continue
        for row in table.rows:
            if row['unit'] != 'RUB':
                continue
            key = (table.series, table.issue, table.edition, role, _matched_grain(row))
            cells = groups[key]
            if axis in cells:
                raise ValueError('cbr.sheet.duplicate_currency')
            cells[axis] = row
    for key, cells in groups.items():
        terms = tuple(cells.get(a) for a in _AXES)
        value = None
        if all(r is not None and r['value_status'] == 'reported' and r['value'] is not None for r in terms):
            total, rub, fx = (Fraction(r['value']) for r in terms)
            value = total - rub - fx
        yield key, terms, value


def currency_residuals(tables):
    """Return signed, exact total minus RUB minus other for comparable triples only."""
    return {key: value for key, _, value in _triples(tables) if value is not None}


def currency_report(tables, *, examples=16):
    """Bound the evidence sample independently for each outcome. Never replace a reported total."""
    from stratbox.domains.russia.cbr.methods.records.workbooks import verify

    tables = tuple(tables)
    if type(examples) is not int or not 0 <= examples <= 1000:
        raise ValueError('cbr.sheet.invalid_sample_size')
    if (not tables or len({t.table for t in tables}) != len(tables)
            or any(t.kind != 'native' for t in tables)
            or len({(t.series, t.issue, t.edition, t.coverage.scope) for t in tables}) != 1):
        raise ValueError('cbr.sheet.incompatible_currency')
    for table in tables:
        verify(table)
    first = tables[0]
    rule = BOOKS[first.series].code in ('C07', 'C08')
    counts = dict(exact=0, one_million=0, other=0, unevaluated=0)
    samples = defaultdict(list)
    warnings = 0
    for key, terms, delta in _triples(tables):
        role, coordinates = key[-2:]
        million = coordinates[4] == 1_000_000
        warning = rule and million and delta is not None and abs(delta) > 1
        warnings += int(warning)
        if delta is None:
            state = 'unevaluated'
        elif not delta:
            state = 'exact'
        elif million and abs(delta) == 1 and all(Fraction(r['value']).denominator == 1 for r in terms):
            state = 'one_million'
        else:
            state = 'other'
        counts[state] += 1
        if state != 'exact' and len(samples[state]) < examples:
            samples[state].append(dict(role=role, grain=coordinates, residual=delta, warning=warning,
                operands=tuple(None if r is None else (r['value'], r['value_status'], r['evidence_ref'])
                               for r in terms)))
    return dict(series=first.series, issue=first.issue, edition=first.edition, scope=first.coverage.scope,
                checked=sum(counts.values()) - counts['unevaluated'], counts=counts, warnings=warnings,
                threshold_million_rub=1 if rule else None, samples=dict(samples))
