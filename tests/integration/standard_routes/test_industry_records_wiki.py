"""Real layout fixture, offline calculated-only restart, and independent Wiki scopes."""
from io import BytesIO
from types import SimpleNamespace

import pytest
from openpyxl import load_workbook

from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.cbr.calculations.industry.records import ISSUANCE, PROFILE, derive
from stratbox.domains.cbr.methods.interpretation.industries import interpret
from stratbox.domains.cbr.methods.records.workbooks import native_tables
from stratbox.domains.cbr.series.corporate_lending.issuance_0104a import ISSUANCE_0104A_TABLE
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical.history.industry_records import (
    open_tables, publish_history, publish_issue, render_history, render_issue,
)
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import TableEvidenceSet
from tests.unit.macrobanks.test_cbr_industries_0104a_issuance import _book


def _tables(payload, fields=None):
    material = Material(payload, source_id=ISSUANCE)
    tables = TableEvidenceSet((read_workbook_cells(payload),), material, ISSUANCE, '2019-02-01')
    options = dict(source_name='01_04_A_New_loans_corp_20190201.xlsx', fields=fields)
    context = SimpleNamespace(parameters=options, checkpoint=lambda: None)
    return native_tables(interpret({'tables': tables}, ISSUANCE_0104A_TABLE, context)['dataset'])


def test_native_projection_selective_parity_and_gap_visibility():
    payload = _book(blank_component=True)
    full, selected = _tables(payload), _tables(payload, ('apk',))
    assert len(full) == len(selected) == 3
    for original, small in zip(full, selected, strict=True):
        assert len(original.rows) == 96 * 26 and len(small.rows) == 96 * 5
        assert original.table == small.table
        assert [r['value'] for r in derive(original).rows] == [r['value'] for r in derive(small).rows]
    results = {table.table: derive(table) for table in full}
    assert results['issued.rub'].rows[0]['value'] is None
    assert results['issued.total'].rows[0]['value'] == 174
    with pytest.raises(ValueError):
        render_issue(selected, tuple(results.values()))
    with pytest.raises(ValueError):
        render_history((results['issued.total'],))


def test_derived_only_offline_restart_and_independent_wiki(tmp_path):
    native = _tables(_book())
    apk = tuple(derive(table) for table in native)
    lpk = tuple(derive(table, 'lpk') for table in native)
    with DataSpace.open(tmp_path, network='offline') as space:
        for table in apk:
            space.retain_records(profile=PROFILE, dataset=table, selection='full')
    with DataSpace.open(tmp_path, network='offline') as space:
        assert not space.inventory(ISSUANCE, role='originals')
        replay = open_tables(space, ISSUANCE, '2019-02-01')
        assert {t.identity for t in replay} == {t.identity for t in apk}
        with pytest.raises(FileNotFoundError):
            open_tables(space, ISSUANCE, '2019-02-01', member=None)
        with pytest.raises(ValueError):
            render_issue((), replay)
        history = publish_history(space, replay, include_metadata=True)
        assert history.relative_path.startswith('wiki/industry-apk/')
        book = load_workbook(BytesIO(space.read(history)), read_only=True)
        try:
            assert book.sheetnames[-1] == 'Metadata'
            assert book['итого']['B4'].value == 174
            assert book['итого']['B3'].value == '01.2019'
        finally:
            book.close()
        issue = publish_issue(space, native, (*replay, *lpk))
        assert issue.relative_path.startswith('wiki/industry-issue/')
        book = load_workbook(BytesIO(space.read(issue)), read_only=True)
        try:
            assert len(book.sheetnames) == 3
            assert book['итого'].max_column == 29
            assert book['итого']['AB5'].value == 174 and book['итого']['AC5'].value == 30
            assert 'Stratbox' in book['итого']['A2'].value
        finally:
            book.close()
        assert not space.inventory(ISSUANCE, role='originals')


def test_regional_mart_accepts_live_or_derived_parent_without_xlsx():
    from stratbox.domains.cbr.methods.records.industry import regional_points
    source = next(t for t in _tables(_book()) if t.table == 'issued.total')
    published = tuple(regional_points(ISSUANCE, source.issue, source))
    assert published == tuple(regional_points(ISSUANCE, source.issue, derive(source)))
    assert published[0][0] == 'apk.issued.total' and published[0][3] == 174
    with pytest.raises(ValueError):
        tuple(regional_points(ISSUANCE, source.issue, derive(source, use='arithmetic')))
    with pytest.raises(ValueError):
        tuple(regional_points(ISSUANCE, source.issue, derive(source, 'lpk')))
