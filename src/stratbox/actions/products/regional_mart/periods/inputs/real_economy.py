"""Project source observations into the regional books without changing their time basis."""

from calendar import monthrange
from collections import defaultdict
import csv
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from io import StringIO
import json

from stratbox.domains.cbr.common.escrow import (
    CUMULATIVE_BASIS, INDICATORS, MONTHLY_BASIS, REVEALED_INDICATORS, escrow_issue_slot, escrow_comparable,
)
from stratbox.domains.cbr.methods.tables.project_finance.historical import HISTORICAL_INDICATORS
from stratbox.domains.fns.common.mappings import MEASURE_ORDER, PREFIXES, epoch, mapping
from stratbox.domains.fns.common.semantics import COUNTER_ALIASES, COUNTERS
from stratbox.domains.rosstat.common.population.editions import CHANNELS
from stratbox.domains.rosstat.common.population.records import SCHEMAS, rows as population_rows
from stratbox.domains.rosstat.methods.population.values import territory
from stratbox.domains.rosstat.methods.interpretation.population import POPULATION_EDITIONS
from stratbox.shared.reference.geography import resolve_region
from stratbox.domains.fns.methods.validation.sme import require_consistent
from .economy_materials import ESCROW, INDUSTRY, LEGAL, POPULATION, SME, original_rows, population_candidate


_STATUS = {
    'reported': 'observed', 'blank': 'unavailable', 'missing': 'unavailable',
    'dash': 'suppressed', 'withheld': 'suppressed', 'not_applicable': 'not_applicable', 'unparsed': 'parse_error',
}
_INDEXES = {
    ('industrial_production.previous_period_index', 'monthly', 'previous_month'): 'mom',
    ('industrial_production.year_on_year_index', 'monthly', 'same_month_previous_year'): 'yoy',
    ('industrial_production.year_on_year_index', 'ytd', 'same_year_to_date_previous_year'): 'ytd',
}
_LEGAL_FIELDS = {'le_' + key + '__all': key for key in MEASURE_ORDER}


def _end(day):
    return day.replace(day=monthrange(day.year, day.month)[1])


def _csv(source, sink):
    checkpoint = getattr(sink, 'checkpoint', lambda: None)
    reader = csv.reader(StringIO(source.data().decode('utf-8-sig'), newline=''), strict=True)
    names = next(reader, [])
    if not names or len(set(names)) != len(names) or not all(names):
        raise ValueError('Regional CSV requires distinct nonempty field names.')
    for values in reader:
        if reader.line_num % 1024 == 0:
            checkpoint()
        if len(values) != len(names):
            raise ValueError(f'Wrong regional CSV width at line {reader.line_num}.')
        yield reader.line_num, dict(zip(names, values))


def _number(value, *, count=False):
    try:
        number = Decimal(str(value))
    except InvalidOperation:
        raise ValueError('Expected a numeric regional observation.') from None
    if not number.is_finite() or (count and (number < 0 or number != number.to_integral_value())):
        raise ValueError('Invalid regional quantity.')
    return number


def _check(row, unit, scale=1):
    if (row['unit'] != unit or _number(row['scale']) != Decimal(scale)
            or not row['evidence_ref'] or row['value_status'] not in _STATUS):
        raise ValueError('Unqualified regional measurement.')
    if row['value_status'] != 'reported' and row['value'] not in ('', None):
        raise ValueError('Nonreported observation has a value.')


def _emit(sink, row, metric, row_id, period, day, *, method='direct'):
    opening_flow = (method in (MONTHLY_BASIS, CUMULATIVE_BASIS)
                    and period.year == sink.months[0].year and period < sink.months[0])
    if not row_id or (period not in sink.months and not opening_flow):
        return
    status = _STATUS[row['value_status']]
    try:
        value = (_number(row['value'], count=row['unit'] in {'person', 'count'})
                 if status == 'observed' else None)
    except ValueError:
        sink.warn(f'Invalid {metric} at {row["evidence_ref"]}.')
        status, value = 'parse_error', None
    if row.get('calculation') and value is not None:
        status = 'calculated'
    raw = row.get('raw_token')
    sink.emit(metric, row_id, period, value, coordinate=row['evidence_ref'], source_date=day,
              status=status, method=method, raw='' if raw is None else str(raw))


