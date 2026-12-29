"""Independent register controls and qualification of a single received body."""
from datetime import date
from types import SimpleNamespace

import pytest

from stratbox.core.commands.decoding import json_decode
from stratbox.domains.russia.fns.common.semantics import SME_RULES
from stratbox.domains.russia.fns.methods.interpretation.sme import interpret_counters
from stratbox.domains.russia.fns.methods.tables.sme import select_records
from stratbox.sdk.space.intake.recognition import check_carrier, sme_date
from stratbox.shared.data.harmonisation.selection import StatisticalSelection
from stratbox.shared.data.materials.carriers import Material

from .fixtures import fixture, encoded


def parse(rows, **parameters):
    ctx = SimpleNamespace(parameters=parameters, checkpoint=lambda: None)
    physical = json_decode({'material': Material(encoded(rows), source_id='fns.sme')}, None, ctx)['physical']
    tables = select_records({'physical': physical}, SME_RULES, ctx)['tables']
    return interpret_counters({'tables': tables}, SME_RULES, ctx)['dataset']


def test_micro_selection_reads_q1_without_individual_entrepreneurs():
    subject = fixture(count=1)[-1]
    subject.update(ssrf='007', cnt_ip_micro=False, extra='unknown', name='published alias')
    scope = StatisticalSelection(roles=('cnt_ul_micro',), dimensions={'geographic_level': '0'})
    dataset = parse([subject], statistical_selection=scope)
    row, = dataset.rows
    assert (row['metric'], row['value'], row['subject']) == ('cnt_ul_micro', 40, '007')
    assert row['raw_token'] == '40' and row['name'] != row['cnt_name']
    assert dataset.semantics['coverage']['selected_complete']
    assert dataset.semantics['coverage']['unmapped_fields'] == ('extra',)
    assert set(dataset.semantics['control_fields']) == {'cnt_ul_total', 'cnt_ul_mini', 'cnt_ul_normal'}
    control, = dataset.semantics['controls']
    assert (control['code'], control['status'], control['expected']) == ('Q1', 'verified', 51)
    assert not any('cnt_ip_' in item['metric'] for item in dataset.semantics['control_rows'])
    with pytest.raises(ValueError, match='nonnegative_integer_required'):
        parse([subject])


def test_register_all_roles_and_direct_six_without_subtotals():
    subject = fixture(count=1)[-1]
    dataset = parse([subject])
    assert tuple(row['metric'] for row in dataset.rows) == SME_RULES.counters
    assert {item['code'] for item in dataset.semantics['controls']} == {'Q1', 'Q2', 'Q3', 'Q4'}
    del subject['cnt_ul_total'], subject['cnt_ip_total']
    dataset = parse([subject])
    assert len(dataset.rows) == 7
    checks = {item['code']: item for item in dataset.semantics['controls']}
    assert checks['Q1']['status'] == 'derived' and checks['Q3']['status'] == 'unverified'
    assert checks['Q4']['status'] == 'verified'
    assert {gap['status'] for gap in dataset.semantics['gaps']} == {'absent'}
    subject['cnt_total'] += 1
    with pytest.raises(ValueError, match='counter_total_inconsistent'):
        parse([subject])


@pytest.mark.parametrize('bad', (True, False, -1, '-1', '1.0'))
def test_selected_counter_requires_exact_nonnegative_integer(bad):
    with pytest.raises(ValueError, match='nonnegative_integer_required'):
        parse([{**fixture(count=1)[-1], 'cnt_ul_micro': bad}], fields=('cnt_ul_micro',))


def test_zero_protected_and_blank_do_not_become_source_candidates():
    subject = fixture(count=1)[-1]
    subject.update(cnt_ul_micro=0, cnt_ul_total='-', cnt_ip_total=None, cnt_total=61)
    dataset = parse([subject])
    assert next(row for row in dataset.rows if row['metric'] == 'cnt_ul_micro')['value'] == 0
    assert not {'cnt_ul_total', 'cnt_ip_total'} & set(dataset.semantics['source_fields'])
    assert {item['status'] for item in dataset.semantics['gaps']} == {'withheld', 'missing'}
    assert all(item['expected'] is None for item in dataset.semantics['controls']
               if item['code'] in ('Q1', 'Q2'))


def test_one_native_date_per_response_text_identifiers_and_duplicates():
    old = fixture(date(2016, 8, 1), count=1)[-1]
    regular = fixture(date(2016, 9, 10), count=2)[-1]
    assert parse([old]).issue_id == '2016-08-01'
    assert parse([regular]).issue_id == '2016-09-10'
    for rows in ([old, regular], [regular, regular], [{**regular, 'ssrf': 1}],
                 [{**regular, 'stat_date': '01.09.2016 00:00:00'}]):
        with pytest.raises(ValueError):
            parse(rows)
    with pytest.raises(ValueError, match='source_date_mismatch'):
        parse([regular], as_of='2016-08-01')


def test_admission_reuses_decoded_evidence(tmp_path, monkeypatch):
    from stratbox.sdk import DataSpace
    from stratbox.core.commands import decoding
    from stratbox.sdk.space.intake import recognition

    observed = []
    original = decoding.json_decode

    def counted(*args, **kwargs):
        physical = original(*args, **kwargs)
        observed.append(physical['physical'])
        return physical

    monkeypatch.setattr(decoding, 'json_decode', counted)
    monkeypatch.setattr(recognition, 'json', SimpleNamespace(
        loads=lambda *a, **k: pytest.fail('A second JSON parse was attempted')))
    with DataSpace.open(tmp_path, mode='offline') as space:
        result = space.process_original('fns.sme', issue='2026-11-10',
            material=encoded(fixture(count=1)), parameters={'fields': ('cnt_ul_micro',)})
    assert result.parse_error is None and len(observed) == 1
    assert sme_date(result.source.physical) == '2026-11-10'
    assert result.source.physical.tokens[(10, 'cnt_ul_micro')] == '40'
    assert {row['metric'] for row in result.dataset.rows} == {'cnt_ul_micro'}


def test_only_the_documented_rar_signature_can_override_a_zip_name():
    signature = b'Rar!\x1a\x07\x00'
    check_carrier('fns.1yur', 'zip', signature, issue='2016-09-01')
    for day, data in (('2016-10-01', signature), ('2016-09-01', b'invalid')):
        with pytest.raises(ValueError):
            check_carrier('fns.1yur', 'zip', data, issue=day)


def test_seven_field_parse_preserves_unread_subtotal_presence():
    from stratbox.domains.russia.fns.calculations.register_subtotals import subtotal
    from stratbox.domains.russia.fns.methods.records import native

    subject = fixture(count=1)[-1]
    fields = tuple(field for field in SME_RULES.counters if field not in ('cnt_ul_total', 'cnt_ip_total'))
    for token in ('-', None, 51):
        parsed = parse([dict(subject, cnt_ul_total=token)], fields=fields)
        assert not parsed.semantics['control_rows']
        with pytest.raises(ValueError):
            subtotal(native(parsed, profile='R4'), 'M02')
    del subject['cnt_ul_total'], subject['cnt_ip_total']
    source = native(parse([subject], fields=fields), profile='R4')
    assert subtotal(source, 'M02').rows[0]['value'] == 51
