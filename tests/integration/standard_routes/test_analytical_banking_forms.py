"""Public form run using individual calendars and namespaced selections."""
from datetime import date, datetime, timezone
import json
from threading import Barrier

from openpyxl import load_workbook

from stratbox.sdk import StrategyBox
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.sdk.analytical.forms import banking as banking_forms
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.unit.macrobanks.cbr_forms.support import character_dbf


def test_reporting_forms_have_independent_reviewed_calendars():
    with StrategyBox() as box:
        def issues(code):
            expectation = box.sources.expectations('cbr.reporting_forms.f' + code,
                date_from=date(2024, 1, 1), date_to=date(2025, 2, 1),
                evaluated_at=datetime(2026, 12, 3, tzinfo=timezone.utc))
            assert expectation.closed
            return tuple(value.issue_key for value in expectation.issues)

        assert len(issues('135')) == 14
        assert issues('102') == ('2024-01-01', '2024-04-01', '2024-07-01',
            '2024-10-01', '2025-01-01', '2025-02-01')
        assert issues('802') == issues('805') == (
            '2024-01-01', '2024-04-01', '2024-07-01', '2024-10-01', '2025-01-01')


def test_missing_form_and_absent_subject_preserve_other_workbooks(tmp_path):
    originals = tmp_path / 'originals'
    originals.mkdir()
    (originals / '135-20261001.dbf').write_bytes(character_dbf(
        ('REGN', 'C1_3', 'C2_3'), (('2000', 'H1.0', '10'),)))
    (originals / '135-20261101.dbf').write_bytes(character_dbf(
        ('REGN', 'C1_3', 'C2_3'), (('1000', 'H1.0', '20'),)))
    (originals / '802-20261001.dbf').write_bytes(character_dbf(
        ('REGN_GKO', 'STR', 'VSEGO'), (('2000', '1', '123456789'),)))

    ws = AnalyticalWorkspace(tmp_path / 'profile', output_root=tmp_path / 'output', mode='offline')
    options = dict(form_codes=('135', '802', '805'), date_from='2026-10-01',
        date_to='2026-11-01', originals_dir=originals, banks=(('2000', 'Selected bank'),),
        banking_groups=(('2000', 'Selected group'),), zip_output=False)
    result = ws.run('banking_forms', **options)

    assert result.outcome == 'partial', result.manifest
    assert result.manifest['outcome']['coverage'] == 'partial'
    forms = result.manifest['metrics']['forms']
    assert forms['135']['expected'] == ['2026-10-01', '2026-11-01']
    assert forms['802']['expected'] == ['2026-10-01']
    assert forms['805']['status'] == 'no_selected_observations'
    assert forms['135']['issues']['2026-11-01']['absent_subjects'] == [
        ['cbr.bank.registration', '2000']]
    assert forms['135']['analytical_coverage'] == 'partial'
    assert set(forms) == {'135', '802', '805'}
    assert len(result.files()) == 2
    forms_report, = result.files(role='report')
    assert json.loads(forms_report.read_bytes())['forms']['805']['issues']['2026-10-01']['status'] == 'missing'

    def cells(code):
        book = load_workbook(result.output_dir / f'CBR_0409{code}_SELECTED.xlsx',
            read_only=True, data_only=True)
        try:
            return [cell.value for sheet in book for row in sheet for cell in row]
        finally:
            book.close()

    assert 'Selected bank' in cells('135') and 10 in cells('135') and 20 not in cells('135')
    assert 'Selected group' in cells('802') and 123456789 in cells('802')
    replay = ws.run('banking_forms', **options)
    assert replay.manifest['metrics']['forms']['135']['issues']['2026-10-01']['cache_hit']
    assert replay.manifest['metrics']['forms']['802']['issues']['2026-10-01']['cache_hit']
    assert replay.manifest['metrics']['forms']['135']['history_cache_hit']
    assert replay.manifest['metrics']['forms']['802']['workbook_cache_hit']


def test_feed_rebuild_restores_exact_qualified_archive_after_304(tmp_path):
    from dataclasses import replace
    from hashlib import sha256

    from stratbox.core.network.contracts import HttpResponse, HttpStreamResponse
    from stratbox.shared.identity import ByteIdentity

    issue = '2026-11-01'
    name = '135-20261101.dbf'
    file = character_dbf(('REGN', 'C1_3', 'C2_3'), (('2000', 'H1.0', '10'),))
    asset = 'https://www.cbr.ru/vfs/credit/forms/' + name

    class RecordedHTTP:
        def describe_route(self, request):
            from stratbox.core.network import HttpRouteBinding
            return HttpRouteBinding.direct(request)

        def __init__(self):
            self.conditional = []

        @staticmethod
        def respond(request, body, media, status=200):
            return HttpResponse(status, body, {'Content-Type': media, 'ETag': '"form-revision"'},
                datetime.now(timezone.utc), 'https://www.cbr.ru',
                target_sha256=sha256(request.url.encode()).hexdigest(), wire_size=len(body))

        def exchange(self, request, **_):
            assert request.url.endswith('/otchetnost-kreditnykh-organizaciy/')
            return self.respond(request, f'<a href="{asset}">135</a>'.encode(), 'text/html')

        def exchange_into(self, request, sink, **_):
            assert request.url == asset
            conditional = request.headers.get('if-none-match')
            self.conditional.append(conditional)
            data = b'' if conditional else file
            sink.write(data)
            response = self.respond(request, data, 'application/octet-stream',
                status=304 if conditional else 200)
            return HttpStreamResponse(replace(response, body=b''), ByteIdentity.of(data))

    provider = RecordedHTTP()
    root, output = tmp_path / 'profile', tmp_path / 'outputs'
    options = dict(form_codes=('135',), date_from=issue, date_to=issue,
        banks=(('2000', 'Selected bank'),), zip_output=False)
    online = AnalyticalWorkspace(root, output_root=output, providers={'http': provider})
    first, repeat = online.run('banking_forms', **options), online.run('banking_forms', **options)
    assert first.manifest['outcome'] == repeat.manifest['outcome'] == {
        'execution': 'succeeded', 'coverage': 'complete'}
    assert provider.conditional == [None, '"form-revision"']
    assert repeat.manifest['metrics']['forms']['135']['issues'][issue]['cache_hit']
    relabelled = online.run('banking_forms', **{**options, 'banks': (('2000', 'Updated label'),)})
    metrics = relabelled.manifest['metrics']['forms']['135']
    assert metrics['issues'][issue]['cache_hit'] and metrics['history_cache_hit']
    assert not metrics['workbook_cache_hit']
    path, = relabelled.files()
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        assert any('Updated label' in row for sheet in workbook for row in sheet.values)
    finally:
        workbook.close()

    replay = AnalyticalWorkspace(root, output_root=output, mode='rebuild').run(
        'banking_forms', **{**options, 'banks': (('2000', 'Updated label'),)})
    assert replay.manifest['outcome'] == {'execution': 'succeeded', 'coverage': 'complete'}, replay.manifest
    assert replay.manifest['metrics']['forms']['135']['issues'][issue]['cache_hit'] is False
    assert len(replay.files()) == 1


