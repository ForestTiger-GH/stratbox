"""One local regional run from five publisher materials in the standard input collections."""

from contextlib import closing
from datetime import date
import json

from openpyxl import load_workbook

from stratbox.actions.products.regional_mart.periods.catalog import ESCROW, INDUSTRY, POPULATION
from stratbox.actions.products.regional_mart.contracts import BOOK_NAMES, INDEX_NAME
from stratbox.sdk import DataSpace
from tests.domains_target.fns.fixtures import FORM_EPOCHS, encoded, fixture, form_workbook
from tests.integration.notebook_tasks.test_dbf_exports import archive_bytes
from tests.integration.space.test_population_records import january
from tests.integration.standard_routes.test_regional_economy import (
    industrial_archive, project_finance_workbook,
)


def _cell(book, sheet, territory, day):
    from stratbox.shared.reference.geography import ROWS
    rows = book[sheet].iter_rows(min_row=6, values_only=True)
    headings = next(rows)
    column = next(i for i, stamp in enumerate(headings[2:], 2) if stamp and stamp.date() == day)
    return next(row[column] for spec, row in zip(ROWS, rows) if spec.row_id == territory)


def test_local_regional_edition_admits_manual_originals_without_prior_series_runs(tmp_path):
    day, _, indicators, kinds = FORM_EPOCHS[-1]
    legal = archive_bytes({'report_I.xlsx': form_workbook(indicators, kinds), 'report_II.xlsx': b'unused'})
    counters = fixture(count=1)
    counters[-1]['cnt_name'] = 'Республика Адыгея'
    materials = {
        'fns.1yur': (f'{day}.zip', legal),
        'fns.sme': ('statistics.json', encoded(counters)),
        POPULATION: ('BUL_MO_2024.xlsx', january(2024)),
        INDUSTRY: ('info-stat-06-2026.zip', industrial_archive()),
        ESCROW: ('01082026.xlsx', project_finance_workbook()),
    }
    with DataSpace.open(tmp_path, mode='offline') as space:
        for target, (filename, payload) in materials.items():
            (space.incoming(target) / filename).write_bytes(payload)
        result = space.run('regional_mart', profile='ru-macro', prepare='local', as_of='2026-12-17')
        assert result.outcome == 'partial'
        assert not result.original_refs
        assert len(result.records_refs) == 5
        assert {ref.metadata['target'] for ref in result.records_refs} == materials.keys()
        paths = {path.name: path for path in result.files()}
        assert paths.keys() == set(BOOK_NAMES.values())
        assert all(path.is_relative_to(tmp_path / 'wiki') for path in paths.values())
        index = json.loads(space.read(next(r for r in result.product_refs if r.member == INDEX_NAME)))
        assert {entry['target'] for entry in index['sources']} == materials.keys()
        assert index['axes']['monthly'][-1] == '2026-11-30'
        assert index['axes']['quarterly'][-1] == '2026-09-30'
        assert index['axes']['annual'][-1] == '2025-12-31'
        for role, name in BOOK_NAMES.items():
            with closing(load_workbook(paths[name], read_only=True, data_only=True)) as book:
                assert len(book.sheetnames) == {'monthly': 93, 'quarterly': 91, 'annual': 92}[role]
                assert not any('Офисы' in name or 'Ипотека' in name for name in book.sheetnames)
                assert ('ИПП_годКГоду' in book.sheetnames) == (role == 'annual')
                assert _cell(book, 'Население', 'sb-ru:adygea@subject', date(2023, 12, 31)) == 501
                if role != 'monthly':
                    continue
                assert _cell(book, 'МСП_Всего', 'sb-ru:adygea@subject', date(2026, 11, 30)) == 101
                assert _cell(book, 'МСП_Микро', 'sb-ru:adygea@subject', date(2026, 11, 30)) == 85
                assert _cell(book, 'ЮЛ_НеПрекратили', 'sb-ru:ru@source-declared', date(2026, 10, 31)) == 60
                assert _cell(book, 'ИПП_кГоду', 'sb-ru:belgorod@subject', date(2026, 1, 31)) == 99
                assert 'ИПП_сНачГода' not in book.sheetnames
                assert _cell(book, 'ПФ_ОстатокЭскроу', 'sb-ru:belgorod@subject', date(2026, 7, 31)) == 0.00725
                assert _cell(book, 'ПФ_Договоры', 'sb-ru:belgorod@subject', date(2026, 7, 31)) == 0


def test_mixed_escrow_layouts_isolate_rejected_file_and_replay_only_the_verified_values(tmp_path):
    from io import BytesIO
    from openpyxl import Workbook

    output = BytesIO()
    book = Workbook()
    book.active.append(['Not an escrow table'])
    book.save(output)
    book.close()
    with DataSpace.open(tmp_path, mode='offline') as space:
        directory = space.incoming(ESCROW)
        (directory / '01072026.xlsx').write_bytes(output.getvalue())
        (directory / '01082026.xlsx').write_bytes(project_finance_workbook())
        settings = dict(prepare='local', as_of='2026-12-17')
        run = space.run('regional_mart', **settings)
        assert run.outcome == 'partial'
        assert len(run.downloads()) == 3 and not run.original_refs and len(run.records_refs) == 1
        rejected, = run.manifest['rejected']
        assert rejected['target'] == ESCROW and rejected['issue'] == '2026-07-01'
        assert rejected['code'] == 'cbr.escrow_table_unresolved'
        assert any('01072026.xlsx' in warning for warning in run.manifest['warnings'])
        index = json.loads(space.read(next(r for r in run.product_refs if r.member == INDEX_NAME)))
        assert [s['issue'] for s in index['sources']] == ['2026-08-01']
        assert run.manifest['metrics']['values'] > 0
        strict = space.run('regional_mart', **settings, allow_partial=False)
        assert strict.outcome == 'failed' and not strict.downloads()
        again = space.run('regional_mart', snapshot_id=run.snapshot_id)
        assert again.outcome == 'partial' and again.downloads() == run.downloads()
        assert again.manifest['rejected'] == [rejected]
