"""One scientific comparison, two fully evidenced entrances."""
from dataclasses import replace
from datetime import date
from decimal import Decimal, ROUND_DOWN, localcontext

import pytest

from stratbox.actions.catalog.neutral import CALCULATIONS, DENSITY_ID, calculation_scope
from stratbox.actions.model.targets import CalculationTarget
from stratbox.sdk import StrategyBox
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.portable import restore_tree
from stratbox.shared.data.datasets.calculations import calculate_ratio
from stratbox.shared.data.datasets.comparison import (
    OFFICES, DENSITY_SIGNATURE, prepare_comparison, required_office_metrics,
)
from stratbox.shared.errors.failures import ExecutionFailure

DAY = '2024-01-01'
POP = 'rosstat.population_municipalities'
SETTINGS = CALCULATIONS[DENSITY_ID].commands['command.calculate.ratio'].settings


def records(*, day=DAY, counts=(10, 15, 5), residents=150_000):
    coordinate = dict(date=day, entity='A', perimeter='exclusive')
    left, right, links = [], [], []
    for side, slot, subject, namespace in (
            (OFFICES, left, 'X', 'cbr.published_territory'),
            (POP, right, 'Y', 'stratbox.regional')):
        links.append({'namespace': namespace, 'subject': subject, 'entity': 'A',
                      'perimeter': 'exclusive', 'from': day, 'to': day, 'evidence': 'review'})
        terms = (zip(required_office_metrics(day), counts) if side == OFFICES
                 else [('population.total', residents)])
        for ordinal, (metric, value) in enumerate(terms, 1):
            row = dict(metric=metric, period=day, period_kind='as_of', frequency='annual',
                       subject=subject, subject_namespace=namespace, measure_kind='count',
                       value=value, raw_token=str(value), value_status='reported',
                       scale='1', unit='person' if side == POP else 'count', evidence_ref=f'row:{ordinal}',
                       dimensions={}, perimeter='territorial' if side == OFFICES else 'exclusive')
            slot.append(dict(source=side, key='records/' + side, ordinal=ordinal,
                             sha256='a' * 64 if side == POP else 'b' * 64, observation=row))
    return dict(scope={'coordinates': (coordinate,)}, offices=tuple(left), population=tuple(right),
                correspondence={'edition': 'crosswalk', 'entities': tuple(links)})


def integrated(inputs):
    rows = []
    for index, item in enumerate((*inputs['offices'], *inputs['population'])):
        row = item['observation']
        rows.append(dict(item, status='accepted', fact_id=f'fact{index}', value=str(row['value']),
                         measure=row['metric'], entity='A', unit=row['unit'], scale='1',
                         measure_kind='count', period_start=row['period'], period_end=row['period'],
                         period_kind='as_of', perimeter=row['perimeter']))
    return {'scope': inputs['scope'], 'slice': {
        'snapshot_id': 'view', 'content_sha256': 'c' * 64, 'model': 'economy',
        'rows': tuple(rows), 'correspondence': inputs['correspondence'], 'complete': True}}


def ratio(outputs):
    return calculate_ratio({key: outputs[key] for key in ('numerator', 'denominator')},
                           SETTINGS, {})['dataset']


def test_scope_and_semantic_rule_are_bound_to_actual_ratio():
    rules = calculation_scope(CALCULATIONS).rules
    ref, = CALCULATIONS[DENSITY_ID].lifecycle.qualification_rules
    assert rules[ref.rule_id].scope.key == DENSITY_ID
    assert restore_tree(canonical_tree(DENSITY_SIGNATURE)) == DENSITY_SIGNATURE
    with StrategyBox() as box:
        with box.invoke('operation.comparison.prepare', inputs=records()) as prepared:
            prepared.require()
            values = {key: prepared.output(key) for key in ('numerator', 'denominator')}
        plan = box.prepare('operation.calculate.ratio', target=CalculationTarget(DENSITY_ID),
                           inputs=values)
        with box.submit(plan).result() as calculated:
            calculated.require()
            dataset = calculated.output('dataset')
            assert dataset.rows[0]['value'] == Decimal(20)
            assert dataset.semantics['applicability_outcome'] == 'pass'


@pytest.mark.parametrize('day,components', [('2022-01-01', 6), ('2023-01-01', 3), (DAY, 3)])
def test_density_uses_dated_stationary_components(day, components):
    source = records(day=day, counts=(5,) * components, residents=100_000)
    mobile = dict(source['offices'][0], ordinal=90,
                  observation=dict(source['offices'][0]['observation'], metric='мобильные офисы', value=900))
    source['offices'] += (mobile,)
    result = prepare_comparison(source)
    assert not result['gaps']
    assert ratio(result).rows[0]['value'] == 5 * components
    assert len(required_office_metrics(date(2022, 4, 1))) == 3


def test_replay_equivalent_terms_with_exact_parent_fact_links():
    source = records()
    direct = prepare_comparison(source)
    imported = integrated(source)
    imported['scope']['expected_basis'] = direct['proof']['scope_identity']
    pinned = prepare_comparison(imported)
    actual = ratio(pinned).rows[0]
    assert actual['value'] == ratio(direct).rows[0]['value'] == 20
    assert actual['parent_fact_ids'] == ('fact0', 'fact1', 'fact2', 'fact3')
    assert actual['denominator_value'] == 150_000
    assert restore_tree(canonical_tree(pinned['numerator'])) == pinned['numerator']
    imported['slice']['rows'][0]['status'] = 'conflict'
    with pytest.raises(ExecutionFailure) as failure:
        prepare_comparison(imported)
    assert failure.value.code == 'ratio.semantic_mismatch'


