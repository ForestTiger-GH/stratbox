"""Host-bound directory selection and explicit publication through portable cells."""
from contextlib import nullcontext
import json
from unittest.mock import Mock

import pytest

from scripts.build_analytical_notebooks import build
from stratbox.sdk import notebook, notebook_client
from stratbox.sdk.space import DataSpace, SharedRoot
from stratbox.sdk.space.results.receipts import receipt
from tests.integration.test_shared_location import Files


@pytest.fixture(autouse=True)
def clean_kernel(monkeypatch):
    monkeypatch.setattr(notebook_client, "_LOCATION_RESOLVER", None)
    monkeypatch.setenv("STRATBOX_DEVELOPMENT", "1")
    for key in ("STRATBOX_DATA_ROOT", "STRATBOX_HOST_DIRECTORY", "STRATBOX_PREVIEW_ONLY"):
        monkeypatch.delenv(key, raising=False)


@pytest.fixture(scope="module")
def clients(tmp_path_factory):
    paths = build(tmp_path_factory.mktemp("bound-notebooks"), revision="a" * 40)
    output = {}
    for path in paths:
        if path.suffix != ".ipynb":
            continue
        model = json.loads(path.read_text(encoding="utf-8"))
        output[model["metadata"]["stratbox"]["task"]] = [
            compile("".join(cell["source"]), cell["id"], "exec")
            for cell in model["cells"] if cell["cell_type"] == "code"
        ]
    return output


@pytest.fixture
def shared(tmp_path):
    target = tmp_path / "target"
    target.mkdir()
    files = Files(target)
    root = SharedRoot(lambda: nullcontext(files), state=tmp_path / "private")
    resolve = Mock(return_value=root)
    notebook.install_location_resolver(resolve)
    return root, resolve, files


def test_binding_is_single_and_never_uses_notebook_resolvers(shared):
    root, resolve, _ = shared
    notebook.install_location_resolver(resolve)
    with pytest.raises(RuntimeError, match="already installed"):
        notebook.install_location_resolver(Mock())
    with pytest.raises(TypeError, match="callable"):
        notebook.install_location_resolver(None)
    forged = Mock(side_effect=AssertionError("unexpected callback"))
    state = dict(DATA_ROOT=object(), DATA_ROOT_RESOLVER=forged, DATA_ROOT_OPTIONS={"extra": 1},
                 _RESOLVED_ROOT=object(), _ACTIVE_ROOT=object(), HOST_DIRECTORY=True)
    assert notebook_client._location(state) is root
    resolve.assert_called_once_with("")
    forged.assert_not_called()


def test_binding_requires_a_shared_root_and_a_raw_string(tmp_path):
    resolve = Mock(return_value=tmp_path)
    notebook.install_location_resolver(resolve)
    with pytest.raises(TypeError, match="SHARED_DIRECTORY"):
        notebook_client._location({"SHARED_DIRECTORY": tmp_path})
    resolve.assert_not_called()
    with pytest.raises(TypeError, match="SharedRoot"):
        notebook_client._location({"SHARED_DIRECTORY": "test"})
    resolve.assert_called_once_with("test")


def test_shared_address_never_falls_back_to_local_storage(clients, tmp_path):
    assert len(clients) == 8
    for settings, install, *_ in clients.values():
        state = {}
        exec(settings, state)
        state.update(SHARED_DIRECTORY="requires-a-binding", DATA_ROOT=tmp_path / "unexpected")
        with pytest.raises(RuntimeError, match="SHARED_DIRECTORY"):
            exec(install, state)
        assert not state["INSTALL_VERIFIED"]
    assert not (tmp_path / "unexpected").exists()


