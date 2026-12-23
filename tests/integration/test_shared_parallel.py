"""Independent notebook owners, selective intake and create-only races."""
from contextlib import nullcontext
from multiprocessing import get_context

import pytest

from stratbox.sdk.analytical.catalog import TASKS
from stratbox.sdk.space import DataSpace, PublicationError, SharedRoot
from stratbox.sdk.space.intake.task_sources import source_collections
from stratbox.sdk.space.results.receipts import receipt
from tests.integration.test_shared_location import Files
from tests.integration.test_shared_policy import original


@pytest.fixture
def directory(tmp_path):
    base = tmp_path / "exchange"
    base.mkdir()
    return Files(base)


def root(state, files, **options):
    return SharedRoot(lambda: nullcontext(files), state=state, **options)


def _other_process(state, exchange):
    location = root(state, Files(exchange))
    first = location.for_task("escrow_history")
    second = location.for_task("industry_apk")
    with second.acquire_task(timeout=0):
        with pytest.raises(TimeoutError, match="task_busy"):
            with first.acquire_task(timeout=0):
                pytest.fail("another process owns the same task")
        with pytest.raises(TimeoutError, match="publication_busy"):
            with second._publication_lock(timeout=0):
                pytest.fail("same publication scope")


def test_local_ownership_is_per_task_until_publication(tmp_path, directory):
    state = tmp_path / "user"
    location = root(state, directory)
    first, second = map(location.for_task, ("escrow_history", "industry_apk"))
    assert first.for_task("escrow_history") is first
    assert first.cache == location.for_task("escrow_history").cache
    assert first.identity == second.identity == location.identity
    assert first.cache != second.cache and first.journal != second.journal
    with pytest.raises(ValueError, match="invalid_task"):
        location.for_task("../bad")
    with first.acquire_task(), first._publication_lock():
        child = get_context("spawn").Process(target=_other_process, args=(state, directory.base))
        child.start()
        try:
            child.join(30)
            assert child.exitcode == 0
        finally:
            if child.is_alive():
                child.terminate()
                child.join(5)
    with first.acquire_task(timeout=0), second._publication_lock(timeout=0):
        assert not directory.writes


def test_precheck_is_non_mutating_and_preserves_policy(tmp_path, directory):
    location = root(tmp_path / "user", directory, publication="never", intake=False)
    task = location.for_task("kep2")
    task.check_access()
    assert task.publication == "never" and not task.intake
    with pytest.raises(PermissionError, match="publication_forbidden"):
        task.check_access(write=True)

    def deny_write():
        raise PermissionError("disabled")

    directory.check_writer = lambda: False
    with pytest.raises(PermissionError, match="write_unavailable"):
        root(tmp_path / "declined", directory).for_task("kep2").check_access(write=True)
    directory.check_writer = deny_write
    with pytest.raises(PermissionError, match="disabled"):
        root(tmp_path / "writer", directory).for_task("kep2").check_access(write=True)
    directory.scope_id = "other"
    with pytest.raises(ValueError, match="scope_changed"):
        task.check_access()
    assert not directory.writes


def test_registered_collections_cover_every_notebook(tmp_path):
    with DataSpace.open(tmp_path / "catalog", mode="offline") as space:
        selections = {task: source_collections(space, task) for task in TASKS}
        assert all(selections.values())
        assert selections["escrow_history"].isdisjoint(selections["kep2"])
        assert selections["dbf_csv"] & selections["banking_forms"]
        assert selections["escrow_history"] <= selections["regional_mart"]


def test_selective_intake_preserves_parents_and_avoids_unrelated_bytes(tmp_path, monkeypatch):
    from tests.integration.standard_routes.test_selected_cbr_forms import form_archive
    from tests.integration.space.test_shared_evidence import _release

    target = "cbr.reporting_forms.f101"
    with DataSpace.open(tmp_path / "writer", mode="offline") as writer:
        (writer.incoming(target) / "101-20260401.zip").write_bytes(form_archive())
        first = writer.run("scenario.series.refresh", target=target, issue="2026-04-01")
        unrelated = original(writer)
        refs = (*first.records_refs, unrelated, *first.technical_refs)
        files, _ = _release(tmp_path, writer, refs)
    read = files.open_read

    def selective(name):
        assert name != unrelated.relative_path
        return read(name)

    monkeypatch.setattr(files, "open_read", selective)
    reader = root(tmp_path / "reader", files).for_task("banking_forms")
    with DataSpace.open(reader, mode="offline") as space:
        assert reader.imported == 3
        record, = space.inventory(target, role="records")
        assert space.store.member(record.parent_path).role == "technical"
        assert reader.refresh(space) == 0


@pytest.mark.parametrize("policy, same", [("version", True), ("version", False), ("stop", False)])
def test_creator_wins_without_overwrite_or_blind_retry(tmp_path, directory, policy, same):
    location = root(tmp_path / "private", directory, conflict=policy).for_task("kep2")
    with DataSpace.open(location, mode="offline") as space:
        ref = original(space)
        result = receipt(space, "kep2", (ref,))
        winner = space.read(ref) if same else b"competing content"
        write = directory.write_new

        def race(path, chunks):
            if path == ref.relative_path:
                # The adapter may have consumed the entire one-pass input.
                list(chunks)
                write(path, (winner,))
                raise FileExistsError(path)
            write(path, chunks)

        directory.write_new = race
        if policy == "stop":
            with pytest.raises(PublicationError):
                location.publish(space, result)
            assert not location.releases()
        else:
            report = location.publish(space, result)
            assert report.status == "confirmed" and report.confirmed == 1
            assert report.matched == int(same) and report.versions == int(not same)
            assert location.publish(space, result).written == 0
            assert len(location.releases()) == 1
        assert (directory.base / ref.relative_path).read_bytes() == winner
