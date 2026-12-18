"""Regional profile admission, contextual matching and lossless column transformations."""

from collections import Counter
from dataclasses import FrozenInstanceError
from datetime import date
from hashlib import sha256
import json
import math

import pytest

from stratbox.shared.reference.assets import ReferenceError, load_reference
from stratbox.shared.reference.geography import (
    EDITION, ROWS, RegionalResolutionError, format_regions, order_regions, registry_bytes,
    registry_digest, replace_regions, resolve_region, resolve_regions, resolve_row, review_region_aliases,
)
from stratbox.shared.reference.geography._regional_data import _decode

OFFICES = 'cbr.service_network.territorial_offices'
INDUSTRY = 'cbr.corporate_lending.debt_0105a'
SCOPE = 'cbr.project_finance.escrow'


def test_edition_is_complete_and_has_an_exact_published_identity():
    raw = registry_bytes()
    assert raw == load_reference('stratbox.shared.reference.geography').read('regional')
    assert registry_digest() == sha256(raw).hexdigest()
    assert json.loads(raw)['edition'] == EDITION == '2026-12-17'
    assert len(ROWS) == len({r.row_id for r in ROWS}) == 103
    assert len({r.geo_id for r in ROWS}) == 101
    assert len({r.short_ru.casefold() for r in ROWS}) == 103
    assert [r.display_order for r in ROWS] == list(range(1, 104))
    assert [r.display_ru for r in ROWS[-3:]] == ['КРЫМСКИЙ ФЕДЕРАЛЬНЫЙ ОКРУГ', 'ЗАРУБЕЖОМ', 'Прочее']
    assert all(not r.display_parent_id for r in ROWS[96:])
    districts = Counter(r.display_parent_id for r in ROWS if r.map_0105a)
    assert list(districts.values()) == [18, 11, 8, 7, 14, 6, 10, 11]
    with pytest.raises(FrozenInstanceError):
        ROWS[0].short_ru = 'changed'


@pytest.mark.parametrize('damage', ['duplicate', 'parent', 'mismatched_alias', 'code'])
def test_semantic_validation_rejects_conflicting_editions(damage):
    doc = json.loads(registry_bytes())
    if damage == 'duplicate':
        doc['label_rules'].append(doc['label_rules'][0])
    elif damage == 'parent':
        doc['rows'][2]['display_parent_id'] = doc['rows'][3]['geo_id']
    elif damage == 'mismatched_alias':
        doc['label_rules'][0]['row_id'] = ROWS[1].row_id
    else:
        doc['fns_code_examples'][0]['source_code'] = 1
    with pytest.raises(ReferenceError):
        _decode(json.dumps(doc).encode())


def test_all_label_rules_resolve_in_their_declared_context():
    rules = json.loads(registry_bytes())['label_rules']
    assert len(rules) == 202
    for rule in rules:
        role = 'rf_total' if rule['guard'] == 'rf_total' else ''
        if rule['guard'] == 'nested':
            role = 'exclusive' if 'without-' in rule['row_id'] else 'inclusive'
        m = resolve_region(rule['alias'], source=rule['source_family'], role=role, as_of=date(2015, 6, 1))
        assert (m.geo_id, m.row_id or '', m.rule_id) == (rule['geo_id'], rule['row_id'], rule['rule_id'])
        assert m.registry_sha256 == registry_digest()


def test_all_source_codes_require_text_and_validate_the_name():
    codes = json.loads(registry_bytes())['fns_code_examples']
    assert len(codes) == 177
    for item in codes:
        ctx = dict(source=item['source_family'], as_of=date.fromisoformat(item['as_of']))
        code = item['source_code']
        assert len(code) == 2
        m = resolve_region(item['source_label'], code=code, **ctx)
        assert (m.geo_id, m.row_id or '') == (item['geo_id'], item['row_id'])
        assert resolve_region(code, **ctx).geo_id == m.geo_id
    assert resolve_row('01', source='fns.sme', as_of=date(2020, 12, 10)) is None
    assert resolve_region('Москва', source='fns.sme', code='50').status == 'code_conflict'
    assert resolve_region('Республика Адыгея', source='fns.sme', code='1').status == 'code_conflict'
    with pytest.raises(TypeError):
        resolve_row('Республика Адыгея', source='fns.sme', code=1)


