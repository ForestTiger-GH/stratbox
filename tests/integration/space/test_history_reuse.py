"""Managed histories distinguish observed inventories from declared dates."""

from types import SimpleNamespace

from stratbox.sdk import DataSpace, StrategyBox
from stratbox.sdk.analytical.history import selection as _cbr_history
from stratbox.sdk.analytical.history.naming import SOURCE
from stratbox.sdk.analytical.history.naming import SOURCES
from tests.domains_target.frank_rg.names import SUPPLIER_NAMES
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_analytical_archives import _PublicationHTTP
from tests.integration.notebook_tasks.test_escrow import _ten_measure_publication
from tests.integration.notebook_tasks.test_frank_directory import book
from tests.integration.notebook_tasks.test_originals import workbook_bytes


_MEDIA = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
_JULY, _AUGUST = '2022-07-01', '2022-08-01'
_BASE = 'https://www.cbr.ru/Collection/Collection/File/62109/'


def _url(target):
    with StrategyBox() as box:
        return box.sources.source(target).publication.locator


def test_archiver_admits_manual_and_only_downloads_missing_sources(tmp_path):
    sources = ('cbr.exchange_rates.exchange_rate', 'cbr.funding.dep_corp')
    remote = _url(sources[1])
    http = ResourceHTTP({remote: (workbook_bytes('remote'), _MEDIA)})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        manual = space.incoming(sources[0]) / 'exchange_rate.xlsx'
        manual.write_bytes(workbook_bytes('manual'))
        first = space.run('cbr_originals', source_ids=sources)
        assert first.outcome == 'succeeded', first.manifest['failure']
        assert first.manifest['metrics']['actions']['fetch'] == 1
        assert http.requests == [remote]
        again = space.run('cbr_originals', source_ids=sources)
        assert again.outcome == 'succeeded'
        assert len(again.original_refs) == 2
        assert http.requests == [remote]


def test_archiver_validation_confirms_304_and_ignores_unrelated_workbook(tmp_path):
    target = 'cbr.funding.dep_corp'
    url = _url(target)
    http = _PublicationHTTP()
    from stratbox.core.runtime import CapabilityRequirement, ProviderBinding
    scoped = ProviderBinding("publisher", CapabilityRequirement("http"), "ready", http, scope_id="fixed")
    http.resources[url] = workbook_bytes('published'), _MEDIA
    with DataSpace.open(tmp_path, providers={'http': scoped}) as space:
        (space.incoming(target) / 'unknown.xlsx').write_bytes(workbook_bytes('unrelated'))
        first = space.run('cbr_originals', source_ids=(target,))
        assert first.outcome == 'succeeded' and http.requests == [url]
    http.statuses[url] = 304
    http.resources[url] = b'', _MEDIA
    with DataSpace.open(tmp_path, providers={'http': scoped}, reuse='validate') as space:
        again = space.run('cbr_originals', source_ids=(target,))
        row = again.manifest['coverage']['units'][target]['detail']
        assert row['action'] == 'revalidate' and row['http_status'] == 304
        assert again.original_refs == first.original_refs
        assert http.requests == [url, url]


def test_escrow_local_range_does_not_claim_complete_inventory(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(SOURCE) / '01072022.xlsx').write_bytes(_ten_measure_publication())
        observed = space.run('escrow_history', date_from='2022-01-01', date_to='2022-12-31')
        assert observed.manifest['metrics']['coverage_scope'] == 'observed_space_window'
        assert observed.manifest['coverage']['groups']['publications']['expected'] is None
        exact = space.run('escrow_history', issues=(_JULY,))
        assert exact.outcome == 'succeeded', exact.manifest['failure']
        assert exact.manifest['metrics']['sources'][0]['reused']


def test_escrow_merges_local_and_index_then_skips_http_for_exact_issues(tmp_path):
    index, august = _url(SOURCE), _BASE + '01082022.xlsx'
    page = f'<a href="{_BASE}01072022.xlsx">July</a><a href="{august}">August</a>'
    http = ResourceHTTP({index: (page.encode(), 'text/html'), august: (_ten_measure_publication(), _MEDIA)})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        (space.incoming(SOURCE) / '01072022.xlsx').write_bytes(_ten_measure_publication())
        first = space.run('escrow_history', date_from=_JULY, date_to=_AUGUST)
        assert tuple(first.manifest['metrics']['requested_issues']) == (_JULY, _AUGUST)
        assert http.requests == [index, august]
        exact = space.run('escrow_history', issues=(_JULY, _AUGUST))
        assert all(row['reused'] for row in exact.manifest['metrics']['sources'])
        assert len(exact.original_refs) == 2 and http.requests == [index, august]


def test_escrow_validation_304_reuses_the_extracted_dataset(tmp_path):
    index, july = _url(SOURCE), _BASE + '01072022.xlsx'
    http = _PublicationHTTP()
    http.resources[index] = f'<a href="{july}">July</a>'.encode(), 'text/html'
    http.resources[july] = _ten_measure_publication(), _MEDIA
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('escrow_history', issues=(_JULY,))
        assert first.outcome == 'succeeded', first.manifest['failure']
    http.resources[july] = b'', _MEDIA
    http.statuses[july] = 304
    with DataSpace.open(tmp_path, providers={'http': http}, reuse='validate') as space:
        again = space.run('escrow_history', issues=(_JULY,))
        row = again.manifest['metrics']['sources'][0]
        assert row['http_status'] == 304 and row['reused']
        assert again.original_refs == first.original_refs


