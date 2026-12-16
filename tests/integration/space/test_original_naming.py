"""One naming policy for publication assets, series, and manual deliveries."""

from pathlib import Path

import pytest

from stratbox.domains.minfin.common.access import FEDERAL_INDEX
from stratbox.sdk import DataSpace
from tests.integration.notebook_tasks.http_fixture import ResourceHTTP
from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes
from tests.integration.notebook_tasks.test_originals import workbook_bytes


KEP = 'rosstat.short_term_indicators'
SEP = 'rosstat.socioeconomic_russia'
REGIONS = 'rosstat.socioeconomic_regions'
FEDERAL = 'minfin.fedbud.annex3.monthly'
PUBLISHER = 'Prilozhenie_3_dannye_109-111_demo_mes.xlsx'


@pytest.mark.parametrize('method, expected', [
    ('original', 'Federal_Budget.XLSX'),
    ('year', '2026.XLSX'),
    ('month', '2026-11.XLSX'),
    ('day', '2026-11-12.XLSX'),
    ('prefix-year', 'annex3-monthly-2026.XLSX'),
    ('prefix-month', 'annex3-monthly-2026-11.XLSX'),
    ('prefix-day', 'annex3-monthly-2026-11-12.XLSX'),
])
def test_methods_retain_publisher_spelling_and_exact_issue(tmp_path, method, expected):
    with DataSpace.open(tmp_path, original_naming=method) as space:
        ref, = space.capture(FEDERAL, '2026-11-12', b'table', filename='Federal_Budget.XLSX')
        assert space.store.path(ref) == tmp_path / 'originals/russia/authorities/minfin/fedbud' / expected
        assert ref.metadata['filename'] == 'Federal_Budget.XLSX'
        assert ref.metadata['issue'] == '2026-11-12'
        assert space.read(ref) == b'table'


def test_rosstat_native_issues_identify_only_the_correct_primary_asset(tmp_path):
    rules = {SEP: 'month', REGIONS: 'prefix-month', KEP: 'prefix-month'}
    with DataSpace.open(tmp_path, mode='offline', original_naming=rules,
                        original_prefix={KEP: 'KEP', REGIONS: 'SEP'}) as space:
        deliveries = [
            (SEP, 'report', 'osn-08-2026.pdf', b'%PDF-1.7\nfixture\n%%EOF', '2026-08', '2026-08.pdf'),
            (REGIONS, 'regional_archive', 'info-stat-06-2026.zip', archive_bytes({'table.txt': b'table'}),
             '2026-06', 'SEP-2026-06.zip'),
            (KEP, 'main_workbook', 'KEP2.xlsx', workbook_bytes('Indicators'), '2026-06', 'KEP-2026-06.xlsx'),
        ]
        for target, asset, name, data, issue, expected in deliveries:
            upload = space.incoming(target, asset_id=asset) / name
            upload.write_bytes(data)
            if target != KEP:
                assert not space.admit(target, asset_id='tables')
            ref, = space.admit(target, asset_id=asset, issue=issue if target == KEP else None)
            assert ref.metadata['issue'] == issue
            assert ref.metadata['filename'] == upload.name
            assert space.store.path(ref) == upload.with_name(expected)
            assert space.read(ref) == upload.read_bytes() == data

        # A naming choice for specific publishers leaves other targets unchanged.
        name = 'BUL_MO_2024.xlsx'
        municipality = 'rosstat.population_municipalities'
        upload = space.incoming(municipality) / name
        upload.write_bytes(workbook_bytes('Population'))
        ref, = space.admit(municipality)
        assert ref.metadata['issue'] == '2024'
        assert space.store.path(ref) == upload

    with DataSpace.open(tmp_path, mode='offline') as reopened:
        for target, asset, name, data, issue, expected in deliveries:
            ref = reopened.acquire(target, issue=issue, asset_id=asset).original_ref
            assert Path(ref.relative_path).name == expected
            assert ref.metadata['filename'] == name and reopened.read(ref) == data
            assert len(reopened.inventory(target, asset_id=asset)) == 1