def test_missing_host_path_and_object_injection_are_rejected(tmp_path):
    with pytest.raises(RuntimeError, match="host must supply"):
        notebook_client._location(dict(DATA_ROOT=tmp_path, HOST_DIRECTORY=True))
    with pytest.raises(ValueError, match="local path"):
        notebook_client._location(dict(DATA_ROOT=object()))
    with pytest.raises(RuntimeError, match="SHARED_DIRECTORY"):
        notebook_client._location(dict(DATA_ROOT=tmp_path, DATA_ROOT_RESOLVER=Mock()))


@pytest.mark.parametrize("run_id", [None, "", "   ", " leading", True, 12])
def test_resume_requires_an_explicit_run_before_access(clients, shared, run_id):
    _, resolve, _ = shared
    settings, install, *_ = clients["escrow_history"]
    state = {}
    exec(settings, state)
    state.update(RESUME_PUBLICATION=True, OPEN_RUN_ID=run_id)
    with pytest.raises(ValueError, match="OPEN_RUN_ID"):
        exec(install, state)
    resolve.assert_not_called()


def test_resume_requires_a_boolean_and_a_shared_location(clients, tmp_path):
    settings, install, *_ = clients["regional_mart"]
    state = {}
    exec(settings, state)
    state.update(OPEN_RUN_ID="saved", DATA_ROOT=tmp_path, RESUME_PUBLICATION="False")
    with pytest.raises(TypeError, match="RESUME_PUBLICATION"):
        exec(install, state)
    state["RESUME_PUBLICATION"] = True
    with pytest.raises(ValueError, match="shared directory"):
        exec(install, state)


def _saved_run(root, task):
    # Prepare a saved, unpublished receipt in the scope's private space.
    with DataSpace.open(root.for_task(task).prepare(), mode="offline") as space:
        refs = space.store.publish("originals", "russia/authorities/cbr/category/rolling/basic",
                                   {"source.xlsx": b"data"},
                                   metadata={"original_names": {"source.xlsx": "00.xlsx"}}, basis="local")
        return receipt(space, task, refs, manifest={
            "outcome": {"execution": "succeeded", "coverage": "complete"}
        }).run_id


@pytest.mark.parametrize("task", ["escrow_history", "regional_mart"])
@pytest.mark.parametrize("resume, preview", [(False, False), (True, False), (True, True)])
def test_saved_run_only_publishes_on_explicit_request(
        clients, shared, tmp_path, monkeypatch, capsys, task, resume, preview):
    root, resolve, files = shared
    run_id = _saved_run(root, task)
    monkeypatch.setenv("STRATBOX_HOST_DIRECTORY", "1")
    monkeypatch.setenv("STRATBOX_PREVIEW_ONLY", "1" if preview else "0")
    for operation in ("run", "submit"):
        monkeypatch.setattr(DataSpace, operation, Mock(side_effect=AssertionError("unexpected new run")))
    settings, install, workspace, run, present = clients[task]
    state = {}
    exec(settings, state)
    address = r"team\datasets\Q4"
    local = tmp_path / "unexpected"
    state.update(OPEN_RUN_ID=run_id, SHARED_DIRECTORY=address, DATA_ROOT=local,
                 RESUME_PUBLICATION=resume, REPLAY=True, PREFLIGHT_ONLY=False,
                 COVERAGE_ZIP=preview, DOWNLOAD_ZIP=preview)
    exec(install, state)
    exec(workspace, state)
    state["_ACTIVE_ROOT"] = local
    exec(run, state)
    exec(present, state)
    resolve.assert_called_once_with(address)
    assert address not in capsys.readouterr().out
    assert not local.exists()
    assert "download_session" not in state
    assert not state["replay_books"]
    assert not state["WORKSPACE_READY"] or task == "regional_mart"
    if preview:
        assert state["result"] is None and state["client"].phase == "previewed"
    else:
        assert state["result"].run_id == run_id
    if resume and not preview:
        assert files.writes and state["PUBLICATION"].status == "confirmed"
        assert state["PUBLICATION"].run_id == run_id
    else:
        assert not files.writes and state["PUBLICATION"] is None
    state["close_workspace"]()


