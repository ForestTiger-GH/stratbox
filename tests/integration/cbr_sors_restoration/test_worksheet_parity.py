"""Opt-in cutover gate. Verify the input matrices *before* any expensive optimization."""
from dataclasses import replace
import os
from pathlib import Path
from types import SimpleNamespace

import pandas as pd
import pytest

from stratbox.core.formats.spreadsheets.cells import read_workbook_cells
from stratbox.domains.russia.cbr.calculations.sors.assembly import _identities
from stratbox.domains.russia.cbr.calculations.sors.contracts import SorsRunConfig
from stratbox.domains.russia.cbr.calculations.sors.inputs.contracts import SorsSourceInputs
from stratbox.domains.russia.cbr.calculations.sors.inputs.dependencies import DEPENDENCIES
from stratbox.domains.russia.cbr.calculations.sors.inputs.loader import parse_source_inputs
from stratbox.domains.russia.cbr.calculations.sors.inputs.worksheets import SERIES
from stratbox.domains.russia.cbr.domain import DOMAIN
from stratbox.domains.russia.cbr.methods.interpretation.industries import interpret
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.extraction import extract
from stratbox.sdk import DataSpace
from stratbox.sdk.analytical import sors
from stratbox.sdk.analytical.sors import model_sources, model_tables
from stratbox.shared.data.materials.carriers import Material
from stratbox.shared.data.physical import WorkbookEvidence
from test_real_snapshot import _files, interpreted_sources


@pytest.mark.parametrize("day", ["2026-06-01", "2026-07-01"])
def test_real_sors_model_inputs_match_native_record_reconstruction(day, tmp_path):
    root = os.environ.get("STRATBOX_SORS_REAL_DATA_DIR")
    if day == "2026-07-01":
        root = os.environ.get("STRATBOX_SORS_REAL_20260701_DIR") or root
    if not root:
        pytest.skip("SORS workbook snapshots are opt-in")
    paths = _files(Path(root), day.replace("-", ""))
    if day == "2026-07-01" and not paths.regional_traditional.exists():
        pytest.skip("The second snapshot is unavailable")
    paths.regional_totals_history = None
    original = Material(paths.regional_traditional.read_bytes(), source_id=SERIES)
    commands = DOMAIN.series[SERIES].commands
    context = SimpleNamespace(parameters={"source_name": paths.regional_traditional.name,
                                          "issue_id": day}, checkpoint=lambda: None)
    physical = WorkbookEvidence(original, read_workbook_cells(original.data))
    source = extract({"physical": physical}, commands["command.table.extract"].settings, context)
    regional = interpret({"tables": source["tables"]}, commands["command.table.interpret"].settings,
                         context)["dataset"]

    # Use the same original source identifier on both paths. Only C07 is
    # interpreted above. The other nine inputs use the established fixtures.
    paths.regional_traditional = None
    direct = replace(interpreted_sources(paths), regional_traditional=regional.native)
    expected = parse_source_inputs(direct, day)
    worksheets = {dep.input_name: model_tables(
        regional if dep.series_id == SERIES else getattr(direct, dep.input_name), as_of_date=day)
        for dep in DEPENDENCIES if dep.required}
    restored = model_sources(worksheets, as_of_date=day)
    actual = parse_source_inputs(SorsSourceInputs(**restored), day)
    assert len(worksheets) == 10 and len(actual.source_grid) == 18_266
    pd.testing.assert_frame_equal(actual.source_grid, expected.source_grid)
    pd.testing.assert_frame_equal(actual.validation_grid, expected.validation_grid)
    assert _identities(actual, SorsRunConfig(day)) == _identities(expected, SorsRunConfig(day))

    with DataSpace.open(tmp_path, mode="offline") as space:
        snapshot = sors.retain_inputs(space, worksheets, issue=day)
        assert sors.input_snapshot(space, issue=day) == snapshot
        assert len(space.store.inspect_snapshot(snapshot)) == 52
        assert not space.store.list("originals")
    with DataSpace.open(tmp_path, mode="offline", create=False) as space:
        cold = sors.reopen_inputs(space, issue=day, snapshot_id=snapshot)
        pd.testing.assert_frame_equal(cold.source_grid, expected.source_grid)
        pd.testing.assert_frame_equal(cold.validation_grid, expected.validation_grid)
        assert cold.evidence.output == actual.evidence.output
        assert _identities(cold, SorsRunConfig(day)) == _identities(expected, SorsRunConfig(day))
        if os.environ.get("STRATBOX_SORS_RUN_PERFORMANCE") == "1":
            saved = sors.restore(space, config=SorsRunConfig(day), snapshot_id=snapshot)
            assert len(saved.tables) == 6 and len(saved.references) == 12
            assert sum(len(t.rows) for t in saved.tables.values()) == 44_880
            selected = sors.reopen(space, issue=day, table="overdue.source_fx")
            assert selected.tables["overdue.source_fx"] == saved.tables["overdue.source_fx"]