def test_minfin_index_date_is_used_without_losing_document_identity(tmp_path):
    url = 'https://minfin.gov.ru/common/upload/library/' + PUBLISHER
    index = ('<div class="document_card" data-href="/ru/?id_57=80042">'
             '<span class="date">Изменено: 12.11.2026</span>'
             f'<a class="file_item" href="{url}">Monthly</a></div>').encode()
    data = workbook_bytes('Budget')
    http = ResourceHTTP({FEDERAL_INDEX: (index, 'text/html'), url: (data, 'application/octet-stream')})
    with DataSpace.open(tmp_path, network='registered', providers={'http': http},
                        original_naming='prefix-day', original_prefix='Budget') as space:
        result = space.acquire(FEDERAL)
        ref = result.original_ref
        assert http.requests == [FEDERAL_INDEX, url]
        assert ref.metadata['filename'] == PUBLISHER
        assert ref.metadata['document_id'] == 'id_57:80042'
        assert ref.metadata['modified_on'] == '2026-11-12'
        assert result.files() == (space.incoming(FEDERAL) / 'Budget-2026-11-12.xlsx',)
    with DataSpace.open(tmp_path, mode='offline') as reopened:
        assert reopened.acquire(FEDERAL, issue='2026-11-12').original_ref == ref
        assert reopened.read(ref) == data


def test_dated_manual_budget_preserves_sibling_slots_and_safe_renaming(tmp_path):
    source = 'minfin.fedbud.annex3.quarterly'
    day = '2026-09-11'
    with DataSpace.open(tmp_path, mode='offline', original_naming='prefix-month') as space:
        folder = space.incoming(FEDERAL, issue=day)
        for tag in ('mes', 'kvartal'):
            (folder / PUBLISHER.replace('_mes.', f'_{tag}.')).write_bytes(workbook_bytes(tag))
        one, = space.admit(FEDERAL)
        two, = space.admit(source)
        assert space.store.path(one) == space.incoming(FEDERAL) / 'annex3-monthly-2026-09.xlsx'
        assert space.store.path(two) == space.incoming(FEDERAL) / 'annex3-quarterly-2026-09.xlsx'
        assert one.metadata['issue'] == two.metadata['issue'] == day
        assert space.read(one) != space.read(two)


def test_missing_calendar_or_missing_precision_never_invents_a_date(tmp_path):
    with DataSpace.open(tmp_path, original_naming='day') as space:
        with pytest.raises(ValueError):
            space.capture(KEP, '2026-08', b'table', filename='KEP2.xlsx')
        with pytest.raises(ValueError):
            space.capture(FEDERAL, 'id_57:80042', b'table', filename=PUBLISHER)
        with pytest.raises(ValueError):
            space.capture('cbr.household_lending.mortgage_full', '', b'table', filename='02_02_Mortgage.xlsx')
        assert not space.store.list()
        assert not (tmp_path / 'originals').exists()


def test_lossy_date_name_blocks_different_issues_but_allows_a_correction(tmp_path):
    with DataSpace.open(tmp_path, original_naming='month') as space:
        first, = space.capture(FEDERAL, '2026-11-12', b'first', filename=PUBLISHER)
        with pytest.raises(FileExistsError):
            space.capture(FEDERAL, '2026-11-14', b'unrelated', filename=PUBLISHER)
        assert space.read(first) == b'first'
        assert space.inventory(FEDERAL) == (first,)
        correction, = space.capture(FEDERAL, '2026-11-12', b'corrected', filename=PUBLISHER)
        assert first.key != correction.key and first.relative_path == correction.relative_path
        assert space.read(first) == b'first' and space.read(correction) == b'corrected'


@pytest.mark.parametrize('method, prefix', [
    ('unexpected', None), ('prefix-month', '../other'), ('prefix-year', 'a/b'), ('prefix-day', 'a\\b')
])
def test_invalid_naming_requests_cannot_escape_collection(tmp_path, method, prefix):
    with pytest.raises(ValueError):
        with DataSpace.open(tmp_path, original_naming=method, original_prefix=prefix) as space:
            space.capture(FEDERAL, '2026-11-12', b'table', filename=PUBLISHER)
    assert not (tmp_path / 'originals').exists()


