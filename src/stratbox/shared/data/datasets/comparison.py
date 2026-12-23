"""Qualify stationary office and population operands at an exact reporting grain.

Each source row carries an immutable member proof. A model projection additionally
carries its accepted fact and the corresponding source observation. The common
method owns only the matching rule. Source measures retain their own identities.
"""
from __future__ import annotations

from collections import defaultdict
from collections.abc import Mapping
from datetime import date
from decimal import Decimal
import json
import re

from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.qualifications import OperandRole, RatioSignature
from stratbox.shared.data.source_context import SourceCoordinate, SourceUse
from stratbox.shared.errors.failures import ExecutionFailure


OFFICES = 'cbr.service_network.territorial_offices'
POPULATION = frozenset({'rosstat.population_municipalities', 'rosstat.population_operational'})
DENSITY_ID = 'regional.stationary_offices_per_100k'
DENSITY_SIGNATURE = RatioSignature(
    DENSITY_ID, OperandRole('offices.stationary', 'count', 'count'),
    OperandRole('population.total', 'count', 'person'),
    'offices/100000-persons', multiplier=Decimal(100000),
)

# Exact publisher keys. Mobile categories, representatives and published totals
# are deliberately outside the stationary components.
_LABELS = {
    'головной офис': 'headquarters', 'головные офисы': 'headquarters',
    'филиалы': 'branches', 'дополнительные офисы': 'additional',
    'допофисы': 'additional',
    'операционные кассы вне кассового узла': 'cash_desks',
    'кредитно-кассовые офисы': 'credit_cash',
    'операционные офисы': 'operating',
}
_CURRENT = ('headquarters', 'branches', 'additional')
_HISTORICAL = (*_CURRENT, 'cash_desks', 'credit_cash', 'operating')
_RECLASSIFIED = date(2022, 4, 1)
_MOBILE_CHANGE = date(2023, 10, 1)
_MAX_COORDINATES = 10_000
_MAX_INPUTS = 250_000


def required_office_metrics(day):
    if isinstance(day, str):
        day = date.fromisoformat(day)
    return _HISTORICAL if day < _RECLASSIFIED else _CURRENT


def office_metric(raw):
    token = str(raw).strip().casefold()
    return token if token in _HISTORICAL else _LABELS.get(token)


def _require(condition):
    if not condition:
        raise ExecutionFailure('ratio.incompatible_inputs')


def _sequence(items, maximum, *, empty=False):
    _require(isinstance(items, (list, tuple)) and (items or empty))
    if len(items) > maximum:
        raise ExecutionFailure('calculation.applicability_limit')
    return items


def _text(token):
    _require(type(token) is str and 0 < len(token) <= 4096 and token.strip() == token)
    return token


def _day(token):
    day = date.fromisoformat(_text(token))
    _require(day.isoformat() == token)
    return token


def _scope(scope):
    _require(isinstance(scope, Mapping))
    coordinates = []
    for item in _sequence(scope['coordinates'], _MAX_COORDINATES):
        day = _day(item['date'])
        _require(day.endswith('-01-01'))
        coordinates.append((_text(item['entity']), _text(item['perimeter']), day))
    _require(len(set(coordinates)) == len(coordinates))
    return tuple(coordinates)


def _mapping(correspondence):
    _text(correspondence['edition'])
    by_subject = defaultdict(list)
    for link in _sequence(correspondence['entities'], _MAX_INPUTS, empty=True):
        start, end = _day(link['from']), _day(link['to'])
        _require(start <= end)
        _text(link['entity'])
        _text(link['perimeter'])
        _text(link['evidence'])
        key = _text(link['namespace']), _text(link['subject'])
        by_subject[key].append(link)
    # A subject can have multiple dated perimeters. Refuse an ambiguous mapping
    # rather than choosing a row by the requested answer.
    for links in by_subject.values():
        if len(links) > 1024:
            raise ExecutionFailure('calculation.applicability_limit')
    return by_subject


def _dimensions(row):
    values = row.get('dimensions') or ()
    if isinstance(values, str):
        values = json.loads(values, object_pairs_hook=list)
    dimensions = dict(values)
    _require(len(values) == len(dimensions))
    return dimensions


def _lookup(by_subject, row, day):
    dimensions = _dimensions(row)
    _require(not (set(dimensions) - {'section'}))
    return tuple(link for link in by_subject.get((row['subject_namespace'], row['subject']), ())
                 if link['from'] <= day <= link['to']
                 and ('section' not in link or link['section'] == dimensions.get('section', '')))


