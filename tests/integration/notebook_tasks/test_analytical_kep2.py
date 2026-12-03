"""Exercise the KEP2 notebook task through its installed SDK entry point."""

import csv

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
    assert cold.manifest["coverage"]["processed"] == 11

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
        assert {row["frequency"] for row in csv.DictReader(stream)} == {"monthly"}
