"""An unavailable publisher page leaves local publication evidence intact."""

import pytest

from stratbox.core.network import HttpFailure
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.history.naming import SOURCE
from stratbox.sdk.analytical.history.naming import SOURCES
from tests.integration.notebook_tasks.test_analytical_archives import _PublicationHTTP
from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication
from tests.integration.space.test_history_reuse import _BASE, _JULY, _MEDIA, _url
from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book


def _blocked(index):
    http = _PublicationHTTP()
    http.resources[index] = b'Forbidden', 'text/plain'
    http.statuses[index] = 403
    return http


@pytest.mark.parametrize('discover', (True, False))
def test_industry_negative_probe_shared_per_run_without_inventing_observations(tmp_path, discover):
    index = _url(SOURCES['debt'])
    assert index == _url(SOURCES['issuance'])
    http = _blocked(index)
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        plan = space.prepare('industry_apk')
        if discover:
            review = space.preflight(plan, discover=True)
            assert review.counts == {'need_index': 2}
            assert all(item.reason == 'http.forbidden' for item in review.items)
        result = space.run(plan)
        assert http.requests == [index]
        assert result.outcome == 'failed' and not result.product_refs
        assert 'reuse_basis' not in result.manifest
        assert len(result.manifest['coverage']['units']) == 2
        assert all(not row['requested_issues'] for row in result.manifest['metrics']['series'].values())
        space.run(plan)
        assert http.requests == [index, index]


@pytest.mark.parametrize('reuse', ('missing', 'validate'))
def test_index_refusal_uses_real_originals_and_does_not_confirm_freshness(tmp_path, reuse):
    index = _url(SOURCE)
    http = _blocked(index)
    with DataSpace.open(tmp_path, providers={'http': http}, reuse=reuse) as space:
        source = space.incoming(SOURCE) / '01072022.xlsx'
        source.write_bytes(_ten_measure_publication())
        run = space.run('escrow_history', date_from=_JULY)
        assert http.requests == [index]
        assert run.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        assert 'reuse_basis' not in run.manifest and 'reused_from' not in run.manifest
        assert run.manifest['coverage']['groups']['publication_indexes']['failed'] == 1
        assert run.manifest['metrics']['periods'] == [_JULY]
        assert len(run.product_refs) == len(run.records_refs) == 1
        assert 'partial' in run.downloads()[0].parts
        assert source.is_file()


def test_refused_validation_preserves_full_book_and_resumes_after_recovery(tmp_path):
    index, july = _url(SOURCE), _BASE + '01072022.xlsx'
    http = _PublicationHTTP()
    http.resources[index] = f'<a href="{july}">July</a>'.encode(), 'text/html'
    http.resources[july] = _ten_measure_publication(), _MEDIA
    with DataSpace.open(tmp_path, providers={'http': http}, reuse='validate') as space:
        plan = space.prepare('escrow_history', issues=(_JULY,))
        first = space.run(plan)
        assert first.outcome == 'succeeded'
        full = first.downloads()[0]
        body = full.read_bytes()
        http.statuses[index] = 403
        http.resources[index] = b'Forbidden', 'text/plain'
        failed = space.run(plan)
        assert failed.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        assert failed.records_refs == first.records_refs and failed.manifest['metrics']['sources'][0]['reused']
        assert 'reuse_basis' not in failed.manifest
        assert full != failed.downloads()[0] and full.read_bytes() == body
        assert http.requests == [index, july, index]
        http.statuses[index] = 200
        http.resources[index] = f'<a href="{july}">July</a>'.encode(), 'text/html'
        latest = space.run(plan)
        assert latest.outcome == 'succeeded'
        assert http.requests == [index, july, index, index, july]


