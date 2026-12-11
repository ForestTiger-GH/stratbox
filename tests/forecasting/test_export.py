from decimal import Decimal
from hashlib import sha256
from io import BytesIO

import openpyxl
import pytest

from stratbox.forecasting.export import render_xlsx
from stratbox.sdk.forecasting import (CellEdit, CellKey, ForecastExportOptions, ForecastPatch, ForecastScenario,
    ForecastWorkspace, NoteBlock, lending_forecast, parse_period)


def test_exact_edition_xlsx_rounding_note_checks_and_delivery(tmp_path):
    workspace = ForecastWorkspace(tmp_path / 'forecasts.db')
    document = lending_forecast('lending', 'Annual lending', first_year=2027, last_year=2027,
                                scenarios=(ForecastScenario('base', 'Base'),))
    workspace.create(document)
    key = CellKey('corporate', 'base', parse_period('2027'))
    retail = CellKey('retail', 'base', parse_period('2027'))
    workspace.apply_patch('lending', ForecastPatch(0, (CellEdit(key, Decimal('2.345')), CellEdit(retail, Decimal('1'))),
                                                   (NoteBlock('note', 'paragraph', '=4+4'),)))
    revision = workspace.seal_revision('lending', expected_version=1)
    workspace.apply_patch('lending', ForecastPatch(1, (CellEdit(key, Decimal('99')),)))
    options = ForecastExportOptions(indicator_ids=('corporate',), periods=(key.period,), decimals=2)
    destination = tmp_path / 'forecast.xlsx'
    saved = workspace.export(revision.id, destination, options=options)
    payload = destination.read_bytes()
    assert payload == render_xlsx(revision, options) and saved.receipt.observed_identity.sha256 == sha256(payload).hexdigest()
    assert workspace.export(revision.id, destination, options=options).receipt.status == 'already_present'
    with pytest.raises(ValueError, match='effect.conflict'):
        workspace.export_draft('lending', destination)
    book = openpyxl.load_workbook(BytesIO(payload))
    assert book['Forecast']['D2'].value == 2.35
    assert book['Note']['C2'].value == '=4+4' and book['Note']['C2'].data_type == 's'
    assert book['Basis']['B2'].value == 'sealed' and book['Basis']['B6'].value == revision.id
    assert 'Checks' in book.sheetnames and 'Calculation trace' in book.sheetnames
    draft = openpyxl.load_workbook(BytesIO(render_xlsx(workspace.load('lending'), options)))
    assert draft['Basis']['B2'].value == 'draft' and draft['Forecast']['D2'].value == 99
