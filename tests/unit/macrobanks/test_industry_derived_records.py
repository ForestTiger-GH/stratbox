"""Nine independent records with exact arithmetic, provenance and use-specific release."""
from dataclasses import replace
from decimal import Decimal
from types import SimpleNamespace

import pytest

from stratbox.domains.russia.cbr.calculations.industry.actions import calculate
from stratbox.domains.russia.cbr.calculations.industry.records import (
    DEBT, ISSUANCE, PROFILE, SHEETS, derive, verify,
)
from stratbox.domains.russia.cbr.common.industry_formulas import AGRICULTURE, COMPONENTS
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.datasets.coverage import StatisticalCoverage
from stratbox.shared.data.datasets.statistical import StatisticalTable


def native(series=DEBT, sheet='debt.rub', *, child=70, edition='a' * 64):
    measure, scope = sheet.split('.')
    flow = series == ISSUANCE
    issue = '2024-03-01'
    name = {'debt': 'debt', 'overdue': 'overdue_debt', 'issued': 'new_loans'}[measure]
    currency = {'rub': 'rubles', 'source_fx': 'foreign_currency_and_precious_metals', 'total': 'total'}[scope]
    rows = []
    for order, code in enumerate(('first', 'second'), 1):
        for i, (metric, value) in enumerate(zip(COMPONENTS, (child if order == 1 else 70, 100, 30, 10, 20))):
            if value is None:
                continue
            rows.append(dict(subject=code, subject_label=code.upper(), subject_kind='region',
                subject_order=order, subject_parent='', subject_namespace='cbr.published_region',
                reporting_date=issue, reference_period='2024-02' if flow else issue,
                period=('2024-02-01', '2024-02-29') if flow else issue,
                period_kind='interval' if flow else 'as_of', measure_kind='flow' if flow else 'stock',
                perimeter='CORPORATE_TOTAL', unit='RUB', scale=Decimal(1_000_000),
                dimensions=(('measure', name), ('currency_scope', currency)), metric=metric,
                value=Decimal(value), value_status='reported', raw_token=str(value),
                evidence_ref=f'sha256:{edition}#Sheet!{chr(66 + i)}{order + 3}'))
    from stratbox.domains.russia.cbr.methods.records.workbooks import PROFILE as NATIVE, _coordinate
    controls = ('workbook',)
    semantics = {}
    if measure == 'overdue':
        controls += ('principal',)
        semantics['principal_identity'] = fingerprint(('principal', edition, sheet))
        for row in rows:
            row['principal'] = (row['value'] * 2, 'reported', row['evidence_ref'].replace('#Sheet!', '#Debt!'))
    for row in rows:
        row['coordinate'] = _coordinate(row)
    keys = tuple(row['coordinate'] for row in rows)
    return StatisticalTable(kind='native', series=series, issue=issue, edition=edition,
        table=sheet, rows=rows, key=NATIVE.key, origin='sha256:' + edition,
        method='cbr.sheet.X', definition=fingerprint((NATIVE.schema, series, sheet)), coverage=StatisticalCoverage(
            scope='selected', expected=keys, observed=keys, controls=controls),
        semantics={'source': 'industry_issuance' if flow else 'industry_debt', 'source_sha256': edition,
                   'sheet': 'Sheet', 'sheet_names': ('Sheet',), 'source_validation_scope': 'full', **semantics})


@pytest.mark.parametrize('series,sheet', [(s, k) for s, sheets in SHEETS.items() for k in sheets])
def test_each_sheet_has_independent_exact_proof(series, sheet):
    source = native(series, sheet)
    for member, value in (('apk', 160), ('lpk', 50)):
        result = derive(source, member)
        assert result.table == member + '.' + sheet
        assert result.parents[0] == source.identity
        if sheet.startswith('overdue.'):
            assert result.parents[1] == source.semantics['principal_identity']
        assert result.rows[0]['value'] == Decimal(value)
        assert result.rows[0]['period'] == source.rows[0]['period']
        assert result.coverage.complete and result.coverage.supports(('first',), use='regional')
        assert set(result.rows[0]) == set(PROFILE.order)
        verify(result)
        with pytest.raises(ValueError):
            derive(result)