@pytest.mark.parametrize("change", ["OPEN_RUN_ID", "RESUME_PUBLICATION", "SHARED_DIRECTORY", "workspace"])
def test_review_binds_run_directory_and_intent(clients, shared, change):
    root, resolve, files = shared
    task = "escrow_history"
    settings, install, workspace, run, _ = clients[task]
    state = {}
    exec(settings, state)
    state["OPEN_RUN_ID"] = _saved_run(root, task)
    exec(install, state)
    exec(workspace, state)
    state[change] = {"OPEN_RUN_ID": "other", "RESUME_PUBLICATION": True,
                     "SHARED_DIRECTORY": "other", "workspace": object()}[change]
    with pytest.raises(RuntimeError, match="Review"):
        exec(run, state)
    assert not state["WORKSPACE_READY"] and not files.writes
    resolve.assert_called_once_with("")



def test_host_may_select_a_local_default_only_for_an_empty_address(tmp_path):
    from stratbox.sdk.space import HostRoot
    bound = HostRoot(tmp_path)
    notebook.install_location_resolver(lambda address: bound)
    assert notebook_client._location({"SHARED_DIRECTORY": ""}) is bound
    with pytest.raises(TypeError, match="SharedRoot"):
        notebook_client._location({"SHARED_DIRECTORY": "explicit"})


def test_remote_manual_workbook_is_validated_without_rewriting_original(shared):
    from stratbox.sdk.notebook_tasks import _shared_inputs
    from tests.domains_target.rosstat.fixtures import synthetic_kep2_bytes

    root, _, files = shared
    target = "rosstat.short_term_indicators"
    root = root.for_task("kep2")
    state = dict(TASK="kep2", OPTIONS={"issue": "2025-01"},
                 PREFLIGHT_ONLY=True, READ_SHARED_INPUTS=True)
    with DataSpace.open(root, mode="offline") as space:
        folder = space.incoming(target, create=False)
        path = files.base / folder.relative_to(space.root) / "KEP2.xlsx"
        path.parent.mkdir(parents=True)
        body = synthetic_kep2_bytes()
        path.write_bytes(body)
        _shared_inputs(state, space, target, folder)
        assert not space.inventory(target)
        state["PREFLIGHT_ONLY"] = False
        for _ in range(2):
            _shared_inputs(state, space, target, folder)
        original, = space.inventory(target, issue="2025-01")
        assert space.read(original) == path.read_bytes() == body
    assert not files.writes


@pytest.mark.parametrize("role", ["read_only", "no_primary"])
def test_shared_client_checks_primary_destination_before_task(clients, shared, role):
    root, _, files = shared
    if role == "read_only":
        root._publication = "never"
    else:
        root._roles = frozenset({"originals"})
    settings, start, review, *_ = clients["kep2"]
    state = {}
    exec(settings, state)
    state.update(REQUIRE_SHARED=True, SHARED_DIRECTORY="approved", HTTP_POLICY="routed_only",
                 NETWORK="offline", RUN_MODE="offline")
    exec(start, state)
    with pytest.raises(PermissionError):
        exec(review, state)
    assert not files.writes and not state["WORKSPACE_READY"]
    assert state["result"] is None


def test_empty_selection_must_resolve_to_a_shared_root(shared):
    root, resolve, _ = shared
    cache = {}
    state = dict(REQUIRE_SHARED=True, SHARED_DIRECTORY="", DATA_ROOT=None)
    assert notebook_client._location(state, cache) is root
    assert notebook_client._location(state, cache) is root
    resolve.assert_called_once_with("")


def test_no_local_fallback_for_empty_required_selection(tmp_path):
    with pytest.raises(RuntimeError, match="SHARED_DIRECTORY"):
        notebook_client._location(dict(REQUIRE_SHARED=True, SHARED_DIRECTORY="", DATA_ROOT=tmp_path))
