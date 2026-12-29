"""Native APK proof requires accepted source scope and complete numeric operands."""
from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace

import pytest

from stratbox.domains.russia.cbr.calculations.industry.actions import AGRICULTURE, REQUIRED, calculate
from stratbox.domains.russia.cbr.domain import DOMAIN
from stratbox.sdk import StrategyBox
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.datasets.models import SourceDataset
from stratbox.shared.data.materials.carriers import Material
from test_cbr_industries_0104a_issuance import _book as issuance_book
from test_cbr_industries_0105a_debt_corp import _workbook_bytes


def _claims(box, run_id):
    return tuple(claim for fact in box.session.journal.read(run_id=run_id)
        if fact.kind == 'acceptance.committed'
        for record in box.session.evidence.acceptance_records(fact)
        for claim in record.get('qualification_claims', ())
        if claim.kind == 'scientific_derivation')


def _material(family, *, blank=False):
    if family == 'debt':
        data = _workbook_bytes(report_date='01.02.2019', kemerovo_name='Кемеровская область')
        filename = '01_05_A_Debt_corp_20190201.xlsx'
        source = 'cbr.corporate_lending.debt_0105a'
    else:
        data = issuance_book(blank_component=blank)
        filename = '01_04_A_New_loans_corp_20190201.xlsx'
        source = 'cbr.corporate_lending.issuance_0104a'
    return Material(data, source_id=source, metadata={'name': filename, 'issue_id': '2019-02-01'}), filename


@pytest.mark.parametrize('family', ('debt', 'issuance'))
def test_exact_accepted_published_inputs_receive_the_declared_native_derivation_claim(family):
    original, filename = _material(family)
    target = 'cbr.corporate_lending.' + family + '_apk'
    with StrategyBox() as box:
        with box.invoke('operation.series.extract_workbook', target=original.source_id,
                inputs={'material': original}, parameters={'source_name': filename}) as source:
            assert source.outcome == 'succeeded', source.diagnostics
            accepted = box.evidence.bind(source.accepted_use('dataset'))
        with box.invoke('command.calculate.formula', target=target,
                inputs={'dataset': accepted}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert result.output('dataset').assessment.complete
            claims = _claims(box, result.run_id)
            assert len(claims) == 1 and claims[0].outcome == 'pass'
            assert claims[0].scope.key == target
            assert claims[0].subject.accepted_use == result.accepted_use('dataset')
            assert claims[0].rule in DOMAIN.calculations[target].lifecycle.qualification_rules
            assert DOMAIN.calculations[target].lifecycle.applicability_mode == 'native_proof'


def test_accepted_partial_published_input_cannot_receive_a_positive_derivation_claim():
    original, filename = _material('issuance', blank=True)
    with StrategyBox() as box:
        with box.invoke('operation.series.extract_workbook', target=original.source_id,
                inputs={'material': original}, parameters={'source_name': filename}) as source:
            assert source.outcome == 'succeeded', source.diagnostics
            assert not source.output('dataset').assessment.complete
            accepted = box.evidence.bind(source.accepted_use('dataset'))
        with box.invoke('command.calculate.formula', target='cbr.corporate_lending.issuance_apk',
                inputs={'dataset': accepted}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            assert not result.output('dataset').assessment.complete
            assert any(row['value'] is None for row in result.output('dataset').rows)
            claims = _claims(box, result.run_id)
            assert len(claims) == 1 and claims[0].outcome == 'unknown'


def _small_dataset():
    rows = tuple({'metric': metric, 'subject_namespace': 'cbr.published_region',
        'subject': 'controlled-region', 'period': '2019-02-01', 'period_kind': 'as_of',
        'reporting_date': '2019-02-01', 'unit': 'RUB', 'scale': Decimal(1000000),
        'measure_kind': 'stock', 'perimeter': 'CORPORATE_TOTAL',
        'value': Decimal(10), 'value_status': 'reported', 'evidence_ref': metric,
        'dimensions': (('measure', 'debt'), ('currency_scope', 'total'))}
        for metric in sorted(REQUIRED))
    return SourceDataset('cbr.corporate_lending.debt_0105a', rows,
        {'source': 'industry_debt'}, '2019-02-01')


@pytest.mark.parametrize('change', (
    {'value': None, 'value_status': 'missing'}, {'unit': 'USD'}, {'scale': Decimal(1)},
    {'perimeter': 'SME'}, {'measure_kind': 'flow'}, {'subject_namespace': 'unreviewed'},
    {'dimensions': (('measure', 'unreviewed'), ('currency_scope', 'total'))},
    {'period': '2019-03-01'}, {'reporting_date': '2019-03-01'},
))
def test_native_scope_mismatch_or_missing_value_never_emits_a_positive_evaluation(change):
    dataset = _small_dataset()
    dataset = replace(dataset, rows=tuple({**row, **change} for row in dataset.rows))
    evaluations = []
    context = SimpleNamespace(parameters={}, checkpoint=lambda: None,
        accepted_input=lambda name: {'selected': name},
        qualify=lambda name, evaluation, **options: evaluations.append(evaluation))
    spec = DOMAIN.calculations['cbr.corporate_lending.debt_apk'].commands['command.calculate.formula']
    calculate({'dataset': dataset}, spec.settings, context)
    assert len(evaluations) == 1 and evaluations[0].outcome == 'unknown'
    assert evaluations[0].findings


def test_missing_component_rows_refuse_before_creating_an_evaluation():
    dataset = _small_dataset()
    dataset = replace(dataset, rows=dataset.rows[:-1])
    evaluations = []
    context = SimpleNamespace(parameters={}, checkpoint=lambda: None,
        accepted_input=lambda name: {'selected': name},
        qualify=lambda name, evaluation, **options: evaluations.append(evaluation))
    spec = DOMAIN.calculations['cbr.corporate_lending.debt_apk'].commands['command.calculate.formula']
    with pytest.raises(ValueError, match='apk_required_industries_missing'):
        calculate({'dataset': dataset}, spec.settings, context)
    assert not evaluations


def test_apk_uses_exact_four_operands_without_requiring_the_lpk_only_operand():
    dataset = _small_dataset()
    dataset = replace(dataset, rows=tuple(row for row in dataset.rows if row['metric'] != AGRICULTURE))
    spec = DOMAIN.calculations['cbr.corporate_lending.debt_apk'].commands['command.calculate.formula']
    context = SimpleNamespace(parameters={'metrics': ('apk',)}, checkpoint=lambda: None)
    (row,) = calculate({'dataset': dataset}, spec.settings, context)['dataset'].rows
    assert row['metric'] == 'apk' and row['value'] == Decimal(40)
    assert set(row['operands']) == REQUIRED - {AGRICULTURE}
