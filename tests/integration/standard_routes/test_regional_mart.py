"""Exercise the local regional mart from a pinned inventory to delivered bytes."""

import csv
from datetime import date
import io
import json
from pathlib import Path

from openpyxl import load_workbook
import pytest

from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES, INDEX_NAME, TOC
from stratbox.actions.products.regional_mart.pilot.profile import SHEETS
from stratbox.sdk.analytical import AnalyticalWorkspace
from stratbox.shared.identity import ByteIdentity


def _write(path, body):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(body)


def _document(path, value):
    body = json.dumps(value, ensure_ascii=False).encode()
    _write(path, body)
    identity = ByteIdentity.of(body)
    return {'size': identity.size, 'sha256': identity.sha256}


def _fixture(root, *, incomplete=False):
    entries = []
    for spec, days in zip(SHEETS, ((('2026-04-01', '100.75'),), (('2026-03-10', '0'),),
                                  (('2026-03-28', '10'), ('2026-04-01', '11')))):
        for day, value in days:
            if incomplete and spec == SHEETS[1]:
                continue
            data = io.StringIO(newline='')
            output = csv.writer(data)
            output.writerow(['geo_id', 'metric_id', 'unit', 'perimeter_id', 'value', 'status', 'source_coordinate'])
            output.writerow(['iso3166-1-alpha2:RU', spec.metric_id, spec.unit, 'source-declared', value,
                             'observed', 'source-book/Sheet1!B2'])
            asset_id = f'{spec.metric_id}-{day}'
            path = f'datasets/{spec.series_id}/{day}/1/observations.csv'
            body = data.getvalue().encode()
            _write(root / path, body)
            identity = ByteIdentity.of(body)
            entries.append({'asset_id': asset_id, 'series_id': spec.series_id, 'issue_id': day,
                'revision': '1', 'representation': 'dataset', 'relative_path': path,
                'size': identity.size, 'sha256': identity.sha256, 'format': 'csv',
                'schema_id': 'regional-observations-v1', 'source_date': day,
                'date_basis': spec.date_basis, 'source': 'authored offline fixture',
                'perimeter_id': 'source-declared', 'completeness': 'complete', 'selected': True})
    _document(root / 'catalog/layout.json', {'layout_version': 1})
    identity = _document(root / 'catalog/snapshots/pilot.json', {'schema_version': 1,
        'layout_version': 1, 'snapshot_id': 'pilot', 'status': 'completed', 'assets': entries})
    _document(root / 'catalog/current.json', {'snapshot_id': 'pilot', **identity})
    return entries


@pytest.mark.parametrize(('incomplete', 'allow_partial', 'outcome'), (
    (False, False, 'succeeded'), (True, False, 'failed'), (True, True, 'partial'),
))
def test_regional_mart_delivery(tmp_path, incomplete, allow_partial, outcome):
    inputs = tmp_path / 'inputs'
    _fixture(inputs, incomplete=incomplete)
    workspace = AnalyticalWorkspace(tmp_path / 'workspace', output_root=tmp_path / 'output', mode='offline')
    result = workspace.run('regional_mart', data_root=inputs, date_from='2026-03-01',
                           date_to='2026-03-31', allow_partial=allow_partial)
    assert result.outcome == outcome, result.manifest
    if outcome == 'failed':
        assert not result.downloads()
        assert result.manifest['outcome']['coverage'] == 'partial'
        return
    paths = {path.name: path for path in result.downloads()}
    assert set(paths) == set(BOOK_NAMES.values())
    index = json.loads(result.files(role='metadata')[0].read_text())
    assert result.files(role='metadata')[0].name == INDEX_NAME
    marker = json.loads((result.output_dir / 'complete.json').read_text())
    assert dict(marker['value']['mapping'])['delivery_id'] == result.manifest['metrics']['delivery_id']
    assert list(index['axes']['monthly']) == list(index['axes']['quarterly']) == ['2026-03-31']
    assert index['axes']['annual'] == []
    assert index['coverage']['status'] == ('partial' if incomplete else 'complete')
    by_metric = {row['metric']: row for row in index['rows']}
    assert by_metric['escrow_balance']['source_date'] == '2026-04-01'
    assert by_metric['territorial_offices']['alignment'] == 'previous_snapshot'
    assert by_metric['territorial_offices']['value'] == '10'
    assert by_metric['sme_entities']['value'] == (None if incomplete else '0')
    for role, name in BOOK_NAMES.items():
        assert ByteIdentity.of(paths[name].read_bytes()).sha256 == index['books'][role]['sha256']
        book = load_workbook(paths[name], read_only=True)
        try:
            assert book.sheetnames == [TOC, *(spec.name for spec in SHEETS)]
            assert book[SHEETS[0].name]['C3'].value == (None if role == 'annual' else 100.75)
        finally:
            book.close()


