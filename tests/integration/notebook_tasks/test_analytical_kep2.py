"""Exercise the KEP2 notebook task through its installed SDK entry point."""

import csv
from io import BytesIO

from openpyxl import load_workbook

from stratbox.sdk.analytical import AnalyticalWorkspace
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes


def test_local_source_retention_and_cold_presentation_only_reuse(tmp_path):
    source = tmp_path / "2025-01.xlsx"
    source.write_bytes(synthetic_kep2_bytes())
    work = tmp_path / "work"
    outputs = tmp_path / "outputs"
    cold = AnalyticalWorkspace(work, output_root=outputs).run("kep2", source=source)
    assert cold.outcome == "succeeded", cold.manifest["failure"]
    assert cold.manifest["outcome"]["coverage"] == "complete"
    assert set(cold.manifest["metrics"]["frequencies"]) == {"annual", "quarterly", "monthly"}
    assert cold.manifest["metrics"]["reused_observations"] is False
    assert cold.manifest["coverage"]["groups"]["source_indicators"]["processed"] == 11

    source.unlink()
    reopened = AnalyticalWorkspace(work, output_root=outputs, mode="offline").run(
        "kep2", source=source, include_evidence=False, include_metadata=False, include_csv=True)
    assert reopened.outcome == "succeeded", reopened.manifest["failure"]
    assert reopened.manifest["metrics"]["reused_observations"] is True
    for key in ("original_sha256", "observation_sha256", "dataset_identity"):
        assert cold.manifest["metrics"][key] == reopened.manifest["metrics"][key]
    files = {path.suffix: path for path in reopened.files()}
    assert files.keys() == {".xlsx", ".csv"}
    workbook = load_workbook(files[".xlsx"], data_only=True)
    try:
        assert workbook.sheetnames == ["Росстат"]
        sheet = workbook.active
        assert sheet.freeze_panes == "C5"
        assert sheet["A3"].value == "Ежемесячные показатели"
        assert sheet["C4"].value == "2024-02-01"
        assert sheet["C5"].value == 110.2
        assert sheet["D5"].value is None
    finally:
        workbook.close()
    with files[".csv"].open(encoding="utf-8-sig", newline="") as stream:
        rows = tuple(csv.DictReader(stream))
    assert {row["frequency"] for row in rows} == {"monthly"}
    investment = {row["display_date"]: row for row in rows
                  if (row["indicator_id"], row["measure"]) == ("investment", "absolute")}
    assert investment["2024-02-01"]["value"] == "110.2"
    assert investment["2024-03-01"]["value_status"] == "dash"
    assert investment["2025-01-01"]["period_end"] == "2024-12-31"
    assert investment["2025-02-01"]["value"] == "0"


def test_same_month_revisions_and_reopened_source_basis(tmp_path):
    local_source = tmp_path / "workbook.xlsx"
    raw = synthetic_kep2_bytes()
    local_source.write_bytes(raw)
    output = tmp_path / "output"
    state = tmp_path / "state"
    args = {"source": local_source, "issue": "2025-01", "include_evidence": False}
    first = AnalyticalWorkspace(state, output_root=output).run("kep2", **args)
    assert first.outcome == "succeeded", first.manifest["failure"]

    book = load_workbook(BytesIO(raw))
    book["1.6 "]["G6"] = 117.3
    book.save(local_source)
    book.close()
    updated = AnalyticalWorkspace(state, output_root=output, mode="refresh").run("kep2", **args)
    assert updated.outcome == "succeeded", updated.manifest["failure"]
    assert not updated.manifest["metrics"]["reused_observations"]
    for key in ("original_sha256", "observation_sha256", "dataset_identity"):
        assert first.manifest["metrics"][key] != updated.manifest["metrics"][key]
    assert updated.manifest["metrics"]["issue"] == "2025-01"
    changed = load_workbook(updated.files()[0], data_only=True)
    assert changed.active["C5"].value == 117.3
    changed.close()

    local_source.write_bytes(raw)
    restored = AnalyticalWorkspace(state, output_root=output).run("kep2", **args)
    assert restored.outcome == "succeeded", restored.manifest["failure"]
    assert restored.manifest["metrics"]["reused_observations"]
    assert restored.manifest["metrics"]["dataset_identity"] == first.manifest["metrics"]["dataset_identity"]
    local_source.unlink()
    offline = AnalyticalWorkspace(state, output_root=output, mode="offline").run("kep2", **args)
    assert offline.outcome == "succeeded", offline.manifest["failure"]
    assert offline.manifest["metrics"]["dataset_identity"] == restored.manifest["metrics"]["dataset_identity"]