def _routed(inputs):
    if 'slice' in inputs:
        _require(set(inputs) == {'scope', 'slice'})
        selected = inputs['slice']
        _require(isinstance(selected, Mapping) and selected.get('complete') is True)
        _text(selected['snapshot_id'])
        _text(selected['content_sha256'])
        _text(selected['model'])
        return (selected['correspondence'], _sequence(selected['rows'], _MAX_INPUTS, empty=True),
                (selected['snapshot_id'], selected['content_sha256'], selected['model']))
    _require(set(inputs) == {'scope', 'offices', 'population', 'correspondence'})
    left = _sequence(inputs['offices'], _MAX_INPUTS, empty=True)
    right = _sequence(inputs['population'], _MAX_INPUTS, empty=True)
    _require(all(item['source'] == OFFICES for item in left))
    _require(all(item['source'] in POPULATION for item in right))
    return inputs['correspondence'], _sequence((*left, *right), _MAX_INPUTS, empty=True), None


def _count(value):
    """Integer counts only. Avoid rounding under a caller's Decimal context."""
    if type(value) not in (str, int, Decimal):
        return None
    token = str(value)
    if not re.fullmatch(r'[0-9]{1,18}(?:[.,]0{1,10})?', token):
        return None
    return int(re.split('[.,]', token)[0])


def _evaluate(item, row, coordinate, metric, integrated):
    entity, perimeter, day = coordinate
    count = _count(row.get('value'))
    if row.get('projection_restriction'):
        return 'restricted'
    if row['period_kind'] != 'as_of' or row['period'] != day:
        return 'measurement_date'
    population = metric == 'population.total'
    namespace = 'stratbox.regional' if population else 'cbr.published_territory'
    if row['subject_namespace'] != namespace:
        return 'namespace'
    if population:
        if any(row.get(name) not in (None, '', 'stock', 'as_of', 'official_as_of', 'january_stock')
               for name in ('basis', 'value_basis')):
            return 'population_basis'
        if row.get('perimeter') != perimeter or row.get('frequency') != 'annual':
            return 'perimeter_or_frequency'
    elif row.get('perimeter') != 'territorial':
        return 'perimeter'
    if row.get('measure_kind') != 'count' or row.get('unit') != ('person' if population else 'count'):
        return 'quantity'
    if str(row.get('scale')) != '1' and (population or row.get('scale') not in ('', None)):
        return 'scale'
    if not row.get('evidence_ref'):
        return 'missing_source_evidence'
    if row.get('value_status') != 'reported':
        return 'value_' + str(row.get('value_status', 'unknown'))
    if count is None or (not population and _count(row.get('raw_token')) != count):
        return 'invalid_count'
    if population and count == 0:
        return 'zero_population'
    if integrated:
        if item['status'] != 'accepted':
            return 'model_' + _text(item['status'])
        measures = (metric,) if population else (metric, 'offices.' + metric)
        if (item.get('restriction') or not item.get('fact_id') or item.get('measure') not in measures
                or item.get('entity') != entity or _count(item.get('value')) != count
                or item.get('perimeter') != row.get('perimeter') or item.get('period_kind') != 'as_of'
                or item.get('period_start') != day or item.get('period_end') != day
                or item.get('unit') != row['unit'] or item.get('measure_kind') != 'count'
                or str(item.get('scale')) != '1'):
            return 'model_mismatch'
    return ''


def _terms(items, coordinates, by_subject, integrated, context):
    expected = frozenset(coordinates)
    days = {point[2] for point in expected}
    assigned = defaultdict(dict)
    rejected = defaultdict(list)
    for i, item in enumerate(items):
        if i % 256 == 0 and getattr(context, 'checkpoint', None):
            context.checkpoint()
        if integrated and item.get('status') == 'missing':
            continue
        row, target = item['observation'], item['source']
        _require(isinstance(row, Mapping))
        if target != OFFICES and target not in POPULATION:
            continue
        day = row.get('period')
        if day not in days:
            continue
        if target == OFFICES:
            metric = office_metric(row['metric'])
            if metric not in required_office_metrics(day):
                continue
        elif row['metric'] == 'population.total':
            metric = row['metric']
        else:
            continue
        key = _text(item['key'])
        _require(re.fullmatch('[a-f0-9]{64}', item['sha256']) and type(item['ordinal']) is int
                 and item['ordinal'] > 0)
        links = _lookup(by_subject, row, day)
        for link in links:
            coordinate = link['entity'], link['perimeter'], day
            if coordinate not in expected:
                continue
            reason = ('ambiguous_mapping' if len(links) != 1
                      else 'cohort' if link.get('cohort', key) != key
                      else _evaluate(item, row, coordinate, metric, integrated))
            proof = {
                'source': target, 'key': key, 'sha256': item['sha256'], 'ordinal': item['ordinal'],
                'issue': item.get('issue', ''), 'namespace': row['subject_namespace'],
                'period_kind': row['period_kind'], 'frequency': row.get('frequency'),
                'kind': row.get('measure_kind'), 'unit': row.get('unit'), 'scale': str(row.get('scale') or '1'),
                'basis': row.get('basis') or row.get('value_basis'), 'census_basis': row.get('census_basis'),
                'reference': row.get('evidence_ref'), 'metric': row['metric'], 'token': row.get('raw_token'),
                'source_definition': row.get('definition_identity'),
                'source_method': row.get('methodology_identity'), 'source_reference': row.get('reference_identity'),
                'status': row.get('value_status'), 'value': _count(row.get('value')),
                'subject': row['subject'], 'period': day, 'perimeter': row.get('perimeter'),
                'dimensions': _dimensions(row), 'agreement': link['evidence'],
            }
            if metric in assigned[coordinate]:
                reason = 'duplicate_operand'
            if reason:
                rejected[coordinate].append((metric, reason, proof))
            else:
                assigned[coordinate][metric] = (proof, item.get('fact_id') if integrated else None)
    return assigned, rejected


