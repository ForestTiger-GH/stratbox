"""Originals use the publisher's leaf name, independent of technical member keys."""

from io import BytesIO
from types import SimpleNamespace

import pytest
import xlwt

from stratbox.sdk import DataSpace
from stratbox.sdk.space.acquisition.sources import asset_filename, publisher_filename
from stratbox.sdk.analytical.originals import _planned_sources
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import HTTP, archive_bytes
from tests.integration.notebook_tasks.test_frank_directory import book
from tests.integration.standard_routes.test_selective_form_exports_example import dbf_bytes


CBR = 'originals/russia/authorities/cbr'
MORTGAGE = 'cbr.household_lending.mortgage_full'
MORTGAGE_URL = 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_02_Mortgage.xlsx'
OBS = 'cbr.banking_sector_structure.obs_table_20s'
OBS_URL = 'https://www.cbr.ru/Content/Document/File/115862/obs_tabl20%D1%81.xlsx'


def test_archiver_uses_only_the_selected_collection_and_keeps_the_published_extension(tmp_path):
    # The publisher can change the physical envelope without updating the URL.
    workbook = xlwt.Workbook()
    workbook.add_sheet('Source').write(0, 0, 'Legacy envelope')
    body = BytesIO()
    workbook.save(body)
    http = ResourceHTTP({MORTGAGE_URL: (body.getvalue(), 'application/vnd.ms-excel')})
    path = tmp_path / CBR / 'household-lending' / '02_02_Mortgage.xlsx'
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('cbr_originals', source_ids=[MORTGAGE])
        assert result.outcome == 'succeeded', result.manifest['failure']
        assert result.original_ref.metadata['format'] == 'xls'
        assert result.original_ref.metadata['filename'] == path.name
        assert result.files() == (path,)
        assert path.read_bytes() == body.getvalue()
        assert list((tmp_path / CBR).iterdir()) == [path.parent]
        assert list(path.parent.iterdir()) == [path]
    with DataSpace.open(tmp_path, mode='offline') as space:
        again = space.run('cbr_originals', source_ids=[MORTGAGE])
        assert again.outcome == 'succeeded', again.manifest['failure']
        assert again.original_refs == result.original_refs


@pytest.mark.parametrize('archiver', (True, False))
def test_archiver_and_series_decode_the_same_publisher_filename(tmp_path, archiver):
    body = book('original')
    http = ResourceHTTP({OBS_URL: (body, 'application/octet-stream')})
    path = tmp_path / CBR / 'banking-sector-structure' / 'obs_tabl20\u0441.xlsx'
    with DataSpace.open(tmp_path, providers={'http': http}) as space:
        result = space.run('cbr_originals', source_ids=[OBS]) if archiver else space.acquire(OBS)
        assert result.outcome == 'succeeded', result.manifest['failure']
        assert result.original_ref.metadata['filename'] == path.name
        assert result.files() == (path,)
        assert path.read_bytes() == body


def test_reporting_forms_expose_exact_archive_and_selected_dbf_names(tmp_path):
    url = 'https://www.cbr.ru/vfs/credit/forms/101-20260401.zip'
    dbf = dbf_bytes(b'0001.20')
    source = archive_bytes({'Tables/ORIGINAL.DBF': dbf})
    with DataSpace.open(tmp_path, providers={'http': HTTP({url: source})}) as space:
        result = space.run('dbf_csv', form_codes=('101',), dates_override=('2026-04-01',),
                           save_dbf=True, save_originals=True)
        # A live index proves the selected issue only, so the inventory remains open.
        assert result.outcome in {'succeeded', 'partial'}, result.manifest['failure']
        assert result.manifest['coverage']['groups']['publications']['processed'] == 1
        folder = tmp_path / CBR / 'reporting-forms'
        assert {file.name: file.read_bytes() for file in folder.iterdir()} == {
            '101-20260401.zip': source, 'ORIGINAL.DBF': dbf}
        assert set(result.files(role='originals')) == set(folder.iterdir())


def test_leaf_decoding_never_changes_a_local_name_or_creates_a_directory():
    assert publisher_filename('https://cbr.ru/path/A%20%252F+1.XLSX?a=b#c') == 'A %2F+1.XLSX'
    local = SimpleNamespace(locator='inbox/Copy%20%2F.XLSX', metadata={'discovery': 'caller_local'})
    assert asset_filename(local) == 'Copy%20%2F.XLSX'
    for name in ('..%2FB.xlsx', 'safe%2Fb.xlsx', 'A%5CB.xlsx', 'file%00.xlsx', '%FF.xls'):
        with pytest.raises(ValueError):
            publisher_filename('https://cbr.ru/path/' + name)


def test_separate_collections_do_not_share_the_export_archives_name_allocator():
    locations = {'first': 'https://cbr.ru/a/Report.xlsx', 'second': 'https://cbr.ru/b/REPORT.XLSX'}
    catalog = SimpleNamespace(sources=SimpleNamespace(source=lambda key:
        SimpleNamespace(publication=SimpleNamespace(locator=locations[key], formats=('xlsx',)))))
    planned = _planned_sources(catalog, SimpleNamespace(source_ids=tuple(locations)), managed=True)
    assert planned == {'first': (locations['first'], 'Report.xlsx'), 'second': (locations['second'], 'REPORT.XLSX')}


def test_offline_archiver_identifies_each_native_workbook_in_a_shared_collection(tmp_path):
    other = 'cbr.household_lending.mortgage_debt'
    with DataSpace.open(tmp_path, mode='offline') as space:
        folder = space.incoming(MORTGAGE)
        selected = folder / '02_02_Mortgage.xlsx'
        sibling = folder / '02_14_Debt_mortgage.xlsx'
        selected.write_bytes(book('full'))
        sibling.write_bytes(book('debt'))
        result = space.run('cbr_originals', source_ids=[MORTGAGE])
        assert result.outcome == 'succeeded', result.manifest['failure']
        assert result.files() == (selected,)
        assert not space.inventory(other)
        assert space.acquire(other).files() == (sibling,)
        assert set(folder.iterdir()) == {selected, sibling}


def test_unnamed_supplied_workbooks_get_distinct_route_names(tmp_path):
    with DataSpace.open(tmp_path, mode='offline') as space:
        first = space.acquire(MORTGAGE, material=book('full'))
        second = space.acquire('cbr.household_lending.mortgage_debt', material=book('debt'))
        folder = tmp_path / CBR / 'household-lending'
        assert first.files() == (folder / 'mortgage-full.xlsx',)
        assert second.files() == (folder / 'mortgage-debt.xlsx',)


def test_explicit_office_html_retention_preserves_htm_spelling(tmp_path):
    from tests.unit.cbr_offices.helpers import BANK, HTML

    with DataSpace.open(tmp_path, mode='offline') as space:
        original = space.incoming(BANK) / 'c20261012t231112z.HTM'
        original.write_bytes(HTML.read_bytes())
        result = space.acquire(BANK, retain_original=True)
        assert result.files(role='originals') == (original,)
        assert result.original_ref.metadata['filename'] == original.name
        assert list(original.parent.iterdir()) == [original]