def test_one_missing_format_leaves_the_other_product_downloadable(tmp_path, monkeypatch):
    from stratbox.sdk.analytical.execution.context import TaskContext

    source = tmp_path / "2025-01.xlsx"
    source.write_bytes(synthetic_kep2_bytes())
    materialize = TaskContext.materialize

    def reject_csv(context, body, name, **options):
        if options.get("product_key") == "csv":
            raise OSError("Controlled CSV delivery failure")
        return materialize(context, body, name, **options)

    monkeypatch.setattr(TaskContext, "materialize", reject_csv)
    result = AnalyticalWorkspace(tmp_path / "state", output_root=tmp_path / "output").run(
        "kep2", source=source, include_csv=True)
    assert result.outcome == "partial", result.manifest["failure"]
    assert result.manifest["outcome"]["coverage"] == "complete"
    groups = result.manifest["coverage"]["groups"]
    assert groups["source_indicators"]["processed"] == 11
    assert groups["requested_formats"]["processed"] == 2
    assert groups["requested_formats"]["failed"] == 0
    assert result.manifest["coverage"]["units_by_group"]["requested_formats"]["csv"]["detail"] == "rendered"
    assert tuple(path.suffix for path in result.files()) == (".xlsx",)
    assert {item["product_key"]: item["delivery"] for item in result.manifest["products"]} == {
        "xlsx": "confirmed", "csv": "unavailable"}


def test_uncached_formula_remains_a_blank_with_exact_source_evidence(tmp_path):
    source = tmp_path / "2025-01.xlsx"
    book = load_workbook(BytesIO(synthetic_kep2_bytes()))
    book["1.6 "]["G6"] = "=1+2"
    book.save(source)
    book.close()
    result = AnalyticalWorkspace(tmp_path / "state", output_root=tmp_path / "output").run(
        "kep2", source=source)
    assert result.outcome == "partial", result.manifest["failure"]
    assert result.manifest["metrics"]["value_statuses"]["unparsed"] == 1
    book = load_workbook(result.files()[0], data_only=True)
    try:
        assert book["Росстат"]["C5"].value is None
        fields, *values = book["Evidence"].values
        row = next(record for values_row in values if (record := dict(zip(fields, values_row)))["formula"])
        assert (row["source_sheet"], row["source_row"], row["source_column"]) == ("1.6 ", "6", "7")
        assert row["formula"] == "1+2"
        assert row["value_status"] == "unparsed"
    finally:
        book.close()


def test_subgroup_and_empty_months_cannot_qualify_the_total_or_monthly_coverage(tmp_path):
    from stratbox.sdk import DataSpace
    with DataSpace.open(tmp_path, mode='offline') as space:
        source = space.incoming('rosstat.short_term_indicators') / '2025-01.xlsx'
        book = load_workbook(BytesIO(synthetic_kep2_bytes()))
        for cells in book['1.6 '].iter_rows(min_row=3, min_col=7, max_col=18):
            for cell in cells:
                cell.value = None
        book['1.12 ']['A3'] = 'Оборот розничной торговли продовольственными товарами, млрд рублей'
        book['1.12 ']['G6'] = 555.555
        book.save(source)
        book.close()
        result = space.run('kep2')
        assert result.outcome == 'partial', result.manifest.get('failure')
        assert result.manifest['coverage']['groups']['source_indicators']['processed'] < 11
        coverage = result.manifest['metrics']['indicator_coverage']
        assert coverage['investment']['monthly'] == {'status': 'unconfirmed', 'positions': 72,
                                                     'reported': 0, 'statuses': {'blank': 72}}
        assert coverage['investment']['quarterly']['reported'] > 0
        assert coverage['retail']['monthly']['status'] == 'absent'
        book = load_workbook(result.downloads()[0], data_only=True)
        try:
            assert not any(555.555 in row for row in book['Росстат'].values)
        finally:
            book.close()