def test_source_codes_are_not_independent_row_keys_or_undated_history():
    ctx = dict(source='fns.1yur', as_of=date(2012, 1, 1), code='50')
    assert resolve_row('Московская область', **ctx) == ROWS[11].row_id
    aggregate = resolve_region('Московская область и г.Байконур', **ctx)
    assert aggregate.status == 'source_only' and not aggregate.row_id
    assert resolve_region('г.Байконур', source='fns.1yur').status == 'source_only'
    historical = dict(source='fns.1yur', role='federal_district')
    assert resolve_row('Крымский ФО', as_of=date(2015, 6, 1), **historical) == ROWS[-3].row_id
    assert resolve_row('Крымский ФО', as_of=date(2026, 12, 1), **historical) is None


def test_all_qualified_cbr_rows_agree_with_their_keys_and_published_labels():
    for row in ROWS[:96]:
        for series in (INDUSTRY, 'cbr.corporate_lending.issuance_0104a'):
            assert resolve_row(row.source_0105a_label, source=series,
                               code=row.source_0105a_code) == row.row_id
    assert resolve_row('Москва', source=INDUSTRY, code=ROWS[11].source_0105a_code) is None
    assert resolve_row('0105a_region_024', source=INDUSTRY) == ROWS[23].row_id
    assert resolve_row('0105a_region_024') is None
    for row in ROWS:
        assert resolve_row(row.row_id) == row.row_id
        if row.kind == 'federal_district' and row.perimeter_id != 'historical':
            assert resolve_row(row.short_ru) == row.row_id
            assert resolve_row(row.display_ru.replace('ФЕДЕРАЛЬНЫЙ ОКРУГ', 'ФО')) == row.row_id
    assert resolve_row('iso3166-2:RU-MOW') == resolve_row('RU-MOW') == resolve_row('sb-ru:moscow')
    assert resolve_row('iso3166-1-alpha2:RU') == ROWS[0].row_id


def test_ambiguous_perimeters_and_source_roles_never_become_generic_replacements():
    assert resolve_region('Тюменская область', source='fns.sme', code='72').status == 'perimeter_required'
    assert resolve_row('RU-TYU') is None
    assert resolve_row('Тюменская область', source=OFFICES) is None
    assert resolve_row('Тюменская область', source=OFFICES, role='inclusive') == ROWS[68].row_id
    assert resolve_row('Архангельская область без учёта: Ненецкий АО',
                       source=OFFICES, role='exclusive') == ROWS[25].row_id
    assert resolve_row('Архангельская область (без НАО)', role='inclusive') is None
    assert resolve_row('Итого', source=SCOPE) is None
    assert resolve_row('Итого', source=SCOPE, role='rf_total') == ROWS[0].row_id
    assert resolve_row('Москва', role='federal_district') is None
    assert resolve_row('Прочее') is None
    assert resolve_row('Прочее', source='frank_rg.region-column') == ROWS[-1].row_id
    assert resolve_row('За рубежом', source='cbr.legacy-region-column') == ROWS[-2].row_id


def test_column_resolution_preserves_repetitions_missing_values_and_unresolved_text():
    labels = ['г.Москва', 'Московская область', 'г. Москва', 'Алтай', None, 'Регион X', 'регион\xa0X']
    expected = ['Москва', 'Моск. обл.', 'Москва', 'Алтай', None, 'Регион X', 'регион\xa0X']
    matches = resolve_regions(labels)
    assert format_regions(matches, 'short') == replace_regions(labels, 'short') == expected
    assert format_regions(matches, 'raw') == labels
    assert matches[3].status == 'ambiguous' and len(matches[3].candidates) == 2
    assert [group.count for group in review_region_aliases(matches)] == [1, 2]
    with pytest.raises(RegionalResolutionError) as failure:
        replace_regions(labels, strict=True)
    assert failure.value.issues == ((3, 'ambiguous'), (5, 'unmatched'), (6, 'unmatched'))
    assert format_regions(matches, 'raw') == labels


def test_pandas_columns_align_by_position_and_retain_the_index_and_nulls():
    pd = pytest.importorskip('pandas')
    labels = pd.Series(['Москва', 'Итого', pd.NA, float('nan')], index=[1, 1, 4, 7], name='label', dtype=object)
    codes = pd.Series(['77', '', pd.NA, None], index=labels.index)
    result = replace_regions(labels, 'short', source=['fns.sme', SCOPE, '', ''],
                             code=codes, role=['region', 'rf_total', '', ''])
    assert result.index.equals(labels.index) and result.name == labels.name
    assert result.tolist()[:2] == ['Москва', 'РФ']
    assert result.iloc[2] is pd.NA and math.isnan(result.iloc[3])
    assert labels.iloc[1] == 'Итого'

    class LabelColumn(pd.Series):
        pass

    subclass = LabelColumn(labels)
    resolved = resolve_regions(subclass)
    assert isinstance(resolved, pd.Series)
    assert resolved.index.equals(labels.index) and resolved.name == labels.name
    assert [row.status for row in resolved.iloc[2:]] == ['missing', 'missing']
    with pytest.raises(ValueError):
        replace_regions(labels, code=codes.iloc[::-1])
    with pytest.raises(ValueError):
        replace_regions(labels, role=['region'])


