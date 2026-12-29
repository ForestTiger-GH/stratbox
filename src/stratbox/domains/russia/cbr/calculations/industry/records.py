"""One independently verifiable industry aggregate per CBR source sheet."""
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal
import re

from stratbox.domains.russia.cbr.common.industry_formulas import (
    AGRICULTURE, FORESTRY_AGRICULTURE, FORMULAS, CURRENCY, amount, currency_residual, terms,
)
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import StatisticalCoverage
from stratbox.shared.data.datasets.statistical import RecordProfile, StatisticalTable
from stratbox.shared.data.harmonisation.proof import exact


DEBT = 'cbr.corporate_lending.debt_0105a'
ISSUANCE = 'cbr.corporate_lending.issuance_0104a'
SCOPES = {'rub': 'rubles', 'source_fx': 'foreign_currency_and_precious_metals', 'total': 'total'}
MEASURES = {'debt': 'debt', 'overdue': 'overdue_debt', 'issued': 'new_loans'}
SHEETS = {
    DEBT: tuple(f'{measure}.{scope}' for scope in SCOPES for measure in ('debt', 'overdue')),
    ISSUANCE: tuple(f'issued.{scope}' for scope in SCOPES),
}
GEOGRAPHY = ('subject', 'subject_label', 'subject_kind', 'subject_order', 'subject_parent')
GRAIN = (*GEOGRAPHY, 'subject_namespace', 'reporting_date', 'reference_period',
         'period', 'period_kind', 'measure_kind', 'perimeter', 'dimensions', 'unit', 'scale')
ORDER = (*GRAIN, 'metric', 'metric_label', 'metric_order', 'value', 'value_status',
         'finding', 'evidence_ref', 'operands')
PROFILE = RecordProfile(
    id='cbr.industry.derived', kind='derived', schema='cbr.industry.derived',
    order=ORDER, key=('subject',), projected_roles=('metric', 'value'),
    status_encoding='value_status', evidence_requirements=('parents', 'method', 'definition', 'operands'),
    writer='statistical_csv', inverse='statistical_csv', loss_policy='exact',
    eligible_uses=('source', 'arithmetic', 'regional', 'wiki'),
    formulas=tuple(('cbr.industry.linear', member, expression, terms(member, 'regional'))
                   for member, expression in FORMULAS),
)
PROFILES = (PROFILE,)
_GAPS = ('disputed', 'withheld', 'unavailable', 'missing')


def _require(test):
    if not test:
        raise ValueError('records.operand_basis_required')


def _digest(value):
    return type(value) is str and re.fullmatch('[0-9a-f]{64}', value) is not None


def _fixed(series, issue, sheet):
    _require(sheet in SHEETS.get(series, ()))
    measure, scope = sheet.split('.')
    day = date.fromisoformat(issue)
    _require(day.day == 1 and day.isoformat() == issue)
    flow = series == ISSUANCE
    end = day - timedelta(days=1)
    return dict(subject_namespace='cbr.published_region', reporting_date=issue,
                reference_period=end.isoformat()[:7] if flow else issue,
                period=(end.replace(day=1).isoformat(), end.isoformat()) if flow else issue,
                period_kind='interval' if flow else 'as_of', measure_kind='flow' if flow else 'stock',
                perimeter='CORPORATE_TOTAL', unit='RUB', scale=Decimal(1_000_000),
                dimensions=(('measure', MEASURES[measure]), ('currency_scope', SCOPES[scope])))


def _geography(row):
    result = tuple(row[name] for name in GEOGRAPHY)
    _require(all(type(x) is str and x for x in result[:3]) and type(result[3]) is int
             and result[3] > 0 and type(result[4]) is str)
    return result


def _full_geography():
    from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.geography import (
        CBR_0105A_DEBT_CORP_REGION_LAYOUT,
    )
    return {item.code: (item.code, item.canonical_name, item.region_kind, item.order,
                        item.federal_district_name or '') for item in CBR_0105A_DEBT_CORP_REGION_LAYOUT}


def _header(series, issue, edition, sheet, member, use, parent, coverage, scope, controls,
            principal=''):
    _require(_digest(edition) and _digest(parent) and _digest(coverage) and type(scope) is str and scope)
    _require(type(controls) is tuple and len(set(controls)) == len(controls) and 'workbook' in controls)
    fixed = _fixed(series, issue, sheet)
    if sheet.startswith('overdue.'):
        _require(_digest(principal) and principal != parent and 'principal' in controls)
    else:
        _require(principal == '')
    producer = 'cbr.corporate_lending.' + ('debt_apk' if series == DEBT else 'issuance_apk')
    rule = terms(member, use)
    metadata = dict(source='industry_debt' if series == DEBT else 'industry_issuance',
                    source_sha256=edition, parent_table=sheet, parent_identity=parent,
                    parent_coverage=coverage, parent_scope=scope, parent_controls=controls,
                    calculation=producer, member=member, use=use, terms=rule, principal_identity=principal)
    definition = fingerprint((producer, member, sheet, rule, use, 'RUB', 1_000_000, 'CORPORATE_TOTAL'))
    method = fingerprint((definition, PROFILE.identity, 'signed_exact_sum', 'component_bound',
                          'paired_principal', 'signed_currency_difference', 'strict_gaps'))
    return metadata, definition, method, fixed


