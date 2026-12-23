"""Like-for-like principal controls and exact unreduced operands for overdue shares."""
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction

from stratbox.domains.cbr.common.workbooks import BOOKS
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


def compare(debt, overdue):
    """Match the actual coordinates. No positional zip and no imputation of unpublished zeroes."""
    if (debt.series, debt.issue, debt.edition, debt.table) != (
            overdue.series, overdue.issue, overdue.edition, overdue.table.replace('overdue.', 'debt.')):
        raise ValueError('cbr.sheet.incompatible_principal')
    from stratbox.domains.cbr.methods.tables.statistics.matching import keys

    def normalized(row):
        subject, activity, *rest = grain(row)
        return (keys(subject)[0], keys(activity)[0], *rest)

    index = {normalized(r): r for r in debt.rows}
    if len(index) != len(debt.rows):
        raise ValueError('cbr.sheet.duplicate_principal')
    for row in overdue.rows:
        principal = index.get(normalized(row))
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


def currency_residuals(tables):
    """Return signed, exact total minus RUB minus other for comparable triples only."""
    groups = defaultdict(dict)
    for table in tables:
        role, _, axis = table.table.rpartition('.')
        if table.kind != 'native' or axis not in ('total', 'rub', 'source_fx'):
            continue
        for row in table.rows:
            cells = groups[table.series, table.issue, table.edition, role, grain(row)]
            if axis in cells:
                raise ValueError('cbr.sheet.duplicate_currency')
            cells[axis] = row['value']
    return {key: Fraction(cells['total']) - Fraction(cells['rub']) - Fraction(cells['source_fx'])
            for key, cells in groups.items() if len(cells) == 3 and None not in cells.values()}