def test_industry_only_requests_uncovered_explicit_dates(monkeypatch):
    queries = []

    def discover(context, target, query, source_inputs, pool):
        queries.append((target, query.issues))
        return {_AUGUST: object()}, set()

    monkeypatch.setattr(_cbr_history, '_publication_selection', discover)
    space = SimpleNamespace(network_allowed=lambda target: True)
    context = SimpleNamespace(mode='update', capture=SimpleNamespace(space=space))
    for target in SOURCES.values():
        _cbr_history._select_issues(context, target, _JULY, _AUGUST, (_JULY,), {_JULY}, None, None)
        requested, *_ = _cbr_history._select_issues(
            context, target, _JULY, _AUGUST, (_JULY, _AUGUST), {_JULY}, None, None)
        assert requested == (_JULY, _AUGUST)
    assert queries == [(target, (_AUGUST,)) for target in SOURCES.values()]


def test_frank_reuses_admitted_reports_and_blocks_truncated_inventory(tmp_path):
    target, name = SUPPLIER_NAMES[0]
    with DataSpace.open(tmp_path, mode='offline') as space:
        directory = space.incoming(target)
        (directory / name).write_bytes(book('first'))
        first = space.run('frank_rg', expected_families=[target])
        assert first.outcome == 'succeeded'
        second = space.run('frank_rg', expected_families=[target])
        assert second.manifest['metrics']['reused_families'] == 1
        assert second.original_refs == first.original_refs
        (directory / 'unknown.xlsx').write_bytes(book('unknown'))
        limited = space.run('frank_rg', expected_families=[target], max_files=1)
        assert limited.manifest['metrics']['inventory_complete'] is False
        assert not limited.original_refs


def test_kep2_adds_csv_without_rendering_an_existing_workbook(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        source = space.incoming('rosstat.short_term_indicators') / '2025-01.xlsx'
        source.write_bytes(synthetic_kep2_bytes())
        space.run('kep2', issue='2025-01')
        expanded = space.run('kep2', issue='2025-01', include_csv=True)
        metrics = expanded.manifest['metrics']
        assert metrics['reused_observations']
        assert tuple(metrics['reused_formats']) == ('xlsx',)


def test_frank_preview_and_delivery_share_registered_and_qualified_inputs(tmp_path):
    target, name = SUPPLIER_NAMES[0]
    options = dict(expected_families=(target,))
    with DataSpace.open(tmp_path, mode='offline') as space:
        directory = space.incoming(target)
        may = directory / name
        may.write_bytes(book('confirmed'))
        first = space.run('frank_rg', **options)
        assert first.outcome == 'succeeded'
        may.unlink()
        (directory / name.replace('2026-05', '2026-04')).write_bytes(book('earlier'))
        review = space.preflight('frank_rg', **options)
        assert [(d.action, d.issue) for d in review.items] == [('restore', '2026-05-01')]
        june = directory / name.replace('2026-05', '2026-06')
        june.write_bytes(b'just text')
        review = space.preflight('frank_rg', **options)
        assert {(d.action, d.issue) for d in review.items} == {('restore', '2026-05-01'), ('invalid', '2026-06-01')}
        partial = space.run('frank_rg', **options)
        assert partial.outcome == 'partial', partial.manifest.get('failure')
        assert partial.original_refs == first.original_refs
        assert partial.manifest['metrics']['rejected_reports'][0]['issue'] == '2026-06-01'
        assert partial.manifest['metrics']['validation_scope'] == 'container_and_preview.v1'
        assert {ref.metadata['issue'] for ref in space.inventory(target)} == {'2026-04-01', '2026-05-01'}
        strict = space.run('frank_rg', **options, allow_partial=False)
        assert strict.outcome == 'failed' and not strict.original_refs
        june.write_bytes(book('restored'))
        assert space.preflight('frank_rg', **options).items[0].issue == '2026-06-01'
        current = space.run('frank_rg', **options)
        assert current.outcome == 'succeeded' and current.original_ref.metadata['issue'] == '2026-06-01'
        replacement = space.incoming(target, '2026-06-01') / june.name
        replacement.write_bytes(b'damaged replacement')
        assert space.run('frank_rg', **options).original_refs == current.original_refs
        assert space.open_result('frank_rg', first.run_id).original_refs == first.original_refs


def test_frank_only_invalid_candidate_does_not_create_a_registered_original(tmp_path):
    target, name = SUPPLIER_NAMES[0]
    with DataSpace.open(tmp_path, mode='offline') as space:
        (space.incoming(target) / name).write_bytes(b'just text')
        result = space.run('frank_rg', expected_families=[target])
        assert result.outcome == 'failed' and not result.original_refs
        assert not space.inventory(target)