def _point(header, geo, evidence):
    meta, definition, method, fixed = header
    member = meta['member']
    grain = dict(zip(GEOGRAPHY, geo, strict=True), **fixed)
    binding = (meta['parent_identity'], meta['parent_coverage'], meta['parent_scope'],
               meta['parent_controls'], meta['source_sha256'], meta['principal_identity'], definition, method, grain)
    values, principal_values, gaps, proofs, locations = {}, {}, [], [], set()
    sheet_row = None
    warnings = []
    for (role, weight), item in zip(meta['terms'], evidence, strict=True):
        status, value, ref, raw_status, token, principal, currency = item
        _require(type(status) is str and type(raw_status) is str and type(ref) is str)
        if raw_status == 'absent':
            _require(status == 'missing' and value is None and not ref and token is None)
        else:
            _require(ref.startswith('sha256:' + meta['source_sha256'] + '#') and ref not in locations)
            match = re.fullmatch(r'(.+)![A-Z]{1,3}([1-9][0-9]{0,6})', ref, flags=re.DOTALL)
            _require(match and (sheet_row is None or sheet_row == match.groups()))
            sheet_row = match.groups()
            _require(raw_status == status or status == 'missing' and raw_status in ('blank', 'dash', 'unparsed'))
            locations.add(ref)
        if status == 'reported':
            _require(exact(value) and value >= 0)
            values[role] = value
        else:
            _require(status in _GAPS and value is None)
            gaps.append((role, status))
        if meta['principal_identity'] and raw_status != 'absent':
            _require(type(principal) is tuple and len(principal) == 3)
            control_value, control_status, control_ref = principal
            _require(type(control_ref) is str and control_ref.startswith('sha256:' + meta['source_sha256'] + '#')
                     and re.search(r'![A-Z]{1,3}[1-9][0-9]{0,6}$', control_ref)
                     and control_ref.rsplit('!', 1)[0] != ref.rsplit('!', 1)[0])
            if control_status == 'reported':
                _require(exact(control_value) and control_value >= 0)
                principal_values[role] = control_value
                if status == 'reported' and value > control_value:
                    gaps.append(('overdue_exceeds_principal.' + role, 'disputed'))
            else:
                _require(control_status in _GAPS and control_value is None)
                gaps.append(('principal.' + role, control_status))
        else:
            _require(principal is None)
        if currency is not None:
            residual, sources = currency
            _require(exact(residual) and residual and len(sources) == 3)
            _require(sources[CURRENCY.index(dict(fixed['dimensions'])['currency_scope'])] == (value, ref))
            _require(all(exact(n) and n >= 0 and type(loc) is str
                         and loc.startswith('sha256:' + meta['source_sha256'] + '#') for n, loc in sources))
            _require(len({loc.rsplit('!', 1)[0] for _, loc in sources}) == 3)
            signed = currency_residual(n for n, _ in sources)
            _require(signed == residual)
            if signed.copy_abs() > 1:
                warnings.append(role)
        witness = (role, weight, *item)
        proofs.append((*witness, fingerprint((binding, witness))))
    if gaps:
        status = next(code for code in _GAPS if any(state == code for _, state in gaps))
        result, finding = None, 'incomplete:' + ','.join(role for role, _ in gaps)
    elif any(AGRICULTURE in collection and collection[AGRICULTURE] > collection[FORESTRY_AGRICULTURE]
             for collection in (values, principal_values)):
        result, status, finding = None, 'disputed', 'industry_subcomponent_exceeds_parent'
    else:
        result, status = amount(meta['terms'], values), 'derived'
        finding = '' if meta['use'] == 'regional' else 'arithmetic_only'
        if principal_values and result > amount(meta['terms'], principal_values):
            result, status, finding = None, 'disputed', 'aggregate_overdue_exceeds_principal'
    if warnings:
        finding = ','.join(filter(None, (finding, 'currency_components_do_not_match_total:' + ','.join(warnings))))
    operands = tuple(proofs)
    return dict(grain, metric=member, metric_label=member.upper(), metric_order=27 if member == 'apk' else 28,
                value=result, value_status=status, finding=finding, operands=operands,
                evidence_ref=fingerprint((binding, operands, result, status, finding)))


