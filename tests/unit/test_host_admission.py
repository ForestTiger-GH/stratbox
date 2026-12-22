"""An existing directory and a named object grant distinct rights."""
from dataclasses import replace
from unittest.mock import Mock

import pytest

from stratbox.extensions import ObjectGrant, RootRequest, bind_local
from stratbox.sdk import notebook_client


def test_directory_and_revocation(tmp_path):
    root = tmp_path / "space"
    with pytest.raises(FileNotFoundError):
        bind_local(root)
    assert not root.exists()
    root.mkdir()
    gate = Mock(return_value=True)
    grant = bind_local(root, check=gate)
    grant.revalidate()
    gate.return_value = False
    with pytest.raises(PermissionError, match="revoked"):
        grant.revalidate()
    gate.return_value = True
    root.rename(tmp_path / "old")
    root.mkdir()
    with pytest.raises(PermissionError, match="host_changed"):
        grant.revalidate()


def test_object_is_not_a_directory(monkeypatch):
    item = ObjectGrant("item", "rev", "account", frozenset({"read"}), (("read", 4),),
                       lambda: ("item", "rev", "account"))
    item.require("read", size=4)
    with pytest.raises(ValueError, match="size_limit"):
        item.require("read", size=5)
    with pytest.raises(PermissionError, match="operation_denied"):
        item.require("export")
    with pytest.raises(PermissionError, match="changed"):
        replace(item, revision="other").require("read")
    monkeypatch.setattr(notebook_client, "_LOCATION_RESOLVER", lambda intent: item)
    with pytest.raises(PermissionError, match="directory_required"):
        notebook_client._location({"TASK": "kep2"})
    with pytest.raises(ValueError, match="missing_run"):
        RootRequest("kep2", "resume")


def test_review_freezes_nested_effects():
    state = {"OPTIONS": {"issues": ["2026-01"]}, "DOWNLOAD_ZIP": False}
    before = notebook_client._selection(state)
    state["PROGRESS_DETAIL"] = "compact"
    assert before == notebook_client._selection(state)
    state["OPTIONS"]["issues"][0] = "2026-02"
    assert before != notebook_client._selection(state)
    state["OPTIONS"]["issues"][0] = "2026-01"
    state["DOWNLOAD_ZIP"] = True
    assert before != notebook_client._selection(state)