@pytest.mark.parametrize('paused', (False, True))
def test_validation_refusal_on_issue_after_successful_index_preserves_local_source(tmp_path, paused):
    class RefusedHTTP(_PublicationHTTP):
        def exchange_into(self, request, sink, *, cancelled=None):
            if paused and self.statuses.get(request.url) == 403:
                self.requests.append(request.url)
                return HttpFailure('origin_suspended', 'admission')
            return super().exchange_into(request, sink, cancelled=cancelled)

    index, july = _url(SOURCE), _BASE + '01072022.xlsx'
    http = RefusedHTTP()
    http.resources[index] = f'<a href="{july}">July</a>'.encode(), 'text/html'
    http.resources[july] = b'Forbidden', 'text/plain'
    http.statuses[july] = 403
    with DataSpace.open(tmp_path, providers={'http': http}, reuse='validate') as space:
        (space.incoming(SOURCE) / '01072022.xlsx').write_bytes(_ten_measure_publication())
        run = space.run('escrow_history', issues=(_JULY,))
        assert run.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        assert run.manifest['coverage']['groups']['validation_requests']['not_attempted' if paused else 'failed'] == 1
        assert run.manifest['metrics']['sources'][0]['entrance'] == 'managed_original'
        assert len(run.product_refs) == 1 and 'reuse_basis' not in run.manifest
        assert http.requests == [index, july]
        # An explicit withdrawal must not silently resurrect the local delivery.
        http.statuses[july] = 404
        withdrawn = space.run('escrow_history', issues=(_JULY,))
        assert not withdrawn.product_refs and withdrawn.outcome == 'failed'
        assert http.requests == [index, july, index, july]


def test_industry_index_refusal_preserves_only_the_admitted_series(tmp_path):
    index = _url(SOURCES['issuance'])
    http = _blocked(index)
    with DataSpace.open(tmp_path, providers={'http': http}, reuse='validate') as space:
        source = space.incoming(SOURCES['issuance']) / '01_04_A_New_loans_corp_20260601.xlsx'
        source.write_bytes(_book(date_text='Май 2026'))
        run = space.run('industry_apk', industry_codes=('total',))
        assert run.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        series = run.manifest['metrics']['series']
        assert series['issuance']['products']['total']['included_issues'] == ['2026-06-01']
        assert not series['debt']['requested_issues'] and not series['debt']['products']
        assert len(run.product_refs) == len(run.records_refs) == 1
        assert 'partial' in run.downloads()[0].parts
        assert 'reuse_basis' not in run.manifest
        assert http.requests == [index]


@pytest.mark.parametrize('bad', [
    {'isssuance': ('2026-01-01',)}, {'debt': ('2026-01-01',)}, ('2026-01-01',),
    {'issuance': '2026-01-01'}, {'issuance': ('2026-01-01', '20260101')},
    {'issuance': ('2026-07-01',)}, {'issuance': ('2026-02-29',)},
])
def test_bad_issue_selection_cannot_turn_into_open_discovery(tmp_path, bad):
    http = _blocked(_url(SOURCES['issuance']))
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        source = space.incoming(SOURCES['issuance']) / '01_04_A_New_loans_corp_20260601.xlsx'
        source.write_bytes(_book(date_text='Май 2026'))
        options = dict(series=('issuance',), issues=bad, date_to='2026-06-01', industry_codes=('total',))
        with pytest.raises(ValueError):
            space.preflight('industry_apk', **options, discover=True)
        with pytest.raises(ValueError):
            space.run('industry_apk', **options)
        assert not http.requests and source.is_file()


def test_industry_dates_record_obligations_selection_and_workbook_separately(tmp_path):
    from datetime import date
    with DataSpace.open(tmp_path, mode='offline') as space:
        source = space.incoming(SOURCES['issuance']) / '01_04_A_New_loans_corp_20260601.xlsx'
        source.write_bytes(_book(date_text='Май 2026'))
        plan = space.prepare('industry_apk', series=('issuance',),
            issues={'issuance': ('2026-01-01', date(2026, 6, 1))}, industry_codes=('total',))
        run = space.run(plan)
        report = run.manifest['metrics']['series']['issuance']
        assert report['explicit_issues'] == report['requested_issues'] == ['2026-01-01', '2026-06-01']
        assert report['selected_issues'] == report['accepted_issues'] == ['2026-06-01']
        assert report['products']['total']['included_issues'] == ['2026-06-01']