def _assemble(series, issue, edition, header, rows):
    meta, definition, method, _ = header
    _require(bool(rows))
    codes, outcomes = [], defaultdict(list)
    cells, coordinates = set(), {}
    physical_sheet = None
    for row in rows:
        code = row['subject']
        for role, _, _, _, ref, *_ in row['operands']:
            if not ref:
                continue
            sheet, address = ref.rsplit('!', 1)
            column = address.rstrip('0123456789')
            _require(ref not in cells and coordinates.setdefault(role, column) == column)
            _require(physical_sheet is None or sheet == physical_sheet)
            physical_sheet = sheet
            cells.add(ref)
        codes.append(code)
        outcomes['observed' if row['value_status'] == 'derived' else row['value_status']].append(code)
    regional = meta['use'] == 'regional'
    scope = meta['parent_scope']
    if scope == 'full':
        _require({_geography(row) for row in rows} == set(_full_geography().values()))
    if not regional:
        scope = fingerprint((scope, 'arithmetic'))
    controls = ('workbook', 'industry_formula') + (('principal',) if meta['principal_identity'] else ())
    coverage = StatisticalCoverage(scope=scope, expected=tuple(codes),
        controls=controls, **outcomes,
        eligible_uses=PROFILE.eligible_uses if regional else ('source', 'arithmetic'))
    return StatisticalTable(kind='derived', series=series, issue=issue, edition=edition,
        table=meta['member'] + '.' + meta['parent_table'], rows=tuple(rows), key=PROFILE.key,
        coverage=coverage, origin=meta['calculation'], method=method, definition=definition,
        parents=tuple(filter(None, (meta['parent_identity'], meta['principal_identity']))), semantics=meta)


def derive(table, member='apk', *, use='regional'):
    """Calculate one named sheet. Regional releases require the cancelled child as a control."""
    from stratbox.shared.data.space.statistical_csv import validate_table
    validate_table(table)
    _require(table.kind == 'native' and table.series in SHEETS and not table.coverage.pending_controls)
    _require(table.semantics.get('source_sha256') == table.edition
             and table.origin == 'sha256:' + table.edition and table.key == ('coordinate',)
             and table.method == 'cbr.sheet.X' and table.semantics.get('source_validation_scope') == 'full'
             and table.semantics.get('sheet') in table.semantics.get('sheet_names', ()))
    header = _header(table.series, table.issue, table.edition, table.table, member, use,
                     table.identity, table.coverage.identity, table.coverage.scope, table.coverage.controls,
                     table.semantics.get('principal_identity', ''))
    meta, _, _, fixed = header
    _require(table.semantics.get('source') == meta['source'])
    roles = dict(meta['terms'])
    groups, roster, columns = defaultdict(dict), {}, set()
    for row in table.rows:
        _require(all(row.get(k) == v for k, v in fixed.items()))
        geo = _geography(row)
        code, role = geo[0], row['metric']
        _require(roster.setdefault(code, geo) == geo and role not in ('apk', 'lpk'))
        if role not in roles:
            continue
        _require(role not in groups[code])
        prefix = 'sha256:' + table.edition + '#' + table.semantics['sheet'] + '!'
        _require(row['evidence_ref'].rsplit('!', 1)[0] + '!' == prefix)
        groups[code][role] = (row['value_status'], row['value'], row['evidence_ref'],
                              row.get('source_status') or row['value_status'], row['raw_token'],
                              row.get('principal'), (row.get('annotations') or {}).get('currency'))
        columns.add(role)
    _require(set(roles) <= columns or (member == 'apk' and set(roles) - columns == {AGRICULTURE}))
    if table.coverage.scope == 'full':
        for code, geo in _full_geography().items():
            _require(roster.setdefault(code, geo) == geo)
    absent = ('missing', None, '', 'absent', None, None, None)
    rows = [_point(header, geo, tuple(groups[geo[0]].get(role, absent) for role in roles))
            for geo in sorted(roster.values(), key=lambda item: (item[3], item[0]))]
    return _assemble(table.series, table.issue, table.edition, header, rows)


def verify(table, profile=PROFILE):
    """Repeat the registered definition, signed arithmetic, gaps and provenance without a workbook."""
    _require(profile == PROFILE and type(table) is StatisticalTable and table.kind == 'derived')
    meta = table.semantics
    try:
        header = _header(table.series, table.issue, table.edition, meta['parent_table'], meta['member'],
                         meta['use'], meta['parent_identity'], meta['parent_coverage'],
                         meta['parent_scope'], meta['parent_controls'], meta['principal_identity'])
        rows = [_point(header, _geography(row), tuple(term[2:-1] for term in row['operands']))
                for row in table.rows]
        replay = _assemble(table.series, table.issue, table.edition, header, rows)
    except (KeyError, TypeError, IndexError, ValueError, ArithmeticError) as error:
        raise ValueError('records.operand_basis_required') from error
    _require(table.identity == replay.identity)


from stratbox.shared.data.space.statistical_csv import register_formula_verifier
register_formula_verifier(PROFILE, verify)