def _tabularium(source, sink):
    """The two documented wide CSVs have different coverage and date semantics."""
    for line, record in _csv(source, sink):
        label, code = record['region_name'], record['region_code']
        if not label.strip() or code and not (code.isascii() and code.isdigit() and len(code) in {2, 3}):
            raise ValueError('Invalid FNS territory.')
        if source.target == SME:
            fields = {alias: key for key, alias in COUNTER_ALIASES if alias in record}
            if 'total' not in fields:
                raise ValueError('Missing SME total.')
        else:
            fields = {field: field for field in _LEGAL_FIELDS if field in record}
            if 'le_not_ceased__all' not in fields:
                raise ValueError('Missing Part I all-entities total.')
        for name, key in fields.items():
            token = record[name]
            yield {'metric': key, 'published_label': label, 'region_code': code,
                   'period': source.day.isoformat(), 'unit': 'count', 'scale': 1,
                   'value': token, 'value_status': 'reported' if token.strip() else 'blank',
                   'raw_token': token, 'evidence_ref': f'line:{line}#{name}'}


def _fns(source, sink, rows, wide):
    day = source.day
    sme = source.target == SME
    if day is None or (day.day != (10 if sme else 1) and not (sme and day == date(2016, 8, 1))):
        raise ValueError('FNS regional series requires its published observation day.')
    period = _end(day) if sme else day - timedelta(days=1)
    if period not in sink.months:
        return
    groups = defaultdict(dict)
    for row in rows:
        if row['period'] != day.isoformat() or row.get('period_kind', 'as_of') != 'as_of':
            raise ValueError('FNS reporting day mismatch.')
        key = row['metric']
        if not sme:
            field = key if wide else mapping(day, key)[0]
            key = _LEGAL_FIELDS.get(field)
            if not key:
                continue
            if key not in PREFIXES[epoch(day)].values():
                if row['value_status'] == 'reported':
                    raise ValueError('1-YUR measure outside its applicable edition.')
                continue
        elif key not in COUNTERS:
            raise ValueError('Unknown SME counter.')
        _check(row, 'count')
        if sme and not wide:
            level = str(row['geographic_level'])
            if level not in {'0', '1', '2'}:
                raise ValueError('Invalid SME geographic level.')
            code = row['subject'] if level == '0' else ''
        else:
            code = row['region_code']
        label = row['published_label']
        role = ({'0': 'region', '1': 'federal_district', '2': 'country'}[level]
                if sme and not wide else 'region' if code else '')
        group = groups[label, code, role]
        if key in group:
            raise ValueError('Duplicate FNS observation.')
        group[key] = row
    if not groups:
        raise ValueError('No recognized FNS regional observations.')
    for (label, code, role), group in groups.items():
        row_id = sink.row(label, code=code, as_of=day, role=role)
        qualify = getattr(sink, 'qualify', None)
        if sme:
            if not row_id and code in ('29', '72'):
                # Keep the published evidence even if arithmetic later fills optional columns.
                published = group.copy()
            checks = _sme_totals(group)
            if qualify and 'unverified' in checks.values():
                qualify(kind='sme_consistency', label=label, code=code, checks=checks)
        if not row_id:
            if qualify and code in ('29', '72'):
                match = resolve_region(label, source=source.target, code=code, as_of=day, role=role)
                # Retain exactly the published fields, without assigning a perimeter.
                if match.status == 'perimeter_required':
                    qualify(kind='fns_perimeter_pending', label=label, code=code, as_of=day.isoformat(),
                            reason=match.status, candidates=match.candidates,
                            observations={k: dict(value=str(v['value']) if v['value_status'] == 'reported' else None,
                                                  status=v['value_status'], coordinate=v['evidence_ref'])
                                          for k, v in (published if sme else group).items()})
            continue
        for key, row in group.items():
            metric = ('fns.sme.' if sme else 'fns.1yur.all.') + key
            method = ('published_unspecified_accumulation' if key == 'ceased_bankruptcy_liquidation'
                      else row.get('calculation', 'direct'))
            _emit(sink, row, metric, row_id, period, day, method=method)


def _sme_totals(group):
    """Use complete arithmetic evidence for validation even if a published subtotal is blank."""
    values = {}
    for key, row in group.items():
        if row['value_status'] == 'reported':
            number = _number(row['value'], count=True)
            if number and number.adjusted() > 99:
                raise ValueError('SME count exceeds the regional numeric range.')
            values[key] = int(number)
    protected = {key for key, row in group.items()
                 if row['value_status'] not in ('reported', 'blank', 'missing')}
    findings = require_consistent(values, protected=protected)
    checks = {item.identity: item.status for item in findings}
    for item in findings:
        if item.status != 'derived':
            continue
        members = [name for name, _, _ in item.operands]
        group[item.target] = {'value': item.candidate, 'value_status': 'reported', 'unit': 'count',
                              'evidence_ref': ' + '.join(group[name]['evidence_ref'] for name in members),
                              'calculation': 'sum:' + '+'.join(members)}
    return checks


