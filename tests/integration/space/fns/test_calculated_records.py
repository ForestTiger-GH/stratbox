"""Numerical, public-action and restart gates for the approved subtotal identities."""
from dataclasses import replace

import pytest

from stratbox.domains.russia.fns.calculations.register_subtotals import subtotal
from stratbox.domains.russia.fns.common.record_profiles import PROFILES
from stratbox.domains.russia.fns.methods.records import project, read_wide
from stratbox.sdk import DataSpace, StrategyBox
from stratbox.sdk.space.acquisition.sources import invoke
from stratbox.shared.data.space.statistical_csv import encode_group, verify_group
from .test_record_profiles import fixture


def _data(name, old=b'!', new=b'!'):
    series, issue, data = fixture(name)
    return read_wide(series, issue, data.replace(old, new), name)


def test_r4_to_calculated_to_standalone_replay():
    source = _data('R4')
    identity = source.identity
    total = subtotal(source, 'M02')
    assert total.kind == 'derived' and total.rows[0]['value'] == 13172
    assert total.rows[0]['value_status'] == 'derived'
    assert [part[0] for part in total.rows[0]['operands']] == ['M04', 'M05', 'M06']
    assert len(set(total.parents)) == 3 and total.origin == identity
    assert source.identity == identity and all(row['member'] != 'M02' for row in source.rows)
    group = encode_group(total, PROFILES['RD'], total.coverage.scope)
    assert verify_group(group, PROFILES['RD'], total.coverage.scope)['dataset'] == total
    with pytest.raises(ValueError):
        encode_group(replace(total, method='revised'), PROFILES['RD'], total.coverage.scope)
    with pytest.raises(ValueError):
        encode_group(replace(total, parents=total.parents[:-1]), PROFILES['RD'], total.coverage.scope)
    for name, value in (('M03', 6), ('M10', 13170), ('M11', 4), ('M12', 4)):
        assert subtotal(source, name).rows[0]['value'] == value


def test_published_wins_missing_protected_and_zero_are_distinct():
    reported = subtotal(_data('R5'), 'M02')
    assert reported.kind == 'native' and reported.rows[0]['value_status'] == 'reported'
    for marker in (b'', b'*'):
        with pytest.raises(ValueError):
            subtotal(_data('R4', b'13169', marker), 'M02')
        source = _data('R5', b'13172', marker)
        with pytest.raises(ValueError):
            subtotal(source, 'M02')
        with pytest.raises(ValueError):
            subtotal(project(source, (), profile='R4'), 'M02')
    zero = _data('R4', b'13178,13169,2,1', b'6,0,0,0')
    assert subtotal(zero, 'M02').rows[0]['value'] == 0
    with pytest.raises(ValueError):
        subtotal(_data('R4'), 'M04')


def test_direct_operations_and_commands():
    source = _data('R4')
    with StrategyBox() as box:
        for prefix in ('command', 'operation'):
            result = invoke(box, prefix + '.calculate.formula', {'dataset': source},
                            'fns.register_subtotals', member='M02')
            assert result['dataset'] == subtotal(source, 'M02')
            dated = invoke(box, prefix + '.observations.standardise', {'dataset': source},
                           source.series, properties=('aligned_date',))
            assert dated['dataset'].properties == ('aligned_date',)
            assert dated['applications'] == dated['dataset'].receipts
            aligned = invoke(box, prefix + '.observations.align', {'dataset': dated['dataset']}, source.series)
            assert aligned['dataset'].properties[-1] == 'comparable'
            assert 'assessment' in aligned


def test_calculated_records_reopen_in_a_new_offline_session(tmp_path):
    calculated = subtotal(_data('R4'), 'M02')
    scope = calculated.coverage.scope
    with DataSpace.open(tmp_path, mode='offline') as space:
        saved = space.retain_records(dataset=calculated, profile='RD', selection=scope)
        ref, = saved['references']
        assert not space.inventory(calculated.series, role='originals')
    with DataSpace.open(tmp_path, mode='offline', create=False) as fresh:
        selected = fresh.resolve(calculated.series, 'records', calculated.issue, profile='RD', selection=scope)
        assert selected == ref
        replay = fresh.open_records(selected, profile='RD', selection=scope)['dataset']
        assert replay.identity == calculated.identity and replay.parents == calculated.parents
        assert replay.rows[0]['value_status'] == 'derived'
        with pytest.raises(ValueError):
            fresh.open_records(selected, profile='R5', selection=scope)
