"""Per-publication coverage, verified pairs and bounded network work in one data root."""
from datetime import date
import json
import shutil

import pytest

from stratbox.sdk import DataSpace
from stratbox.sdk.space.acquisition.dbf import dbf_inventory, verified_technical
from stratbox.sdk.analytical.forms.managed_dbf import dbf_calendar
from tests.integration.notebook_tasks.test_dbf_exports import HTTP, INDEX, archive_bytes
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


FORM = 'cbr.reporting_forms.f101'
QUERY = {'form_codes': ('101',), 'dates_override': ('2026-04-01',)}
APRIL = 'https://www.cbr.ru/vfs/credit/forms/101-20260401.zip'
MAY = APRIL.replace('0401', '0501')


def _body(value=b'0001.20'):
    return archive_bytes({'Tables/NAMES.DBF': dbf_bytes(value), 'main.DBF': dbf_bytes(b'0003.40')})


def test_managed_reuse_restores_pairs_and_requires_each_original_obligation(tmp_path):
    http = HTTP({APRIL: _body()})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('dbf_csv', **QUERY)
        assert first.outcome == 'succeeded' and len(first.technical_refs) == 4
        assert http.requests == [INDEX, APRIL]
        http.requests.clear()
        evidence = next(r for r in first.technical_refs if r.member.endswith('.json'))
        path = space.store.path(evidence)
        path.unlink()
        inventory = dbf_inventory(space)
        assert verified_technical(space, '101', '2026-04-01', inventory=inventory, dry_run=True)
        assert not path.exists()
        direct = space.prepare('operation.series.acquire', target=FORM, issue='2026-04-01',
                               representation='technical')
        assert space.preflight(direct).counts == {'restore': 1}
        assert space.preflight('dbf_csv', **QUERY).counts == {'restore': 1}
        assert not path.exists()
        again = space.run('dbf_csv', **QUERY)
        assert again.selection == first.selection and path.is_file()
        assert again.manifest['metrics']['reused_publications'] == 1
        assert again.manifest['metrics']['reused_dbf_members'] == 2
        assert not http.requests
        assert space.acquire(FORM, issue='2026-04-01', representation='technical').selection == first.selection
        preserved = space.run('dbf_csv', save_originals=True, save_dbf=True, **QUERY)
        assert preserved.outcome == 'succeeded'
        assert http.requests == [INDEX, APRIL]
        assert len(preserved.original_refs) == 3
        http.requests.clear()
    with DataSpace.open(tmp_path, mode='offline', providers={'http': http}) as space:
        replay = space.run('dbf_csv', save_originals=True, save_dbf=True, **QUERY)
        assert replay.selection == preserved.selection
        assert replay.manifest['metrics']['reused_publications'] == 1
        assert not http.requests


def test_known_range_merges_registered_technical_manual_input_and_only_missing_http(tmp_path):
    june = APRIL.replace('0401', '0601')
    http = HTTP({APRIL: _body(), MAY: _body(b'0002.40'), june: _body(b'0003.60')})
    scope = {'form_codes': ('101',), 'date_from': '2026-04-01', 'date_to': '2026-06-01'}
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('dbf_csv', **QUERY)
        http.requests.clear()
        path = space.incoming(FORM) / '101-20260501.zip'
        path.write_bytes(http.resources[MAY])
        combined = space.run('dbf_csv', **scope)
        assert http.requests == [INDEX, june]
        assert combined.outcome == 'succeeded'
        assert combined.manifest['metrics']['selected_publications'] == 3
        assert combined.manifest['metrics']['reused_publications'] == 1
        assert set(first.technical_refs).issubset(combined.technical_refs)
        http.requests.clear()
        path.write_bytes(_body(b'0007.00'))
        changed = space.run('dbf_csv', **scope)
        assert changed.outcome == 'succeeded'
        assert changed.manifest['metrics']['reused_publications'] == 2
        assert any(b'0007.00' in space.read(ref) for ref in changed.technical_refs if ref.member.endswith('.csv'))
        path.unlink()
        assert not http.requests
    with DataSpace.open(tmp_path, mode='offline', providers={'http': http}) as space:
        replay = space.run('dbf_csv', **scope)
        assert replay.outcome == 'succeeded' and replay.selection == changed.selection
        assert replay.manifest['metrics']['reused_publications'] == 3
        assert not http.requests