def test_absent_or_inconsistent_cancelled_child_is_a_local_gap():
    for value, status in ((None, 'missing'), (101, 'disputed')):
        source = native(child=value)
        strict = derive(source)
        assert strict.rows[0]['value_status'] == status and strict.rows[0]['value'] is None
        assert strict.coverage.observed == ('second',)
        verify(strict)
        arithmetic = derive(source, use='arithmetic')
        assert arithmetic.rows[0]['value'] == 160
        assert len(arithmetic.rows[0]['operands']) == 4
        assert not arithmetic.coverage.supports(('first',), use='regional')
        verify(arithmetic)


def test_selection_reaches_typed_command_and_proof_detects_rewrites():
    context = SimpleNamespace(parameters={'member': 'lpk'}, checkpoint=lambda: None)
    source = native()
    settings = SimpleNamespace(series_id=DEBT, kind='industry_debt')
    result = calculate({'dataset': source}, settings, context)['dataset']
    assert result.rows[0]['value'] == 50
    assert derive(native(edition='b' * 64), 'lpk').identity != result.identity
    row, second = result.rows
    proofs = row['operands']
    tampered = ((AGRICULTURE, 1, *proofs[0][2:]), *proofs[1:])
    for bad in (replace(result, method='fake'), replace(result, parents=('b' * 64,)),
                replace(result, rows=(dict(row, operands=tampered), second)),
                replace(result, rows=(dict(row, value=Decimal(51)), second))):
        with pytest.raises(ValueError):
            verify(bad)


def test_repeated_or_mixed_source_cells_cannot_enter_the_proof():
    parent = native()
    for ref in (parent.rows[1]['evidence_ref'], f'sha256:{parent.edition}#Sheet!B44',
                f'sha256:{parent.edition}#Other!B4'):
        changed = replace(parent, rows=(dict(parent.rows[0], evidence_ref=ref), *parent.rows[1:]))
        with pytest.raises(ValueError):
            derive(changed)


def test_csv_replay_verifies_exact_interval_amounts_and_legacy_integer_verifier_stays_separate():
    from stratbox.shared.data.space.statistical_csv import encode_group, verify_group
    source = native(ISSUANCE, 'issued.source_fx', child='70.000000000000000000003')
    for member in ('apk', 'lpk'):
        table = derive(source, member)
        group = encode_group(table, PROFILE, table.coverage.scope)
        result = verify_group(group, PROFILE, table.coverage.scope, purpose='regional')['dataset']
        assert result.identity == table.identity
        if member == 'lpk':
            assert result.rows[0]['value'] == Decimal('49.999999999999999999997')
        with pytest.raises(ValueError):
            encode_group(replace(table, definition='other'), PROFILE, table.coverage.scope)


@pytest.mark.parametrize('amount,status,expected', [(None, 'missing', 'missing'), (20, 'reported', 'disputed')])
def test_local_principal_failure_is_preserved_in_overdue_proofs(amount, status, expected):
    parent = native(sheet='overdue.rub')
    first = parent.rows[0]
    row = dict(first, principal=(amount, status, first['principal'][2]))
    table = derive(replace(parent, rows=(row, *parent.rows[1:])))
    assert table.rows[0]['value_status'] == expected and table.rows[0]['value'] is None
    assert table.rows[1]['value'] == 160
    verify(table)


@pytest.mark.parametrize('action', ['command.calculate.formula', 'operation.calculate.formula'])
def test_public_formula_binding_forwards_the_chosen_member(action):
    from stratbox.sdk import StrategyBox
    with StrategyBox() as box:
        with box.invoke(action, target='cbr.corporate_lending.debt_apk', inputs={'dataset': native()},
                        parameters={'member': 'lpk', 'use': 'regional'}) as result:
            assert result.outcome == 'succeeded', result.diagnostics
            table = result.output('dataset')
            assert table.table == 'lpk.debt.rub'
            assert table.rows[0]['value'] == 50
