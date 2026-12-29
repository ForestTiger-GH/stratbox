"""Complete escrow discovery, accepted reuse and ten-sheet export obligations."""
from collections import Counter
from datetime import date
from io import BytesIO

from openpyxl import Workbook, load_workbook

from examples.tasks.escrow import export_escrow_history, SOURCE
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.unit.cbr_escrow.test_replay import publication


def _ten_measure_publication():
    from stratbox.domains.russia.cbr.common.escrow import ESCROW_INDICATOR_SPECS
    book = Workbook()
    sheet = book.active
    sheet.title = 'Regions'
    sheet.append(['No.', 'Субъект Российской Федерации (федеральный округ)',
        *(spec.canonical_name for spec in ESCROW_INDICATOR_SPECS)])
    values = [7.25 if spec.value_kind == 'percent' else '0012.2500'
        for spec in ESCROW_INDICATOR_SPECS]
    for label, region in (('Центральный ФО', None), (1, 'Example region'), ('Итого', None)):
        sheet.append([label, region, *values])
    buffer = BytesIO()
    book.save(buffer)
    book.close()
    return buffer.getvalue()


def test_full_escrow_task_discovers_history_exports_ten_measures_and_reuses_accepted_issues(tmp_path):
    media = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    urls = {issue: 'https://www.cbr.ru/vfs/analytics/finansirovanie-dolevogo-stroitelstva/escrow_' + token + '.xlsx'
        for issue, token in (('2026-05-01', '01052026'), ('2026-06-01', '01062026'), ('2026-07-01', '01072026'))}
    with StrategyBox() as box:
        index_url = box.sources.source(SOURCE).publication.locator
    index = ''.join(f'<a href="{url}">Observed escrow issue</a>' for url in urls.values()).encode()
    http = ResourceHTTP({index_url: (index, 'text/html'), **{urls[issue]:
        (_ten_measure_publication(), media)
        for issue, token in (('2026-05-01', '01052026'), ('2026-06-01', '01062026'), ('2026-07-01', '01072026'))}})
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': http}) as box:
        report = export_escrow_history(box, date_from='2026-06-01', date_to='2026-07-01',
            allow_partial=True, named_destination='exports/escrow.xlsx')
        assert report['requested_issues'] == ('2026-06-01', '2026-07-01')
        assert report['dates'] == ('2026-06-01', '2026-07-01')
        assert len(report['indicators']) == 10 and report['failed_issue_count'] == 0
        assert report['coverage_scope'] == 'observed_index_window'
        assert Counter(http.requests) == Counter((index_url, urls['2026-06-01'], urls['2026-07-01']))
        workbook = load_workbook(BytesIO((tmp_path / report['workbook_reference'].location).read_bytes()),
            data_only=True)
        try:
            assert len(workbook.sheetnames) == 10
            assert {'КДКД', 'ЗМР', 'КСЭ', 'ССПКДПФО'} <= set(workbook.sheetnames)
        finally:
            workbook.close()
        before = len(http.requests)
        reused = export_escrow_history(box, date_from='2026-06-01', date_to='2026-07-01',
            issues=report['requested_issues'], accepted_issues={
                row['issue_id']: row['accepted_use'] for row in report['source_files']}, allow_partial=True)
        assert len(http.requests) == before
        assert reused['dates'] == report['dates'] and reused['regions'] == report['regions']
        assert all(row['entrance'] == 'exact_accepted_dataset' for row in reused['source_files'])


def test_escrow_task_reports_missing_requested_issue_without_promoting_full_history(tmp_path):
    from stratbox.shared.data.materials.carriers import Material
    from tests.unit.cbr_escrow.test_replay import publication
    issue = '2026-06-01'
    original = Material(publication(extra=False).payload.data, source_id=SOURCE,
        metadata={'issue_id': issue})
    index = Material(b'<html>No July issue was observed.</html>', 'text/html', SOURCE + '.index')
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        report = export_escrow_history(box, date_from=issue, date_to='2026-07-01',
            issues=(issue, '2026-07-01'), original_inputs={date(2026, 6, 1): {'material': original}},
            source_inputs={'index': index}, continue_on_error=True, allow_partial=True)
        assert report['goal_status'] == 'partial'
        assert report['failed_issue_count'] == 1 and report['failures'][0]['issue_id'] == '2026-07-01'
        assert report['requested_issues'] == (issue, '2026-07-01')
        assert report['dates'] == (issue,)


def test_date_object_late_entrance_runs_without_discovery_or_network(tmp_path):
    from stratbox.shared.data.materials.carriers import Material
    issue = date(2026, 6, 1)
    original = Material(publication(extra=False).payload.data, source_id=SOURCE,
        metadata={'issue_id': issue.isoformat()})
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        report = export_escrow_history(box, date_from=issue, issues=(issue,),
            original_inputs={issue: {'material': original}}, allow_partial=True)
        assert report['dates'] == (issue.isoformat(),) and report['failed_issue_count'] == 0
