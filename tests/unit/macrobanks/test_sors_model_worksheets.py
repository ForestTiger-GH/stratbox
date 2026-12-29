"""Model records must reproduce the source interpretation at exact, independently admitted scope."""
from dataclasses import replace
from io import BytesIO
from types import SimpleNamespace

import openpyxl
import pandas as pd
import pytest

from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.russia.cbr.calculations.sors.inputs.common import source_records
from stratbox.domains.russia.cbr.calculations.sors.inputs.model_tables import _corporate
from stratbox.domains.russia.cbr.calculations.sors.inputs.regional_traditional import regional_traditional_from_flake
from stratbox.domains.russia.cbr.calculations.sors.inputs.worksheets import SERIES, regional_traditional
from stratbox.domains.russia.cbr.calculations.sors.publication import RoundingPolicy
from stratbox.domains.russia.cbr.domain import DOMAIN
from stratbox.domains.russia.cbr.methods.interpretation.industries import interpret
from stratbox.domains.russia.cbr.methods.records.workbooks import PROFILE
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.extraction import extract
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import sors
from stratbox.sdk.analytical.sors import model_sources, model_tables
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import WorkbookEvidence
from stratbox.shared.data.space.statistical_csv import encode_group, verify_group
from test_cbr_corporate_observations import _extract, _source_workbook
from test_cbr_industries_0105a_debt_corp import _workbook_bytes


DAY = "2026-06-01"
SME = "cbr.corporate_lending.sme_debt"


def _roundtrip(table):
    encoded = encode_group(table, PROFILE, table.coverage.scope, purpose="model_candidate")
    return verify_group(encoded, PROFILE, table.coverage.scope, purpose="model_candidate")["dataset"]


def test_c07_six_native_groups_reproduce_sealed_regional_input():
    raw = _workbook_bytes(report_date="01.06.2026", kemerovo_name="Кемеровская область - Кузбасс")
    original = Material(raw, source_id=SERIES)
    commands = DOMAIN.series[SERIES].commands
    context = SimpleNamespace(parameters={"source_name": "01_05_A_Debt_corp_20260601.xlsx",
                                          "issue_id": DAY}, checkpoint=lambda: None)
    physical = WorkbookEvidence(original, read_workbook_cells(raw))
    source = extract({"physical": physical}, commands["command.table.extract"].settings, context)
    dataset = interpret({"tables": source["tables"]}, commands["command.table.interpret"].settings,
                        context)["dataset"]
    tables = model_tables(dataset, as_of_date=DAY)
    assert len(tables) == 6
    retained = regional_traditional(tuple(reversed(tables)))
    assert retained.evidence.output == dataset.native.evidence.output
    assert retained.source_sha256 == original.identity.sha256
    assert " overdue rubles " in set(retained.df_stream["source_sheet_name"])
    observations, geography, atomic = regional_traditional_from_flake(retained, DAY, RoundingPolicy(step=1))
    assert (len(observations), len(geography), len(atomic)) == (14976, 96, 85)
    head, *rest = tables
    overdue = next(t for t in tables if t.table == "overdue.rub")
    first = overdue.rows[0]
    bad_control = replace(overdue, rows=({**first, "principal": (first["principal"][0] + 1, *first["principal"][1:])},
                                         *overdue.rows[1:]))
    with pytest.raises(ValueError):
        regional_traditional(tuple(bad_control if t is overdue else t for t in tables))
    for invalid in (
        rest,
        [replace(head, edition="e" * 64), *rest],
        [replace(head, rows=({**head.rows[0], "value": 999}, *head.rows[1:])), *rest],
        [replace(head, coverage=replace(head.coverage, scope="selected")), *rest],
        [replace(head, coverage=replace(head.coverage, controls=("sheet",))), *rest],
        [replace(head, kind="derived", parents=("apk",)), *rest],
    ):
        with pytest.raises(ValueError):
            regional_traditional(invalid)


def _portfolios():
    book = openpyxl.Workbook()
    book.remove(book.active)
    for caption, scope in (("Итого", ""), ("в  рублях", "в рублях"), ("в инвалюте", "в иностранной валюте")):
        for late in (False, True):
            prefix = "в т.ч. просроч. " if late else ""
            sheet = book.create_sheet(prefix + caption)
            title = "Просроченная задолженность" if late else "Задолженность"
            sheet.append([f"{title} по кредитам {scope}, млн руб."])
            sheet.append(["Категория", DAY])
            sheet.append(["МСП", 10 if late else 100])
            sheet.append(["ИП", 2 if late else 20])
    body = BytesIO()
    book.save(body)
    return _extract(_source_workbook(body.getvalue(), SME, "capture.2026-06-20"), periods=(DAY,))


def test_c13_exact_model_slice_keeps_both_portfolio_scopes_and_original_cells():
    original = _portfolios()
    tables = tuple(_roundtrip(table) for table in model_tables(original, as_of_date=DAY))
    assert len(tables) == 6
    assert all(t.issue == "rolling" and t.coverage.scope != "full" for t in tables)
    restored = _corporate(tuple(reversed(tables)), SME, DAY)
    pd.testing.assert_frame_equal(restored.observations, original.observations)
    model = source_records(restored, DAY, "01_11")
    assert set(model["portfolio_scope"]) == {"SME", "SME_IE"}
    assert len(model) == 12 and restored.source_identity == original.source_identity
    head, *others = tables
    altered = {**head.rows[0], "value": 999}
    with pytest.raises(ValueError):
        _corporate((replace(head, rows=(altered, *head.rows[1:])), *others), SME, DAY)
    with pytest.raises(ValueError):
        _corporate(tables, SME, "2026-07-01")
    with pytest.raises(ValueError):
        model_sources({"sme_national_totals": tables}, as_of_date=DAY)