def test_diagonal_is_two_out_of_four_even_when_every_form_and_date_is_present(tmp_path):
    http = HTTP({})
    with DataSpace.open(tmp_path, network='offline', providers={'http': http}) as space:
        for name in ('101-20260401.zip', '123-20260501.zip'):
            (space.incoming(FORM) / name).write_bytes(_body())
        result = space.run('dbf_csv', form_codes=('101', '123'), dates_override=('2026-04-01', '2026-05-01'),
                           probe_missing_selected_forms=True)
        assert not http.requests
        assert result.outcome == 'partial'
        group = result.manifest['coverage']['groups']['publications']
        assert (group['expected'], group['processed'], group['missing']) == (4, 2, 2)
        assert result.manifest['metrics']['missing_pairs'] == ['2026-04-01/form-0409123', '2026-05-01/form-0409101']
        assert not result.manifest['metrics']['complete']
        assert len(result.technical_refs) == 8


def test_open_and_quarterly_windows_do_not_infer_monthly_completeness(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space, space.box() as box:
        pairs, closed = dbf_calendar(box, ('102', '802'), (), date(2024, 1, 1), date(2024, 6, 1), limit=50)
        assert closed and pairs == {(code, day) for code in ('102', '802') for day in ('2024-01-01', '2024-04-01')}
        pairs, closed = dbf_calendar(box, ('803',), (), date(2024, 1, 1), date(2024, 6, 1), limit=50)
        assert not closed and not pairs
        (space.incoming(FORM) / '101-20260401.zip').write_bytes(_body())
        result = space.run('dbf_csv', date_from='2026-04-01', date_to='2026-05-01')
        assert result.outcome == 'partial' and not result.manifest['metrics']['inventory_closed']
        assert not result.manifest['metrics']['complete']


def test_invalid_or_partial_edition_is_never_an_available_dbf(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        source = space.incoming(FORM) / '101-20260401.zip'
        source.write_bytes(_body())
        first = space.run('dbf_csv', **QUERY)
        ref, companion = first.technical_refs[:2]
        bad = {ref.member: space.read(ref), companion.member: space.read(companion)}
        space.capture(FORM, '2026-04-01', role='technical', basis='one-of-two', metadata=dict(ref.metadata),
                      members=bad)
        with pytest.raises(ValueError, match='incomplete inventory'):
            verified_technical(space, '101', '2026-04-01')
        source.unlink()
        blocked = space.run('dbf_csv', **QUERY)
        assert blocked.outcome == 'failed' and not blocked.technical_refs
        reports = blocked.files(role='report')
        assert reports and '2026-04-01/form-0409101' in json.loads(reports[0].read_bytes())['invalid_pairs']


def test_validate_rechecks_and_does_not_accept_a_changed_csv_as_a_hit(tmp_path):
    http = HTTP({APRIL: _body()})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.run('dbf_csv', **QUERY)
        assert first.outcome == 'succeeded'
    http.requests.clear()
    with DataSpace.open(tmp_path, reuse='validate', providers={'http': http}) as space:
        assert space.run('dbf_csv', **QUERY).outcome == 'succeeded'
        assert http.requests == [INDEX, APRIL]
        path = space.store.path(first.technical_refs[0])
        path.write_bytes(b'changed manually')
    http.requests.clear()
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('dbf_csv', **QUERY)
        assert result.outcome == 'failed' and not result.technical_refs
        assert path.read_bytes() == b'changed manually' and not http.requests


def test_import_requires_report_and_exact_pairs_then_works_offline(tmp_path):
    external = tmp_path / 'exchange'
    external.mkdir()
    with DataSpace.open(tmp_path / 'first', mode='offline') as space:
        (space.incoming(FORM) / '101-20260401.zip').write_bytes(_body())
        result = space.run('dbf_csv', **QUERY)
        report, = result.files(role='report')
        for ref in result.technical_refs:
            shutil.copyfile(space.store.path(ref), external / space.store.path(ref).name)
        backup = report.read_bytes()
    with DataSpace.open(tmp_path / 'second', mode='offline') as space:
        with pytest.raises(ValueError, match='dbf_collection_report.json'):
            space.import_dbf_technical(external)
        (external / report.name).write_bytes(backup)
        companion = next(external.glob('*.preservation.json'))
        data = companion.read_bytes()
        companion.unlink()
        rejected = space.import_dbf_technical(external)
        assert rejected.outcome == 'failed' and rejected.manifest['findings']
        assert not space.inventory(FORM, role='technical')
        companion.write_bytes(data)
        imported = space.import_dbf_technical(external)
        assert imported.outcome == 'succeeded', imported.manifest['findings']
        assert len(imported.technical_refs) == 4 and not space.inventory(FORM)
        assert space.run('dbf_csv', **QUERY).technical_refs == imported.technical_refs
        assert space.import_dbf_technical(external).technical_refs == imported.technical_refs
        orphan = external / 'orphan.csv'
        orphan.write_bytes(b'code,value\n')
        check = space.import_dbf_technical(external)
        assert check.outcome == 'partial'
        assert check.manifest['findings'] == [{'file': 'orphan.csv', 'reason': 'dbf.import_unclaimed'}]
        assert len(space.inventory(FORM, role='technical')) == 4
        page = space.inspect_inventory(FORM, roles=('technical',), verify=True)
        assert page['coverage']['ready'] == 4
        assert {candidate.role for candidate in page['inventory']} == {'technical'}


def test_undated_rolling_book_is_local_until_validation_requested(tmp_path):
    from stratbox.domains.russia.cbr.series.funding.funds_all import FUNDS_ALL_PUBLICATION as source
    from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
    from tests.integration.notebook_tasks.test_frank_directory import book
    http = ResourceHTTP({source.locator: (book('original'), 'application/octet-stream')})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        first = space.acquire(source.series_id)
        assert space.acquire(source.series_id).selection == first.selection
        assert http.requests == [source.locator]
    with DataSpace.open(tmp_path, reuse='validate', providers={'http': http}) as space:
        assert space.acquire(source.series_id).selection == first.selection
        assert http.requests == [source.locator, source.locator]


def test_staged_pairs_are_published_once_and_a_partial_group_is_never_delivered(tmp_path, monkeypatch):
    from stratbox.core.execution.contracts import ExecutionSettings
    from stratbox.sdk.analytical.execution.context import TaskContext
    submit = TaskContext.submit
    calls = []

    def spy(self, action, **kwargs):
        calls.append(action)
        return submit(self, action, **kwargs)

    monkeypatch.setattr(TaskContext, 'submit', spy)
    settings = ExecutionSettings(max_open_runs=1, max_pending_runs=1)
    with DataSpace.open(tmp_path, mode='offline', settings=settings) as space:
        source = space.incoming(FORM) / '101-20260401.zip'
        source.write_bytes(_body())
        first = space.run('dbf_csv', **QUERY)
        assert first.outcome == 'succeeded' and len(first.technical_refs) == 4
        assert calls.count('command.archive.unpack') == 1 and calls.count('command.dbf.export_csv') == 2
        assert 'operation.analytical.retain_archive_members' not in calls
        assert 'operation.dbf.export_csv' not in calls
        assert not list(tmp_path.rglob('retained/dbf/members'))
        assert not list(tmp_path.rglob('retained/dbf/csv'))
        assert space.preflight('dbf_csv', **QUERY).counts == {'reuse': 1}
        calls.clear()
        hit = space.run('dbf_csv', **QUERY)
        assert hit.technical_refs == first.technical_refs
        assert 'command.archive.unpack' not in calls and 'command.dbf.export_csv' not in calls
        source.write_bytes(archive_bytes({'good.dbf': dbf_bytes(b'0003.40'), 'bad.dbf': b'broken'}))
        assert space.preflight('dbf_csv', **QUERY).counts == {'admit': 1}
        failed = space.run('dbf_csv', **QUERY)
        assert failed.outcome == 'failed' and not failed.technical_refs
        assert verified_technical(space, '101', '2026-04-01') == first.technical_refs
        assert all('_FormExport' not in p.read_text() for p in tmp_path.rglob('stages.jsonl'))


def test_forbidden_issue_preserves_verified_pairs_reopens_and_retries_only_the_gap(tmp_path):
    from dataclasses import replace
    from zipfile import ZipFile

    class DeniedMay(HTTP):
        def exchange_into(self, request, sink, *, cancelled):
            stream = super().exchange_into(request, sink, cancelled=cancelled)
            if request.url == MAY:
                return replace(stream, response=replace(stream.response, status_code=403))
            return stream

    http = DeniedMay({APRIL: _body(), MAY: b'forbidden'})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        # Discovery leaves the publication count open.
        result = space.run('dbf_csv')
        assert result.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        assert result.manifest['failure'] is None
        metrics = result.manifest['metrics']
        assert metrics['strict'] and metrics['allow_partial'] and not metrics['complete']
        assert metrics['publication_status'] == 'eligible'
        assert (metrics['processed_publications'], metrics['failed_publications']) == (1, 1)
        assert metrics['exported_dbf_members'] == 2
        report, = result.reports()
        assert json.loads(report.read_bytes())['forms']['2026-05-01'][0]['failures'][0]['code'] == 'http.forbidden'
        paths = result.downloads()
        assert len(result.technical_refs) == 4 and len(paths) == 2
        assert all(path.suffix == '.csv' for path in paths)
        with space.export_zip(result) as bundle, ZipFile(bundle.path) as archive:
            assert len(archive.namelist()) == 5
            assert archive.read('dbf_collection_report.json') == report.read_bytes()
        http.requests.clear()
        rejected = space.run('dbf_csv', allow_partial=False)
        assert http.requests == [INDEX, MAY]
        assert rejected.outcome == 'failed' and not rejected.downloads()
        assert rejected.manifest['metrics']['publication_status'] == 'blocked'
        assert rejected.manifest['metrics']['reused_publications'] == 1
        assert rejected.technical_refs == result.technical_refs
        assert rejected.reports()

    recovered = HTTP({APRIL: _body(), MAY: _body(b'0007.00')})
    with DataSpace.open(tmp_path, providers={'http': recovered}) as space:
        assert space.open_result('dbf_csv', result.run_id).downloads() == paths
        ready = space.run('dbf_csv', form_codes=('101',), dates_override=('2026-04-01', '2026-05-01'))
        assert recovered.requests == [INDEX, MAY]
        assert ready.outcome == 'succeeded' and len(ready.downloads()) == 4
        assert ready.manifest['metrics']['reused_publications'] == 1
        assert ready.manifest['metrics']['exported_dbf_members'] == 4


def test_invalid_dbf_with_original_cannot_count_as_a_partial_conversion(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        source = space.incoming(FORM) / '101-20260401.zip'
        source.write_bytes(archive_bytes({'bad.dbf': b'broken', 'valid.dbf': dbf_bytes(b'0003.40')}))
        failed = space.run('dbf_csv', **QUERY, save_originals=True, strict=False)
        assert failed.outcome == 'failed' and not failed.downloads()
        assert failed.original_refs and not failed.technical_refs
        assert failed.manifest['metrics']['publication_status'] == 'no_exports'
        assert failed.manifest['metrics']['exported_dbf_members'] == 0
        assert failed.reports()


def test_partial_zip_import_counts_only_committed_issues_and_checks_the_inventory(tmp_path):
    from zipfile import ZipFile

    exchange = tmp_path / 'exchange'
    with DataSpace.open(tmp_path / 'export', mode='offline') as space:
        folder = space.incoming(FORM)
        (folder / '101-20260401.zip').write_bytes(_body())
        (folder / '101-20260501.zip').write_bytes(archive_bytes({
            'bad.dbf': b'broken', 'valid.dbf': dbf_bytes(b'0003.40')}))
        result = space.run('dbf_csv', form_codes=('101',), dates_override=('2026-04-01', '2026-05-01'),
                           strict=False)
        assert result.outcome == 'partial'
        assert len(result.technical_refs) == 4 and len(result.downloads()) == 2
        with space.export_zip(result) as bundle, ZipFile(bundle.path) as archive:
            archive.extractall(exchange)
    with DataSpace.open(tmp_path / 'receiver', mode='offline') as space:
        imported = space.import_dbf_technical(exchange)
        assert imported.outcome == 'partial'
        assert len(imported.technical_refs) == 4
        assert {ref.metadata['issue'] for ref in imported.technical_refs} == {'2026-04-01'}
        report = exchange / 'dbf_collection_report.json'
        data = json.loads(report.read_bytes())
        assert (data['selected_dbf_members'], data['exported_dbf_members']) == (4, 2)
        data['exported_dbf_members'] = 1
        report.write_text(json.dumps(data))
        with pytest.raises(ValueError, match='dbf.import_inventory'):
            space.import_dbf_technical(exchange)


def test_denied_discovery_preserves_index_diagnostics_and_only_returns_existing_pairs(tmp_path):
    from dataclasses import replace

    class DeniedIndex(HTTP):
        def exchange(self, request):
            return replace(super().exchange(request), status_code=403)

    http = DeniedIndex({})
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        empty = space.run('dbf_csv')
        assert empty.outcome == 'failed' and not empty.downloads() and empty.reports()
        assert empty.manifest['metrics']['index_error']['code'] == 'http.forbidden'
        assert empty.manifest['metrics']['publication_status'] == 'no_exports'
        (space.incoming(FORM) / '101-20260401.zip').write_bytes(_body())
        partial = space.run('dbf_csv')
        assert partial.manifest['outcome'] == {'execution': 'partial', 'coverage': 'unknown'}
        assert partial.manifest['metrics']['index_error']['code'] == 'http.forbidden'
        assert len(partial.downloads()) == 2
        assert http.requests == [INDEX, INDEX]
