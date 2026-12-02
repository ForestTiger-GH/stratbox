"""A complete original collector keeps source failures and confirmed successes."""
from collections import Counter
from io import BytesIO
from zipfile import ZipFile

import pytest
from openpyxl import Workbook

from examples.tasks.originals import archive_original_sources, OriginalSourceRequest
from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP


def workbook_bytes(label):
    workbook = Workbook()
    workbook.active['A1'] = label
    output = BytesIO()
    workbook.save(output)
    workbook.close()
    return output.getvalue()


def test_full_collector_keeps_requested_failures_and_exact_successful_originals(tmp_path):
    sources = ('cbr.corporate_lending.corp_debt_a', 'cbr.funding.dep_corp')
    raw = workbook_bytes('An unknown numerical layout still has a useful exact original.')
    media = 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    store = LocalFileStore(tmp_path)
    with StrategyBox(providers={'filestore': store}) as box:
        urls = tuple(box.sources.source(source).publication.locator for source in sources)
    http = ResourceHTTP({urls[0]: (raw, media), urls[1]: TimeoutError('Controlled source failure')})
    with StrategyBox(providers={'filestore': store, 'http': http}) as box:
        report = archive_original_sources(box, sources, continue_on_error=True,
            named_destination='exports/originals.zip')
        assert report['required_source_count'] == 2 and report['successful_source_count'] == 1
        assert report['goal_status'] == 'partial' and report['assessment'].status == 'partial'
        assert [row['outcome'] for row in report['sources']] == ['succeeded', 'failed']
        assert report['receipt'].status == report['delivery_receipt'].status == 'confirmed'
        assert Counter(http.requests) == Counter(urls)
        with ZipFile(tmp_path / report['reference'].location) as archive:
            names = archive.namelist()
            assert names == ['001-cbr.corporate_lending.corp_debt_a.zip', 'manifest.json']
            with ZipFile(BytesIO(archive.read(names[0]))) as inner:
                assert inner.namelist() == ['original'] and inner.read('original') == raw
        before = store.inspect_file('exports/originals.zip').identity
        http.resources[urls[1]] = (raw, media)
        complete = archive_original_sources(box, sources, continue_on_error=True,
            named_destination='exports/originals.zip', expected_destination=before)
        assert complete['goal_status'] == 'complete' and complete['assessment'].complete
        assert complete['delivery_receipt'].status == 'confirmed'
        assert len(http.requests) == 4


def test_indexed_original_task_keeps_missing_asset_as_an_explicit_obligation(tmp_path):
    source = 'cbr.reporting_forms.publications'
    present_url = 'https://www.cbr.ru/vfs/credit/forms/999-20260401.dbf'
    from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes
    index = Material(f'<a href="{present_url}">Observed physical form</a>'.encode(),
        'text/html', source + '.index')
    http = ResourceHTTP({present_url: (dbf_bytes(b'0001.20'), 'application/octet-stream')})
    request = OriginalSourceRequest(source, expected_assets=(
        ('2026-04-01', 'form-0409999'), ('2026-05-01', 'form-0409999')))
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': http}) as box:
        report = archive_original_sources(box, (request,), continue_on_error=True,
            source_inputs={source: {'index': index}})
        assert report['goal_status'] == 'partial'
        assert report['sources'][0]['outcome'] == 'partial'
        assert report['sources'][0]['failures'] == ({'issue_id': '2026-05-01',
            'asset_id': 'form-0409999', 'reason': 'not_observed'},)
        assert http.requests == [present_url]
        assert report['receipt'].status == 'confirmed'


def test_indexed_original_task_preserves_conflicting_selection_evidence(tmp_path):
    from stratbox.shared.data.selection import IssueQuery
    source = 'cbr.reporting_forms.publications'
    urls = ('https://www.cbr.ru/vfs/credit/forms/999-20260401.dbf',
        'https://www.cbr.ru/vfs/credit/forms/archive/999-20260401.dbf')
    index = Material(''.join(f'<a href="{url}">Observed physical form</a>'
        for url in urls).encode(), 'text/html', source + '.index')
    http = ResourceHTTP({})
    request = OriginalSourceRequest(source, expected_assets=(('2026-04-01', 'form-0409999'),),
        query=IssueQuery(mode='exact', issues=('2026-04-01',),
            asset_ids=('form-0409999',), ambiguity='report'))
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path), 'http': http}) as box:
        report = archive_original_sources(box, (request,), continue_on_error=True,
            source_inputs={source: {'index': index}})
        source_report = report['sources'][0]
        assert report['goal_status'] == 'partial' and source_report['outcome'] == 'failed'
        assert source_report['selection_evidence']['ambiguous']
        assert source_report['failures'] == ({'issue_id': '2026-04-01',
            'asset_id': 'form-0409999', 'reason': 'selection_unresolved'},)
        assert http.requests == []