def test_ordering_distinguishes_absence_from_zero_and_rejects_duplicate_coordinates():
    grid = order_regions(['Москва', 'РФ'], [0, 7])
    assert list(grid) == [r.row_id for r in ROWS]
    assert grid[ROWS[0].row_id] == 7 and grid[ROWS[19].row_id] == 0
    assert grid[ROWS[11].row_id] is None
    with pytest.raises(ValueError, match='Duplicate'):
        order_regions(['Москва', 'г.Москва'], [None, 3])
    with pytest.raises(RegionalResolutionError):
        order_regions([None], [4])


def test_population_bulletins_keep_both_oblast_perimeters_and_federal_cities():
    source = 'rosstat.population_municipalities'
    labels = (
        'г. Москва - город федерального значения ', 'г Москва - город федерального значения',
        'Архангельская область, включая Ненецкий автономный округ',
        'Архангельская область без Ненецкого автономного округа',
        'г. Санкт-Петербург - город федерального значения',
        'г Санкт-Петербург - город федерального значения',
        'г Севастополь - город федерального значения', 'Чувашская Республика',
        'Тюменская область включая автономные округа',
        'Тюменская область (кроме Ханты-Мансийского автономного округа - Югры и Ямало-Ненецкого автономного округа)',
    )
    positions = (20, 20, 24, 26, 33, 33, 42, 57, 69, 72)
    assert replace_regions(labels, 'row_id', source=source, strict=True) == tuple(
        ROWS[position - 1].row_id for position in positions)
    assert resolve_row('Тюменская область', source=source) is None


def test_industrial_production_declared_nesting_and_footnotes_are_source_scoped():
    source = 'rosstat.socioeconomic_regions.industrial_production'
    labels = (
        'Архангельская область', 'в том числе               Ненецкий автономный округ',
        'Архангельская область без автономного округа', 'Чувашская Республика',
        'Тюменская область ', 'в том числе:                     Ханты-Мансийский       автономный округ - Югра ',
        'Тюменская область \nбез автономных округов ',
        'Дальневосточный федеральный округ1', 'Дальневосточный федеральный округ2',
    )
    positions = (24, 25, 26, 57, 69, 70, 72, 85, 85)
    assert replace_regions(labels, 'row_id', source=source, strict=True) == tuple(
        ROWS[position - 1].row_id for position in positions)
    assert all(resolve_row(label, source='fns.sme') is None for label in labels)
    assert resolve_row('Дальневосточный федеральный округ3', source=source) is None


def test_fns_perimeter_evidence_is_mandatory_and_scoped_to_one_exact_release(monkeypatch):
    from stratbox.shared.reference.geography import _regional_match

    doc = json.loads(registry_bytes())
    label, day = 'Архангельская область', date(2026, 12, 1)
    args = dict(source='fns.1yur', code='29', as_of=day)
    for role in ('', 'inclusive', 'exclusive'):
        assert resolve_region(label, role=role, **args).status == 'perimeter_required'
    rule = dict(source_family='fns.1yur', as_of=day.isoformat(), source_code='29',
                row_id=ROWS[23].row_id, rule_id='test.fns.29', basis='test-only scope')
    doc['fns_perimeters'] = [rule]
    with pytest.raises(ReferenceError):
        _decode(json.dumps(doc).encode())
    rule['evidence'] = 'fixture, table 1, note 4'
    decisions = _decode(json.dumps(doc).encode())[-1]
    monkeypatch.setattr(_regional_match, 'FNS_PERIMETERS', decisions)
    assert resolve_row(label, **args) == ROWS[23].row_id
    assert resolve_row(label, role='exclusive', **args) is None
    assert resolve_row(label, source='fns.1yur', code='29', as_of=date(2026, 11, 1)) is None
    assert resolve_row(label, source='fns.sme', code='29', as_of=date(2026, 12, 10)) is None
    assert resolve_row('Тюменская область', source='fns.1yur', code='72', as_of=day) is None
    rule['source_code'] = '72'
    with pytest.raises(ReferenceError):
        _decode(json.dumps(doc).encode())
