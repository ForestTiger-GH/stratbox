"""Checks at the public collection boundary, including replacement and recovery."""
from pathlib import Path

import pytest

from stratbox.sdk import DataSpace
from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes
from tests.integration.notebook_tasks.test_originals import workbook_bytes


TARGET = "cbr.household_lending.mortgage_full"
NEIGHBOR = "cbr.household_lending.mortgage_debt"
BRANCH = Path("originals/russia/authorities/cbr/household-lending")
NAME = "02_02_Mortgage.xlsx"
KEP = "rosstat.short_term_indicators"


def test_preview_planning_and_missing_input_leave_no_empty_data_branches(tmp_path):
    root = DataSpace.initialize(tmp_path / "space")
    with DataSpace.open(root, mode="offline") as space:
        assert space.incoming(TARGET, create=False) == root / BRANCH
        assert space.inspect(TARGET) == ()
        space.prepare("operation.series.acquire", target=TARGET)
        with pytest.raises(FileNotFoundError):
            space.acquire(TARGET)
        assert {file.name for file in root.iterdir()} == {".stratbox", "_registry"}
        assert space.incoming(TARGET) == root / BRANCH
        assert set((root / "originals").rglob("*")) == {
            root / part for part in (BRANCH, *BRANCH.parents) if len(part.parts) > 1}
        assert not list((root / BRANCH).iterdir())


def test_same_name_revisions_restore_exact_snapshots_and_roll_back_without_scaffolding(tmp_path):
    path = tmp_path / BRANCH / NAME
    with DataSpace.open(tmp_path) as space:
        first, = space.capture(TARGET, "", b"first", filename=NAME)
        frozen = space.store.snapshot([first], metadata={})
        second, = space.capture(TARGET, "", b"second", filename=NAME)
        assert first.key != second.key and first.relative_path == second.relative_path
        assert space.store.member(first.relative_path) == second
        assert space.store.member(first.key) == first
        assert not space.inspect(TARGET)
        assert space.read(first) == b"first"
        assert not (tmp_path / ".stratbox/history").exists()
        assert path.read_bytes() == b"second"
    with DataSpace.open(tmp_path, mode="offline") as space:
        assert space.store.load_snapshot(frozen) == (first,)
        assert space.store.path(first).read_bytes() == b"first"
        assert path.read_bytes() == b"second"
        assert space.capture(TARGET, "", b"first", filename=NAME) == (first,)
        assert space.resolve(TARGET) == first and space.read(second) == b"second"
        assert path.read_bytes() == b"first"
        assert list(path.parent.iterdir()) == [path]
        assert not (tmp_path / first.key).exists()


def test_manual_replacement_is_a_new_delivery_and_unrelated_writes_are_refused(tmp_path):
    with DataSpace.open(tmp_path, mode="offline") as space:
        path = space.incoming(TARGET) / NAME
        path.write_bytes(workbook_bytes("source"))
        with pytest.raises(FileExistsError):
            space.capture(TARGET, "", b"network", filename=NAME)
        assert not space.inventory(TARGET)
        first, = space.admit(TARGET)
        assert space.inspect(TARGET) == ()
        different = workbook_bytes("replacement")
        path.write_bytes(different)
        with pytest.raises(FileExistsError):
            space.capture(TARGET, "", b"new network", filename=NAME)
        assert path.read_bytes() == different
        second, = space.admit(TARGET)
        assert second != first and space.read(second) == different
        with pytest.raises(FileExistsError):
            space.capture(NEIGHBOR, "", different, filename=NAME)
        with pytest.raises(FileExistsError):
            space.capture(TARGET, "", b"other", filename=NAME.upper())
        assert space.inventory(TARGET) == (first, second)
        assert list(path.parent.iterdir()) == [path]


def test_equal_bytes_under_different_publisher_names_remain_addressable(tmp_path):
    with DataSpace.open(tmp_path) as space:
        first, = space.capture(TARGET, "", b"same", filename="Before.xlsx")
        second, = space.capture(TARGET, "", b"same", filename="After.xlsx")
        assert first.sha256 == second.sha256 and first.key != second.key
        assert {file.name for file in (tmp_path / BRANCH).iterdir()} == {"Before.xlsx", "After.xlsx"}
        assert space.capture(TARGET, "", b"same", filename="After.xlsx") == (second,)
        child, = space.capture(TARGET, "", b"data", parent=second, filename="output.csv", role="records")
        assert space.store.member(child.parent_path) == second
        assert space.read(first) == space.read(second)


def test_failed_plan_before_projection_recovers_on_reopen(tmp_path, monkeypatch):
    def interrupted():
        raise OSError("interrupted")

    with DataSpace.open(tmp_path) as space:
        previous, = space.capture(TARGET, "", b"previous", filename=NAME)
        monkeypatch.setattr(space.store, "_sync_views", interrupted)
        with pytest.raises(OSError, match="interrupted"):
            space.capture(TARGET, "", b"latest", filename=NAME)
        assert space.resolve(TARGET) == previous
    with DataSpace.open(tmp_path) as space:
        latest = space.resolve(TARGET)
        assert space.store.path(latest) == tmp_path / BRANCH / NAME
        assert space.read(latest) == b"latest"
        assert space.read(previous) == b"previous"
        assert not space.inspect(TARGET)


def test_opt_in_kep_naming_does_not_redate_unchanged_uploads_or_rename_cbr(tmp_path):
    with DataSpace.open(tmp_path, original_naming={KEP: 'month'}) as space:
        source = space.incoming(KEP) / "КЭП2.xlsx"
        source.write_bytes(synthetic_kep2_bytes())
        ref, = space.admit(KEP, issue="2025-01")
        assert space.store.path(ref) == source.with_name("2025-01.xlsx")
        assert source.read_bytes() == space.read(ref)
        assert not space.admit(KEP, issue="2025-02")
        cbr, = space.capture(TARGET, "", b"source", filename=NAME)
        assert space.store.path(cbr) == tmp_path / BRANCH / NAME