def test_partial_retains_unmatched_coordinates_and_zero_is_a_value():
    source = records(counts=(0, 0, 0), residents=50_000)
    source['scope']['coordinates'] += (dict(date=DAY, entity='B', perimeter='exclusive'),)
    prepared = prepare_comparison(source)
    assert ratio(prepared).rows[0]['value'] == 0
    missing, = prepared['gaps']
    assert missing['coordinate'] == ('B', 'exclusive', DAY)
    assert prepared['proof']['assessment'].status == 'partial'
    assert prepare_comparison(records(residents=0))['gaps'][0]['rejected'][0][1] == 'zero_population'


@pytest.mark.parametrize('invalid', ['period', 'perimeter', 'denominator', 'numerator',
                                     'duplicate_mapping', 'token', 'missing_evidence', 'annual_mean'])
def test_operand_scope_mismatch(invalid):
    source = records()
    if invalid == 'period':
        source['offices'][0]['observation']['period'] = '2023-01-01'
    if invalid == 'perimeter':
        source['population'][0]['observation']['perimeter'] = 'inclusive'
    if invalid == 'denominator':
        source['population'] *= 2
    if invalid == 'numerator':
        source['offices'] += (source['offices'][0],)
    if invalid == 'duplicate_mapping':
        source['correspondence']['entities'] *= 2
    if invalid == 'token':
        source['offices'][0]['observation']['raw_token'] = '4**'
    if invalid == 'annual_mean':
        source['population'][0]['observation']['value_basis'] = 'annual_mean'
    if invalid == 'missing_evidence':
        source['population'][0]['observation']['evidence_ref'] = ''
    result = prepare_comparison(source)
    assert result['proof']['assessment'].status == 'failed'
    assert result['proof']['rejected'] == (('A', 'exclusive', DAY),)
    assert result['gaps'] and not result['numerator'].rows and not result['denominator'].rows


def test_no_arithmetic_override_and_no_partial_slice():
    source = records(counts=(1, 0, 0), residents=3)
    prepared = prepare_comparison(source)
    with localcontext() as ctx:
        ctx.prec, ctx.rounding = 3, ROUND_DOWN
        value = ratio(prepared).rows[0]['value']
    assert value == ratio(prepared).rows[0]['value']
    subset = integrated(source)
    subset['slice']['complete'] = False
    with pytest.raises(ExecutionFailure) as failure:
        prepare_comparison(subset)
    assert failure.value.code == 'ratio.incompatible_inputs'
    with pytest.raises(ExecutionFailure) as failure:
        calculate_ratio(prepared, dict(SETTINGS, multiplier=1), {})
    assert failure.value.code == 'ratio.incompatible_inputs'



def test_loss_is_equivalent_across_entrances_only_with_all_rejected_rows():
    inputs = records()
    damaged = inputs['offices'][0]['observation']
    damaged.update(value=None, raw_token='4**', value_status='unparsed')
    inputs['scope']['coordinates'] += (dict(date=DAY, entity='B', perimeter='exclusive'),)
    neighbor = records(counts=(10, 0, 0), residents=50_000)
    for name in ('offices', 'population'):
        for item in neighbor[name]:
            item['observation']['subject'] += '-neighbor'
            item['ordinal'] += 10
        inputs[name] += neighbor[name]
    for link in neighbor['correspondence']['entities']:
        inputs['correspondence']['entities'] += (dict(link, subject=link['subject'] + '-neighbor', entity='B'),)
    direct = prepare_comparison(inputs)
    imported = integrated(inputs)
    for item in imported['slice']['rows']:
        if item['ordinal'] > 10:
            item['entity'] = 'B'
    damaged_row = imported['slice']['rows'][0]
    damaged_row.update(status='unmapped', fact_id=None, value=None, measure=None)
    imported['scope']['expected_basis'] = direct['proof']['scope_identity']
    pinned = prepare_comparison(imported)
    assert direct['gaps'] == pinned['gaps']
    assert pinned['gaps'][0]['rejected'][0][2]['token'] == '4**'
    assert pinned['proof']['matched'] == (('B', 'exclusive', DAY),)
    assert ratio(direct).rows[0]['value'] == ratio(pinned).rows[0]['value'] == 20
    imported['slice']['rows'] = imported['slice']['rows'][1:]
    with pytest.raises(ExecutionFailure) as failure:
        prepare_comparison(imported)
    assert failure.value.code == 'ratio.semantic_mismatch'


def test_scientific_qualification_requires_both_definitions_and_unique_keys():
    valid = prepare_comparison(records(counts=(20, 0, 0), residents=200_000))
    assert ratio(valid).rows[0]['value'] == 10
    left = valid['numerator']
    valid['numerator'] = replace(left, rows=(dict(left.rows[0], definition_identity=None),))
    with pytest.raises(ExecutionFailure) as failure:
        ratio(valid)
    assert failure.value.code == 'calculation.applicability_unproven'
    valid['numerator'] = replace(left, rows=left.rows * 2)
    with pytest.raises(ExecutionFailure) as failure:
        ratio(valid)
    assert failure.value.code == 'ratio.incompatible_inputs'


def test_direct_density_product_excludes_invalid_coordinates():
    from stratbox.actions.products.office_density import direct_content
    prepared = prepare_comparison(records())
    data = direct_content(dict(dataset=ratio(prepared), proof=prepared['proof'], gaps=(),
                               assessment=prepared['proof']['assessment']))
    item, = data.rows
    assert (item['offices'], item['population'], Decimal(item['value'])) == ('30', '150000', 20)
    rejected = prepare_comparison(records(residents=0))
    with pytest.raises(ValueError, match='complete_density_derivation_required'):
        direct_content(dict(dataset=ratio(prepared), proof=rejected['proof'], gaps=rejected['gaps'],
                            assessment=rejected['proof']['assessment']))