@pytest.mark.parametrize("series", [
    "cbr.corporate_lending.fd_okved2", "cbr.corporate_lending.sme_fd_okved2",
])
def test_district_model_slices_keep_physical_sheet_names_and_exclude_flows(series):
    book = openpyxl.Workbook()
    book.remove(book.active)
    for name, title in (
        ("flow", "Объем кредитов за май 2026"),
        (" X\u00a0!", "Задолженность на 01.06.2026"),
        ("X", "Просроченная задолженность на 01.06.2026"),
    ):
        sheet = book.create_sheet(name)
        sheet.append([title + ", млн руб."])
        sheet.append(["Округ", *(letter + ". Section" for letter in "ABCDEFGHIJKLMNOP")])
        for number in range(8):
            sheet.append([f"{number} ФЕДЕРАЛЬНЫЙ ОКРУГ", *range(16)])
    body = BytesIO()
    book.save(body)
    original = _extract(_source_workbook(body.getvalue(), series, DAY))
    tables = model_tables(original, as_of_date=DAY)
    assert {t.table for t in tables} == {"district.debt.total", "district.overdue.total"}
    restored = _corporate(tables, series, DAY)
    expected = original.observations.query("period == @DAY").reset_index(drop=True)
    pd.testing.assert_frame_equal(restored.observations, expected)
    assert len(expected) == 256 and set(expected["sheet"]) == {" X\u00a0!", "X"}


def test_input_snapshot_rejects_missing_roles_before_publication(tmp_path):
    tables = model_tables(_portfolios(), as_of_date=DAY)
    with DataSpace.open(tmp_path, mode="offline") as space:
        assert not sors.input_snapshot(space, issue=DAY)
        with pytest.raises(ValueError, match="input_snapshot_required"):
            sors.reopen_inputs(space, issue=DAY)
        with pytest.raises(ValueError):
            sors.retain_inputs(space, {"sme_national_totals": tables}, issue=DAY)
        with pytest.raises(ValueError, match="ambiguous_inputs"):
            sors.restore(space, {}, config=None, snapshot_id="1" * 64)
        assert not space.store.list("records")
        assert not sors.input_snapshot(space, issue=DAY)


def test_native_model_slices_roundtrip_through_data_space(tmp_path):
    original = _portfolios()
    tables = model_tables(original, as_of_date=DAY)
    with DataSpace.open(tmp_path, mode="offline") as space:
        refs = tuple(space.retain_records(profile=PROFILE, selection=t.coverage.scope, dataset=t,
                                         purpose="model_candidate")["references"][0] for t in tables)
    with DataSpace.open(tmp_path, mode="offline", create=False) as space:
        assert not space.store.list("originals")
        with pytest.raises(ValueError, match="ineligible_use"):
            space.open_records(refs[0], profile=PROFILE, selection=tables[0].coverage.scope)
        from stratbox.sdk.analytical.regional.inputs import validate_pinned
        with pytest.raises(ValueError, match="regional scope"):
            validate_pinned(refs, {SME}, DAY, None)
        with pytest.raises(FileNotFoundError):
            space.resolve(SME, "records", issue="rolling", profile=PROFILE.id, selection="full",
                          table=tables[0].table)
        recovered = tuple(space.open_records(ref, profile=PROFILE, selection=t.coverage.scope,
                                             purpose="model_candidate")["dataset"]
                          for ref, t in zip(refs, tables, strict=True))
        restored = _corporate(recovered, SME, DAY)
        pd.testing.assert_frame_equal(restored.observations, original.observations)
        assert not sors.input_snapshot(space, issue=DAY)
        with pytest.raises(ValueError):
            _corporate(tuple(replace(t, semantics=dict(t.semantics, source_validation_scope="full"))
                             for t in recovered), SME, DAY)


def test_input_selection_reopens_exact_edition_and_rejects_other_scopes(tmp_path, monkeypatch):
    # Isolate storage with one real six-sheet book. The full admission function is
    # covered separately by the incomplete-vector test and the ten-source gate.
    def admit(groups, *, as_of_date, publication_step):
        tables = tuple(sorted(groups["sme_national_totals"], key=lambda t: t.table))
        source = _corporate(tables, SME, as_of_date)
        bundle = SimpleNamespace(as_of_date=as_of_date, publication_step=publication_step,
                                 method_fingerprint="fixture", evidence=source.evidence)
        return tables, bundle

    monkeypatch.setattr(sors, "admit_worksheets", admit)
    worksheets = {"sme_national_totals": model_tables(_portfolios(), as_of_date=DAY)}
    with DataSpace.open(tmp_path, mode="offline") as space:
        snapshot = sors.retain_inputs(space, worksheets, issue=DAY)
        assert sors.retain_inputs(space, worksheets, issue=DAY) == snapshot
        assert len(space.store.inspect_snapshot(snapshot)) == 6
        assert sors.input_snapshot(space, issue=DAY) == snapshot
        assert not sors.input_snapshot(space, issue=DAY, publication_step=10)
        with pytest.raises(ValueError, match="input_snapshot_mismatch"):
            sors.reopen_inputs(space, issue="2026-07-01", snapshot_id=snapshot)
        with pytest.raises(ValueError, match="input_snapshot_mismatch"):
            sors.reopen_inputs(space, issue=DAY, publication_step=10, snapshot_id=snapshot)
    with DataSpace.open(tmp_path, mode="offline", create=False) as space:
        reopened = sors.reopen_inputs(space, issue=DAY)
        assert reopened.evidence.output == admit(worksheets, as_of_date=DAY, publication_step=1.0)[1].evidence.output