def prepare_comparison(inputs, settings=None, context=None):
    """Return only exact pairs to arithmetic, with explicit coordinate omissions."""
    try:
        return _prepare(inputs, context)
    except (KeyError, ValueError, TypeError, AttributeError) as error:
        raise ExecutionFailure('ratio.incompatible_inputs') from error


def _prepare(inputs, context):
    inputs = {key: value for key, value in inputs.items() if value is not None}
    coordinates = _scope(inputs['scope'])
    correspondence, items, pin = _routed(inputs)
    by_subject = _mapping(correspondence)
    reference = fingerprint(('reporting_perimeters', correspondence))
    assigned, rejected = _terms(items, coordinates, by_subject, pin is not None, context)
    left, right, matched, gaps = [], [], [], []
    office_keys_present, population_keys_present = [], []
    for coordinate in coordinates:
        entity, perimeter, day = coordinate
        needed = required_office_metrics(day)
        parts = assigned[coordinate]
        failures = rejected[coordinate]
        missing = tuple(metric for metric in (*needed, 'population.total') if metric not in parts)
        office_keys = {parts[metric][0]['key'] for metric in needed if metric in parts}
        if len(office_keys) > 1:
            failures.append(('offices.stationary', 'mixed_release', tuple(sorted(office_keys))))
        invalid = {name for name, *_ in failures}
        if not invalid.intersection((*needed, 'offices.stationary')) and all(name in parts for name in needed):
            office_keys_present.append(coordinate)
        if 'population.total' in parts and 'population.total' not in invalid:
            population_keys_present.append(coordinate)
        if missing or failures:
            failures.sort(key=fingerprint)
            gaps.append(dict(coordinate=coordinate, missing=missing, rejected=tuple(failures),
                             present=tuple(parts[name][0] for name in sorted(parts))))
            continue
        components = tuple(parts[name][0] for name in needed)
        population = parts['population.total'][0]
        fact_ids = tuple(parts[name][1] for name in (*needed, 'population.total')) if pin else ()
        if pin and len(set(fact_ids)) != len(fact_ids):
            gaps.append(dict(coordinate=coordinate, missing=(), rejected=(('facts', 'repeated_fact', fact_ids),)))
            continue
        method = fingerprint((DENSITY_ID, 'annual_as_of', needed, DENSITY_SIGNATURE.identity))
        common = dict(
            subject_namespace='stratbox.regional', subject=entity, perimeter=perimeter,
            period=day, period_kind='as_of', frequency='annual', dimensions={}, measure_kind='count',
            scale=Decimal(1), methodology_identity=method, reference_identity=reference,
            parent_fact_ids=fact_ids,
        )
        left.append(dict(common, metric='offices.stationary', unit='count', value_status='derived',
                         value=Decimal(sum(term['value'] for term in components)),
                         definition_identity=fingerprint((OFFICES, needed, 'stationary')),
                         evidence_ref=fingerprint(components),
                         annotations={'components': components, 'excluded_mobile':
                             'mobile_offices' if date.fromisoformat(day) >= _MOBILE_CHANGE else 'mobile_cash_points'}))
        right.append(dict(common, metric='population.total', unit='person', value_status='reported',
                          value=Decimal(population['value']),
                          definition_identity=fingerprint((population['source'], 'population.total', 'january')),
                          evidence_ref=fingerprint(population), annotations={'source': population}))
        matched.append(coordinate)
    coverage = Assessment('complete' if not gaps else 'partial' if matched else 'failed',
                          () if matched else ('comparison.insufficient_coverage',),
                          tuple(map(fingerprint, coordinates)), tuple(map(fingerprint, matched)))
    basis = {
        'method': DENSITY_ID, 'reference_identity': reference, 'requested': coordinates,
        'matched': tuple(matched), 'gaps': tuple(gaps),
        'left': tuple(office_keys_present), 'right': tuple(population_keys_present),
        'rejected': tuple(item['coordinate'] for item in gaps),
        'terms': tuple((num['evidence_ref'], den['evidence_ref']) for num, den in zip(left, right)),
    }
    proof = dict(basis, assessment=coverage, scope_identity=fingerprint(basis), snapshot=pin)
    expected_basis = inputs['scope'].get('expected_basis')
    if expected_basis is not None and expected_basis != proof['scope_identity']:
        raise ExecutionFailure('ratio.semantic_mismatch')
    semantics = {'comparison': proof}
    def operand(rows, role):
        identity = fingerprint((role, proof['scope_identity']))
        use = SourceUse(SourceCoordinate(DENSITY_ID, semantic_identity=identity),
                        role, 'identified', proof['scope_identity'])
        return SourceDataset(DENSITY_ID, tuple(rows), semantics, assessment=coverage, source_uses=(use,))

    return {'numerator': operand(left, 'numerator'), 'denominator': operand(right, 'denominator'),
            'proof': proof, 'gaps': tuple(gaps)}