def test_regional_mart_rejects_bytes_changed_after_pinning(tmp_path):
    inputs = tmp_path / 'inputs'
    entries = _fixture(inputs)
    asset = inputs / entries[0]['relative_path']
    asset.write_bytes(asset.read_bytes().replace(b'100.75', b'901.75'))
    workspace = AnalyticalWorkspace(tmp_path / 'workspace', output_root=tmp_path / 'output', mode='offline')
    result = workspace.run('regional_mart', data_root=inputs, date_from='2026-03-01', date_to='2026-03-31')
    assert result.outcome == 'failed'
    assert not result.downloads()
    assert any(item.get('code') == 'regional_mart.input_invalid' for item in result.manifest['diagnostics'])


def test_regional_mart_reuses_qualified_native_national_parsers(tmp_path):
    from tests.domains_target.fns.fixtures import encoded, fixture
    from tests.unit.cbr_escrow.test_replay import publication

    inputs = tmp_path / 'inputs'
    entries = _fixture(inputs)
    native = (
        (publication(period='01042026', region='г. Москва', amount='100.75').payload.data,
         'xlsx', 'cbr-escrow-xlsx-v1'),
        (encoded(fixture(date(2026, 3, 10), count=1)), 'json', 'fns-sme-json-v1'),
        ((Path(__file__).parents[2] / 'fixtures/universal_core/offices-reg.csv').read_bytes(),
         'csv', 'cbr-territorial-offices-csv-v1'),
    )
    for row, (payload, extension, schema) in zip(entries, native):
        relative = f'originals/{row["series_id"]}/{row["issue_id"]}/1/observation.{extension}'
        _write(inputs / relative, payload)
        identity = ByteIdentity.of(payload)
        row.update(representation='original', relative_path=relative, size=identity.size,
                   sha256=identity.sha256, format=extension, schema_id=schema)
    identity = _document(inputs / 'catalog/snapshots/pilot.json', {'schema_version': 1,
        'layout_version': 1, 'snapshot_id': 'pilot', 'status': 'completed', 'assets': entries})
    _document(inputs / 'catalog/current.json', {'snapshot_id': 'pilot', **identity})
    workspace = AnalyticalWorkspace(tmp_path / 'workspace', output_root=tmp_path / 'output', mode='offline')
    result = workspace.run('regional_mart', data_root=inputs, date_from='2026-03-01', date_to='2026-03-31')
    assert result.outcome == 'succeeded', result.manifest.get('failure')
    index = json.loads(result.files(role='metadata')[0].read_text())
    by_metric = {row['metric']: row for row in index['rows']}
    assert by_metric['escrow_balance']['value'] == '100.75'
    assert 'Regions!' in by_metric['escrow_balance']['source_coordinate']
    assert by_metric['sme_entities']['value'] == 101
    assert 'json:' in by_metric['sme_entities']['source_coordinate']
    assert by_metric['territorial_offices']['value'] == '10'
    assert by_metric['territorial_offices']['source_coordinate'] == 'row:3'
