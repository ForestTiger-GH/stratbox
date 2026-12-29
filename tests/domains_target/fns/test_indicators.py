"""Dry comparison planning must not require data, a store or an executor."""
import pytest

from stratbox.sdk.client import StrategyBox
from stratbox.sdk.machine import invoke


def test_catalog_members_and_dated_controls():
    with StrategyBox() as box:
        metrics = box.metrics
        micro = metrics.resolve('fns.sme.registered', dimensions={'size': 'micro', 'entity_class': 'legal_entity'},
                                at='2026-11-10', use='regional')
        assert micro.code == 'M04'
        assert set(micro.member.titles) == {'ru', 'en'}
        assert metrics.resolve('corporate microenterprises').code == 'M04'
        assert micro.scope['fields'] == ('cnt_ul_micro',)
        assert set(micro.scope['controls']) == {'cnt_ul_total', 'cnt_ul_mini', 'cnt_ul_normal'}
        assert metrics.resolve('Y2', at='2021-01-01').scope['gaps'] == ('Y2',)
        assert metrics.resolve('Y2', at='2023-01-01').scope['fields'] == ('c09_1000',)
        assert metrics.resolve('Y2', at='2023-02-01').scope['fields'] == ('c08_1000',)
        assert metrics.resolve('Y3').id != metrics.resolve('Y2').id
        assert metrics.resolve('Y2', at='2023-02-01').scope['parser_controls'] == ('c08_1100', 'c08_1200')
        assert metrics.resolve('Y1', at='2013-05-01').scope['parser_controls'] == ('c01_1020', 'c01_1040')
        with pytest.raises(ValueError):
            metrics.resolve('bankruptcy')
        with pytest.raises(ValueError):
            metrics.resolve('Y3', use='model')
        pair = metrics.explain(('Y2', micro), '2026-12-01')
        assert [item['issue'] for item in pair] == ['2026-12-01', '2026-11-10']
        assert invoke(box, dict(action_id='metrics.explain', parameters=dict(
            members=['Y2', 'M04'], aligned_date='2026-12-01')))[1]['fields'][0] == 'cnt_ul_micro'


def test_bilingual_legal_form_labels_are_bound_to_printed_codes():
    from stratbox.domains.russia.fns.common.indicators import MEMBERS, _KIND_NAMES
    from stratbox.domains.russia.fns.common.mappings import KINDS

    assert _KIND_NAMES.keys() == KINDS.keys()
    assert len(MEMBERS) == 123
    for role, expected in (('1100', 'Коммерческие организации'), ('1200', 'Некоммерческие организации')):
        for concept in ('Y1', 'Y2', 'Y3'):
            item = MEMBERS[concept + '.' + role]
            assert item.titles['ru'].endswith(expected)
            assert item.titles['en'].endswith(_KIND_NAMES[role][1])
            assert item.dimension_values['legal_kind'] == KINDS[role]
