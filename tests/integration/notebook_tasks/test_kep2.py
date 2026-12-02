"""Full KEP2 task outputs preserve scope, raw values, periods and three blocks."""
from datetime import date
from decimal import Decimal
from io import BytesIO
import csv

import pytest

from stratbox.core.storage.filestore import LocalFileStore
from stratbox.sdk import StrategyBox
from stratbox.shared.data.materials.carriers import Material
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
from examples.tasks.kep2 import INDICATORS, MEASURES, SOURCE, run_kep2_task


def read(box, reference):
    with box.invoke('command.material.read', inputs={'location': reference}) as result:
        assert result.outcome == 'succeeded', result.diagnostics
        return result.output('material')


@pytest.mark.parametrize('entrance', ('original', 'physical'))
def test_original_or_physical_entrance_retains_complete_long_data_and_monthly_three_blocks(tmp_path, entrance):
    from openpyxl import load_workbook
    raw = synthetic_kep2_bytes()
    original = Material(raw,
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', SOURCE,
        metadata={'issue_id': '2025-01', 'asset_id': 'main_workbook', 'format': 'xlsx'})
    with StrategyBox(providers={'filestore': LocalFileStore(tmp_path)}) as box:
        kwargs = {'original': original}
        if entrance == 'physical':
            with box.invoke('command.workbook.decode', inputs={'material': original}) as decoded:
                assert decoded.outcome == 'succeeded', decoded.diagnostics
                kwargs = {'physical': decoded.output('physical')}
                report = run_kep2_task(box, issue='2025-01', include_long_csv=True, **kwargs)
        else:
            report = run_kep2_task(box, issue='2025-01', include_long_csv=True, **kwargs)
        assert report['frequencies'] == ('annual', 'monthly', 'quarterly')
        assert len(INDICATORS) == 11
        assert set(row['indicator_id'] for row in report['dataset'].rows) == set(INDICATORS)
        assert set(row['measure'] for row in report['dataset'].rows) == set(MEASURES)
        assert read(box, report['original']).data == raw
        retained = read(box, report['observations'])
        with box.invoke('command.value.decode', inputs={'representation': retained}) as restored:
            assert restored.outcome == 'succeeded', restored.diagnostics
            assert restored.output('value').identity == report['dataset_identity']
            assert tuple(restored.output('value').rows) == tuple(report['dataset'].rows)
        monthly = report['monthly_dataset']
        assert monthly.rows and all(row['frequency'] == 'monthly' for row in monthly.rows)
        jan = next(row for row in monthly.rows if row['indicator_id'] == 'investment'
            and row['measure'] == 'absolute' and row['period_start'] == date(2024, 1, 1))
        assert jan['period_end'] == date(2024, 1, 31)
        assert jan['display_date'] == date(2024, 2, 1)
        assert jan['value'] == Decimal('110.2')
        assert any(row['value_status'] == 'dash' and row['value'] is None for row in monthly.rows)
        assert any(row['value'] == 0 and row['value_status'] == 'reported' for row in monthly.rows)
        workbook = load_workbook(BytesIO(read(box, report['monthly_workbook']).data), data_only=True)
        try:
            assert workbook.sheetnames == ['Rosstat']
            sheet = workbook['Rosstat']
            labels = tuple(row[1] for row in sheet.iter_rows(min_row=2, values_only=True)
                if row[0] is not None)
            # Native indices stay as percent indices, without applying growth
            # calculations or moving quarterly/annual values into monthly cells.
            assert labels == ('Абсолютные значения',) * 11 + ('% г/г',) * 11 + ('% к предыдущему периоду',) * 11
            assert any(cell.value == '2024-02-01' for cell in sheet[1])
        finally:
            workbook.close()
        rows = tuple(csv.DictReader(BytesIO(read(box, report['long_csv']).data).read().decode('utf-8-sig').splitlines()))
        assert {row['frequency'] for row in rows} == {'annual', 'quarterly', 'monthly'}


def test_task_requires_one_finite_entrance_and_explicit_issue():
    with pytest.raises(ValueError, match='exactly one'):
        run_kep2_task(None, issue='2025-01')
    with pytest.raises(ValueError, match='exactly one'):
        run_kep2_task(None, issue='2025-01', original=b'a', physical=object())
    with pytest.raises(ValueError, match='issue'):
        run_kep2_task(None, issue='', original=b'a')
