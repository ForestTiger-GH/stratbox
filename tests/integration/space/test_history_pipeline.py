"""Managed CBR histories keep publication evidence separate from workbook columns."""


from openpyxl import load_workbook

from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.history.naming import SOURCE
from stratbox.sdk.analytical.history.naming import SOURCES
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication
from tests.integration.space.test_history_reuse import _AUGUST, _BASE, _JULY, _MEDIA, _url
from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book


def _page(*urls):
    return ''.join(f'<a href="{url}">Escrow</a>' for url in urls).encode(), 'text/html'


def test_open_escrow_rechecks_just_one_index_and_fills_an_added_issue(tmp_path):
    index, july, august = _url(SOURCE), _BASE + '01072022.xlsx', _BASE + '01082022.xlsx'
    raw = _ten_measure_publication()
    http = ResourceHTTP({index: _page(july), july: (raw, _MEDIA), august: (raw, _MEDIA)})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('escrow_history', date_from=_JULY)
        assert http.requests == [index, july]
        assert first.outcome == 'partial'
        again = space.run('escrow_history', date_from=_JULY)
        assert http.requests == [index, july, index]
        assert again.manifest['reused_from'] == first.run_id
        assert again.manifest['reuse'] == {'products': 1, 'requests': 1, 'computed': 0}
        assert again.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        assert again.manifest['coverage']['fulfillment'] == first.manifest['coverage']['fulfillment']
        http.resources[index] = _page(july, august)
        changed = space.run('escrow_history', date_from=_JULY)
        assert http.requests == [index, july, index, index, august]
        assert 'reused_from' not in changed.manifest
        assert changed.manifest['metrics']['periods'] == [_JULY, _AUGUST]
        assert changed.manifest['metrics']['sources'][0]['reused']
        book = load_workbook(changed.files(role='wiki')[0], data_only=True)
        try:
            assert len(book.sheetnames) == 10
            assert tuple(book['КДКД'][c].value for c in ('B5', 'C5')) == (12.25, 12.25)
        finally:
            book.close()


def test_local_escrow_new_file_and_incomplete_selection_invalidate_snapshot(tmp_path):
    raw = _ten_measure_publication()
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(SOURCE) / '01072022.xlsx').write_bytes(raw)
        first = space.run('escrow_history')
        first.files(role='wiki')[0].unlink()
        repeat = space.run('escrow_history')
        assert repeat.manifest.get('reused_from') == first.run_id
        assert repeat.files(role='wiki')[0].is_file()
        assert repeat.manifest['reuse']['requests'] == 0
        (space.incoming(SOURCE) / '01082022.xlsx').write_bytes(raw)
        added = space.run('escrow_history')
        assert 'reused_from' not in added.manifest
        assert added.manifest['metrics']['periods'] == [_JULY, _AUGUST]
        missing = space.run('escrow_history', issues=(_JULY, '2022-09-01'))
        assert 'reuse_basis' not in missing.manifest
        assert not missing.product_refs