@pytest.mark.parametrize('target,asset,page,latest,older,issue,preset,expected', [
    (SEP, 'report', 'compendium/document/50801', 'osn-08-2026.pdf', 'osn-12-2025.pdf',
     '2026-08', 'month', '2026-08.pdf'),
    (REGIONS, 'regional_archive', 'folder/11109/document/13259', 'info-stat-06-2026.zip',
     'info-stat-12-2025.zip', '2026-06', 'month', '2026-06.zip'),
    (KEP, None, 'compendium/document/50802', 'kep-2026-11.xlsx', 'kep-2025-12.xlsx',
     '2026-11', 'prefix-month', 'main-workbook-2026-11.xlsx'),
    ('rosstat.population_municipalities', None, 'compendium/document/13282', 'BUL_MO_2024.xlsx',
     'BUL_MO_2022.xlsx', '2024', 'year', '2024.xlsx'),
])
def test_remote_period_uses_publisher_order_and_bound_asset(
        tmp_path, target, asset, page, latest, older, issue, preset, expected):
    index_url = 'https://rosstat.gov.ru/' + page
    media = 'https://rosstat.gov.ru/storage/mediabank/'
    index = (f'<a href="{media}{latest}">Publication</a>'
             f'<a href="{media}tables_{latest}">Таблицы</a>'
             f'<a href="{media}{older}">Earlier publication</a>').encode()
    if latest.endswith('.pdf'):
        body = b'%PDF-1.7\nfixture\n%%EOF'
    elif latest.endswith('.zip'):
        body = archive_bytes({'table.txt': b'table'})
    else:
        body = workbook_bytes('Indicators')
    http = ResourceHTTP({index_url: (index, 'text/html'), media + latest: (body, 'application/octet-stream')})
    with DataSpace.open(tmp_path, network='registered', providers={'http': http},
                        original_naming=preset) as space:
        ref = space.acquire(target, asset_id=asset).original_ref
        assert http.requests == [index_url, media + latest]
        assert ref.metadata['issue'] == issue
        assert ref.metadata['filename'] == latest
        assert space.store.path(ref).name == expected
        assert space.read(ref) == body


def test_kept_monthly_upload_becomes_a_new_release_only_after_replacement(tmp_path):
    with DataSpace.open(tmp_path, mode='offline', original_naming='prefix-month',
                        original_prefix='Indicators') as space:
        upload = space.incoming(KEP) / 'KEP2.xlsx'
        first, second = workbook_bytes('January'), workbook_bytes('February')
        upload.write_bytes(first)
        january, = space.admit(KEP, issue='2026-01')
        assert not space.admit(KEP, issue='2026-02')
        upload.write_bytes(second)
        february, = space.admit(KEP, issue='2026-02')
        assert space.store.path(january) == upload.with_name('Indicators-2026-01.xlsx')
        assert space.store.path(february) == upload.with_name('Indicators-2026-02.xlsx')
        assert space.read(january) == first
        assert space.read(february) == upload.read_bytes() == second
        assert not space.admit(KEP, issue='2026-03')


def test_operator_can_date_a_flat_minfin_upload_without_using_the_file_clock(tmp_path):
    with DataSpace.open(tmp_path, mode='offline', original_naming='prefix-day',
                        original_prefix='Federal') as space:
        upload = space.incoming(FEDERAL) / PUBLISHER
        upload.write_bytes(workbook_bytes('Manual budget release'))
        (ref,) = space.capture(FEDERAL, '2026-11-12', upload)
        assert space.store.path(ref) == upload.with_name('Federal-2026-11-12.xlsx')
        assert ref.metadata['filename'] == upload.name and space.read(ref) == upload.read_bytes()
        assert space.acquire(FEDERAL).original_ref == ref
        assert space.inventory(FEDERAL) == (ref,)