def _dimensions(row):
    raw = row['dimensions']
    return dict(json.loads(raw) if isinstance(raw, str) else raw)


def _escrow(source, sink, rows):
    day = source.day
    if not day or escrow_issue_slot(day).day != 1:
        raise ValueError('Expected project finance at the start of the following month.')
    period = escrow_issue_slot(day) - timedelta(days=1)
    for finding in getattr(source, 'findings', ()):
        sink.warn(f'{source.target} {source.issue} {finding}')
    qualify = getattr(sink, 'qualify', None)
    warned = set()
    for row in rows:
        indicator = row['metric']
        if indicator in HISTORICAL_INDICATORS:
            if row['reporting_date'] != day.isoformat() or day >= date(2020, 12, 1):
                raise ValueError('Historical project finance date mismatch.')
            continue
        spec = INDICATORS[indicator]
        _check(row, spec.unit, spec.scale)
        dims = _dimensions(row)
        basis, kind = dims['source_period_basis'], dims['row_kind']
        if kind not in {'rf_total', 'region', 'federal_district'} or row['reporting_date'] != day.isoformat():
            raise ValueError('Project finance territory or date mismatch.')
        if indicator in REVEALED_INDICATORS:
            if basis not in (CUMULATIVE_BASIS, MONTHLY_BASIS):
                raise ValueError('Missing escrow release period basis.')
        elif basis != 'as_of':
            raise ValueError('Invalid escrow stock basis.')
        if day.day != 1 and basis != CUMULATIVE_BASIS:
            raise ValueError('Off-calendar survey cannot supply a month-end value.')
        if basis == MONTHLY_BASIS:
            actual = row['period']
            bounds = json.loads(actual) if isinstance(actual, str) else actual
            if tuple(bounds) != (period.replace(day=1).isoformat(), period.isoformat()):
                raise ValueError('Escrow monthly interval mismatch.')
        elif row['period'] != day.isoformat():
            raise ValueError('Escrow observation date mismatch.')
        if spec.unit == 'percent' and kind != 'federal_district':
            continue
        row_id = sink.row(row['subject'], as_of=day, role=kind)
        comparable = escrow_comparable(indicator, day)
        if not row_id and qualify:
            match = resolve_region(row['subject'], source=source.target, as_of=day, role=kind)
            if match.status == 'perimeter_required':
                qualify(kind='escrow_perimeter_pending', label=row['subject'], as_of=day.isoformat(),
                        reason=match.status, candidates=match.candidates, metric=indicator,
                        value=str(row['value']) if row['value_status'] == 'reported' else None,
                        basis=basis, coordinate=row['evidence_ref'])
        if row['value_status'] == 'missing' and row.get('raw_token'):
            row = {**row, 'value_status': 'unparsed'}
            sink.warn(f'cbr.escrow.unparsed_cell {source.issue} {row["evidence_ref"]}')
        if not comparable or basis == CUMULATIVE_BASIS:
            # Keep the original token without placing it in a different
            # economic series. In-period mismatches remain gaps in the plan.
            if (basis != CUMULATIVE_BASIS or comparable) and indicator not in warned:
                sink.warn(f'cbr.escrow.incompatible_basis {source.issue} {indicator} {basis}')
                warned.add(indicator)
            row = {**row, 'value_status': 'missing' if comparable else 'not_applicable', 'value': None}
        _emit(sink, row, 'project_finance.' + indicator, row_id, period, day,
              method=basis if indicator in REVEALED_INDICATORS else 'direct')