def verified_density_terms(row, evidence, method):
    """Check all four or seven facts against the same dated component binding as direct R."""
    from decimal import Context, localcontext
    from stratbox.shared.data.calculations import FORMULA_ARITHMETIC_PROFILE
    day, entity, perimeter = row["period"], row["subject"], row["perimeter"]
    if (date.fromisoformat(day).strftime("%m-%d") != "01-01"
            or row["period_kind"] != "as_of" or row["frequency"] != "annual"
            or row["metric"] != method or row["unit"] != "offices/100000-persons"
            or row["measure_kind"] != "ratio" or row["value_status"] != "derived"
            or row["subject_namespace"] != "stratbox.regional" or Decimal(row["scale"]) != 1
            or not all(row.get(k) for k in ("definition_identity", "methodology_identity",
                                             "reference_identity", "perimeter", "subject"))):
        raise ValueError("universe.derived_measure_invalid")
    parents = row["parent_fact_ids"]
    required = set(required_office_metrics(day))
    numbers, links = {}, []
    if len(parents) != len(required) + 1 or len(set(parents)) != len(parents):
        raise ValueError("universe.derived_coverage_invalid")
    for fact_id in sorted(parents):
        source = evidence.get(fact_id)
        if (not source or source["entity"] != entity or source["period_kind"] != "as_of"
                or source["period_start"] != day or source["period_end"] != day
                or source["measure_kind"] != "count" or Decimal(source["scale"]) != 1):
            raise ValueError("universe.derived_parent_invalid")
        raw = source["observation"]
        if source["source"] == OFFICES and source["unit"] == "count":
            role = office_metric(raw["metric"])
            if (role not in required or source["perimeter"] not in {"territorial", perimeter}
                    or source["measure"] != "offices." + role):
                raise ValueError("universe.derived_component_invalid")
        elif (source["source"] in POPULATION and source["unit"] == "person"
              and raw["metric"] == source["measure"] == "population.total" and source["perimeter"] == perimeter):
            role = "population"
        else:
            raise ValueError("universe.derived_parent_invalid")
        number = Decimal(source["value"])
        if role in numbers or number < 0 or number != number.to_integral_value():
            raise ValueError("universe.derived_parent_invalid")
        numbers[role] = number
        links.append((fact_id, source["value"]))
    population = numbers.pop("population", None)
    if not population or population != Decimal(row["denominator_value"]) or set(numbers) != required:
        raise ValueError("universe.derived_denominator_invalid")
    profile = FORMULA_ARITHMETIC_PROFILE
    with localcontext(Context(prec=profile.precision, rounding=profile.rounding,
                              Emin=profile.emin, Emax=profile.emax, clamp=profile.clamp)):
        numerator = sum(numbers.values())
        amount = numerator / population * 100000
    if row["value"] != amount:
        raise ValueError("universe.derived_value_mismatch")
    terms = {k: row[k] for k in ("subject", "subject_namespace", "metric", "period", "period_kind",
             "frequency", "perimeter", "definition_identity", "methodology_identity", "reference_identity",
             "measure_kind", "value_status", "unit", "scale", "value", "denominator_value")}
    terms.update(dimensions=row.get("dimensions", {}), numerator_value=numerator, components=numbers,
                 derivation_basis=row["derivation_basis"], numerator_evidence=row["evidence_ref"],
                 denominator_evidence=row["denominator_evidence_ref"],
                 multiplier=100000, arithmetic=profile.revision, parent_fact_ids=sorted(parents))
    return terms, links