def test_selected_forms_share_acquisition_before_any_form_is_extracted(tmp_path, monkeypatch):
    from stratbox.domains.russia.cbr.methods.rendering import products

    issue = '2026-10-01'
    root = 'https://www.cbr.ru/vfs/credit/forms/'
    first, second = root + '135-20261001.dbf', root + '802-20261001.dbf'
    resources = {
        first: (character_dbf(('REGN', 'C1_3', 'C2_3'), (('2000', 'H1.0', '10'),)),
                'application/octet-stream'),
        second: (character_dbf(('REGN_GKO', 'STR', 'VSEGO'), (('2000', '1', '123456789'),)),
                 'application/octet-stream'),
    }

    class ConcurrentFormsHTTP(ResourceHTTP):
        def __init__(self):
            super().__init__(resources)
            self.arrived = Barrier(2, timeout=20)

        def exchange(self, request, **_):
            assert request.url.endswith('/otchetnost-kreditnykh-organizaciy/')
            body = f'<a href="{first}">135</a><a href="{second}">802</a>'.encode()
            return self._response(request, body, 'text/html')

        def exchange_into(self, request, sink, **options):
            self.arrived.wait()
            return super().exchange_into(request, sink, **options)

    provider = ConcurrentFormsHTTP()
    process = banking_forms._process_forms
    render = products.render
    rendering = Barrier(2, timeout=20)

    def render_together(inputs, settings, context):
        rendering.wait()
        return render(inputs, settings, context)

    def verify_complete_acquisition(context, *arguments):
        assert set(provider.requests) == {first, second}
        return process(context, *arguments)

    monkeypatch.setattr(banking_forms, '_process_forms', verify_complete_acquisition)
    monkeypatch.setattr(products, 'render', render_together)
    workspace = AnalyticalWorkspace(tmp_path / 'profile', output_root=tmp_path / 'outputs',
                                    providers={'http': provider}, parallelism=2)
    result = workspace.run('banking_forms', form_codes=('135', '802'), date_from=issue, date_to=issue,
        banks=(('2000', 'Selected bank'),), banking_groups=(('2000', 'Selected group'),),
        format_preference=('dbf',), zip_output=False)
    assert result.outcome == 'succeeded', result.manifest
    assert len(result.files()) == 2
    assert all(value['status'] == 'complete_requested_scope'
               for value in result.manifest['metrics']['forms'].values())


def test_805_links_registrations_to_the_physical_namespace_and_preserves_zero(tmp_path):
    originals = tmp_path / 'originals'
    originals.mkdir()
    (originals / '805-20260401.dbf').write_bytes(character_dbf(
        ('REGN_GKO', 'NAME_NORM', 'FAKT_ZN'), (('2000', 'H20.0', '0'),)))
    (originals / '805-20260701.dbf').write_bytes(character_dbf(
        ('REGN', 'C1_3', 'C2_3'), (('2000', 'H20.0', '15.2'),)))
    ws = AnalyticalWorkspace(tmp_path / 'work', output_root=tmp_path / 'output', mode='offline')
    result = ws.run('banking_forms', form_codes=('805',), originals_dir=originals,
        date_from='2026-04-01', date_to='2026-07-01', banks=(('2000', 'Bank 2000'),),
        banking_groups=(('2000', 'Group 2000'),), zip_output=False)
    assert result.outcome == 'succeeded', result.manifest
    report = result.manifest['metrics']['forms']['805']
    assert report['issues']['2026-04-01']['absent_subjects'] == [['cbr.bank.registration', '2000']]
    assert report['issues']['2026-07-01']['absent_subjects'] == [['cbr.banking_group.registration', '2000']]
    path, = result.files()
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        all_rows = [row for sheet in workbook for row in sheet.values]
        assert any('Group 2000' in row and 0 in row and 15.2 not in row for row in all_rows)
        assert any('Bank 2000' in row and 15.2 in row and 0 not in row for row in all_rows)
    finally:
        workbook.close()