def _population_records(source, sink):
    day = date(int(source.issue), 1, 1)
    data = source.data()
    header = csv.DictReader(StringIO(data.decode("utf-8"), newline=""), strict=True)
    target = next(header, {}).get("publication_id", "").removesuffix(".publications")
    if target not in CHANNELS:
        raise ValueError("Unrecognized regional population release.")
    totals = {}
    for item in population_rows(data, "regions", target, source.issue,
                                source_hash=source.source_sha256 or None):
        match = territory(item["source_label"], source.issue, regional=item["source_table"] == "regions")
        if not match or match.row_id != item["region_id"] or match.perimeter_id != item["perimeter"]:
            raise ValueError("Unconfirmed population perimeter.")
        proof = json.loads(item["cell_evidence"])["total"]
        location = item["source_sheet"] + "!" + proof["cell"]
        if item["member_path"]:
            location = item["member_path"] + "#" + location
        row = dict(value_status=item["total_status"], value=item["total"], unit="person",
                   raw_token=proof.get("token"), evidence_ref=location)
        if "component_mismatch" in json.loads(item["quality_flags"]):
            row.update(value_status="unparsed", value=None)
        previous = totals.get(match.row_id)
        if previous:
            if (previous["value_status"], previous["value"]) != (row["value_status"], row["value"]):
                sink.warn(f'Conflicting population totals at {match.row_id} in {source.issue}.')
                row.update(value_status="unparsed", value=None)
            row["evidence_ref"] = previous["evidence_ref"] + " = " + location
        totals[match.row_id] = row
    for row_id, row in totals.items():
        _emit(sink, row, "population.permanent", row_id, day - timedelta(days=1), day)


def _population(source, sink, rows):
    year = int(source.issue)
    if year not in POPULATION_EDITIONS:
        raise ValueError('Unsupported population edition.')
    day = date(year, 1, 1)
    period = day - timedelta(days=1)
    totals = {}
    for row in rows:
        if row['metric'] != 'population.total':
            continue
        _check(row, 'person')
        if row['period'] != day.isoformat() or row['period_kind'] != 'as_of':
            raise ValueError('Population is a January 1 stock.')
        dims = _dimensions(row)
        label = dims['source_geography_label']
        # The bulletin also contains tens of thousands of nested municipal rows.
        # Avoid resolving places merely named after a region via their municipal codes.
        if not population_candidate(label, day):
            continue
        row_id = sink.row(label, as_of=day)
        if not row_id:
            continue
        if row_id in totals:
            # The 2023 bulletin repeats the Nenets total in two physical sections.
            # Keep both references. Repeated rows are not additive observations.
            previous = totals[row_id]
            if (previous['value_status'] != row['value_status'] or previous['value'] != row['value']
                    or _dimensions(previous)['source_geography_label'] != label):
                raise ValueError(f'Conflicting published population totals for {row_id} in {year}.')
            row = {**row, 'evidence_ref': previous['evidence_ref'] + ' = ' + row['evidence_ref']}
        totals[row_id] = row
    for row_id, row in totals.items():
        _emit(sink, row, 'population.permanent', row_id, period, day)


def _industrial(source, sink, rows):
    issue = date.fromisoformat(source.issue + '-01')
    for row in rows:
        dims = _dimensions(row)
        key = row['metric'], row['frequency'], dims['comparison_basis']
        suffix = _INDEXES[key]
        _check(row, 'percent')
        end = date.fromisoformat(str(row['period_end']))
        start = end.replace(day=1, month=1 if suffix == 'ytd' else end.month)
        if row['period_kind'] != 'interval' or end != _end(end) or str(row['period_start']) != start.isoformat():
            raise ValueError('Industrial index interval mismatch.')
        if end > _end(issue) or end not in sink.months:
            continue
        row_id = sink.row(row['subject'], as_of=end)
        _emit(sink, row, 'industrial_production.' + suffix, row_id, end, end,
              method=dims['comparison_basis'])


def _records(source, sink):
    seen = False
    for _, row in _csv(source, sink):
        if row.get('source_id', source.target) != source.target or row.get('issue_id', source.issue) != source.issue:
            raise ValueError('Regional record source or release mismatch.')
        seen = True
        yield row
    if not seen:
        raise ValueError('No regional source records.')


def extract(source, sink):
    """Accept an original, an ordinary source-observations.v1 record or a Tabularium FNS CSV."""
    try:
        wide = False
        if source.target == POPULATION and source.schema == SCHEMAS["regions"]:
            return _population_records(source, sink)
        if source.schema == 'source-observations.v1':
            rows = _records(source, sink)
        elif source.target in (SME, LEGAL) and source.name.casefold().endswith('.csv'):
            rows, wide = _tabularium(source, sink), True
        else:
            rows = original_rows(source, sink)
        if source.target in (SME, LEGAL):
            _fns(source, sink, rows, wide)
        else:
            {ESCROW: _escrow, POPULATION: _population, INDUSTRY: _industrial}[source.target](source, sink, rows)
    except (KeyError, TypeError, csv.Error) as error:
        raise ValueError(f'Invalid regional source schema for {source.target}: {error}') from error