def test_managed_industry_published_metric_survives_missing_metric_and_preserves_period(tmp_path):
    day = '2026-06-01'
    with DataSpace.open(tmp_path, mode='offline', parallelism=1) as space:
        file = space.incoming(SOURCES['issuance']) / '01_04_A_New_loans_corp_20260601.xlsx'
        file.write_bytes(_book(date_text='Май 2026'))
        result = space.run('industry_apk', series=('issuance',), issues={'issuance': (day,)},
                           industry_codes=('absent', 'apk', 'total'))
        assert result.outcome == 'partial', result.manifest.get('failure')
        assert 'reuse_basis' not in result.manifest
        series = result.manifest['metrics']['series']['issuance']
        assert sorted(series['products']) == ['apk', 'total']
        assert series['sources'][0]['unavailable_metrics'] == ['absent']
        publication = series['sources'][0]
        assert publication['formula_uses']['apk'] != publication['accepted_use']
        assert publication['accepted_use']['value_identity'] == result.records_refs[0].metadata['identity']
        original = {}
        for code, expected in (('apk', 174), ('total', 3000)):
            info = series['products'][code]
            assert info['included_issues'] == [day]
            path = next(p for p in result.files(role='wiki') if p.name == info['name'])
            book = load_workbook(path, data_only=True)
            try:
                assert len(book.sheetnames) == 3
                assert book['итого']['B3'].value == '05.2026'
                assert book['итого']['B4'].value == expected
                original[path.name] = {sheet.title: tuple(sheet.values) for sheet in book}
            finally:
                book.close()
        # Change the request and product key to force a fresh render from the
        # retained grid, without re-reading the full accepted source dataset.
        delta = space.run('industry_apk', series=('issuance',), date_from=day, geography_policy='strict')
        delta_series = delta.manifest['metrics']['series']['issuance']
        assert delta_series['sources'][0]['records_reused']
        assert delta_series['sources'][0]['accepted_use'] == publication['accepted_use']
        assert delta_series['sources'][0]['formula_uses'] == publication['formula_uses']
        assert delta.manifest['metrics']['durable_reuse']['operation.product.retain']['miss'] == 2
        assert len(delta.product_refs) == 2
        for path in delta.files(role='wiki'):
            book = load_workbook(path, data_only=True)
            try:
                assert {sheet.title: tuple(sheet.values) for sheet in book} == original[path.name]
            finally:
                book.close()
        repeated = space.run('industry_apk', series=('issuance',), date_from=day, geography_policy='strict')
        assert repeated.manifest['reused_from'] == delta.run_id
        limited = space.run('industry_apk', series=('issuance',), industry_codes=('total',), max_history_rows=1)
        assert not limited.product_refs and 'reuse_basis' not in limited.manifest


def test_unavailable_index_is_checked_once_and_does_not_confirm_stale_products(tmp_path):
    index, july = _url(SOURCE), _BASE + '01072022.xlsx'
    http = ResourceHTTP({index: _page(july), july: (_ten_measure_publication(), _MEDIA)})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('escrow_history', date_from=_JULY)
        assert 'reuse_basis' in first.manifest
        http.resources[index] = OSError('publisher unavailable')
        again = space.run('escrow_history', date_from=_JULY)
        assert http.requests == [index, july, index]
        assert 'reuse_basis' not in again.manifest and 'reused_from' not in again.manifest
        assert again.manifest['coverage']['groups']['publication_indexes']['failed'] == 1
        assert again.product_refs and again.outcome == 'partial'


def test_selective_evidence_read_checks_occurrence_fields_and_budget():
    from dataclasses import replace
    import pytest
    from stratbox.sdk import StrategyBox
    from stratbox.shared.data.materials.carriers import Material
    from stratbox.shared.errors import StratboxError

    original = Material(_ten_measure_publication(), source_id=SOURCE, metadata={'issue_id': _JULY})
    with StrategyBox() as box:
        with box.invoke('operation.series.extract_workbook', target=SOURCE,
                        inputs={'material': original, 'issue': _JULY}, parameters={'format': 'xlsx'}) as result:
            ref = result.require().accepted_use('dataset')
        fields = ('source_uses', 'assessment')
        selected = box.evidence.accepted(ref, proof_fields=fields)
        full = box.evidence.accepted(ref)
        assert selected['source_uses'] and all(selected[name] == full[name] for name in fields)
        assert selected['record_ref'] == full['record_ref']
        for invalid in (('unregistered_field',), ('assessment', 'assessment')):
            with pytest.raises(StratboxError):
                box.evidence.accepted(ref, proof_fields=invalid)
        with pytest.raises(StratboxError):
            box.evidence.accepted(ref, proof_fields=fields, max_bytes=1)
        with pytest.raises(StratboxError):
            box.evidence.accepted(replace(ref, value_identity='another'), proof_fields=fields)
