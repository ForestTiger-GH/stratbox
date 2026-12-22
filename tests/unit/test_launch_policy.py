"""Synthetic POSIX owners, one controlled host grant and personal state lifecycle."""
from contextlib import contextmanager
import json
import os
from pathlib import Path
import stat
from types import SimpleNamespace

import pytest

from stratbox.sdk import launch_settings as settings
from stratbox.extensions import LaunchError, SharedRoot, private_state_directory

pytestmark = pytest.mark.skipif(not hasattr(os, "getuid"), reason="POSIX credentials")


@pytest.fixture(autouse=True)
def isolated(tmp_path, monkeypatch):
    monkeypatch.setattr(settings, "_binding", None)
    monkeypatch.setattr(settings, "_policy_path", lambda: tmp_path / "absent")
    monkeypatch.delenv("STRATBOX_STATE_DIRECTORY", raising=False)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)


def test_managed_home_is_exact_and_never_waives_file_or_other_parents(tmp_path):
    uid, other = os.getuid(), os.getuid() + 100
    path = tmp_path / "keys/stratbox.env"
    data = {"uid": uid, "isolated": True, "home": {
        "path": str(tmp_path), "owner": other, "group": 22, "mode": "2775"}}
    approved = settings._parse_policy(json.dumps(data).encode(), (), ())
    chain = [(1, n, 0, 0, stat.S_IFDIR | 0o755) for n, _ in enumerate(path.parents)]
    chain[:2] = [(1, 21, uid, 22, stat.S_IFDIR | 0o2755), (1, 22, other, 22, stat.S_IFDIR | 0o2775)]

    def codes(policy, bits=0o600):
        stamp = (1, 12, uid, 22, stat.S_IFREG | bits, 1)
        return [code for code, _ in settings._access_rows(path, stamp, chain, policy)[1]]

    assert codes(None, 0o644) == ["CONFIG_OWNER", "CONFIG_DIRECTORY_PERMISSIONS", "CONFIG_FILE_PERMISSIONS"]
    assert codes(approved, 0o644) == ["CONFIG_FILE_PERMISSIONS"]
    assert codes(approved) == []
    chain[0] = (1, 21, uid, 22, stat.S_IFDIR | 0o2775)
    assert codes(approved) == ["CONFIG_DIRECTORY_PERMISSIONS"]
    chain[1] = (1, 22, other, 23, stat.S_IFDIR | 0o2775)
    assert "CONFIG_POLICY_MISMATCH" in codes(approved)


def test_malformed_or_user_writable_policy_is_fatal(tmp_path, monkeypatch):
    item = dict(path=str(tmp_path), owner=0, group=12, mode="2775")
    valid = dict(uid=os.getuid(), isolated=True, home=item)
    for problem in ({"isolated": False}, {"uid": True}, {"uid": os.getuid() + 1}, {"extra": 1},
                    {"home": dict(item, mode="2777")}, {"home": dict(item, path="/another")},
                    {"file": dict(item, mode="0644")}, {"home": dict(item, group=False)}):
        with pytest.raises(ValueError):
            settings._parse_policy(json.dumps({**valid, **problem}).encode(), (), ())
    with pytest.raises(ValueError):
        settings._parse_policy(b'{"uid":1,"uid":2}', (), ())
    path = settings._policy_path()
    path.write_text(json.dumps(valid))
    path.chmod(0o666)
    monkeypatch.setattr(settings, "_read_bound", lambda *a: pytest.fail("read untrusted policy"))
    with pytest.raises(LaunchError, match="CONFIG_POLICY_INVALID"):
        settings.resolve_settings({}, tmp_path)


def test_protected_file_can_supply_separate_groups_and_is_pinned(tmp_path, monkeypatch):
    file = tmp_path / "stratbox.env"
    file.write_bytes(b"FIRST=one\nSECOND=two\n")
    file.chmod(0o640)
    item = dict(path=str(file), owner=os.getuid(), group=file.stat().st_gid, mode="0640")
    policy = settings._parse_policy(json.dumps(dict(uid=os.getuid(), isolated=True, file=item)).encode(), (), ())
    monkeypatch.setattr(settings, "_launch_policy", lambda: policy)
    binding = settings.resolve_settings({"STRATBOX_SETTINGS_FILE": str(file)}, tmp_path)
    assert settings.read_settings(binding, {"FIRST"}) == {"FIRST": "one"}
    settings.bind_settings(binding, managed=True)
    assert settings.read_settings(settings.selected_settings(), {"SECOND"}, managed=True) == {"SECOND": "two"}
    monkeypatch.setattr(settings, "_launch_policy", lambda: None)
    with pytest.raises(LaunchError, match="CONFIG_CHANGED"):
        settings.read_settings(binding, {"FIRST"})


def test_private_state_reopens_and_guards_lock_and_journal(tmp_path):
    state, guard = private_state_directory()
    assert state == tmp_path / ".stratbox-work"
    assert stat.S_IMODE(state.stat().st_mode) in (0o700, 0o2700)
    marker = state / "kept"
    marker.write_bytes(b"local")
    same, again = private_state_directory()
    again()
    assert same == state and marker.read_bytes() == b"local"

    @contextmanager
    def connect():
        yield SimpleNamespace(scope_id="one")

    root = SharedRoot(connect, state=state, state_guard=guard)
    root.journal.parent.mkdir(parents=True, exist_ok=True)
    with root.acquire_task(timeout=1), root._publication_lock(timeout=1):
        assert root.check_state()
    with root.acquire_task(timeout=1):
        assert marker.exists()
    root.journal.symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(LaunchError, match="STATE_CHANGED"):
        list(root.reports())
    root.journal.unlink()
    state.rename(tmp_path / "saved")
    state.mkdir(mode=0o700)
    for action in (guard, root.acquire_task, root._publication_lock, lambda: list(root.reports())):
        with pytest.raises(LaunchError, match="STATE_CHANGED"):
            action()


def test_explicit_state_outside_untrusted_home(tmp_path, monkeypatch):
    home = tmp_path / "home"
    home.mkdir()
    home.chmod(0o775)
    monkeypatch.setattr(Path, "home", lambda: home)
    with pytest.raises(LaunchError, match="STATE_PERMISSIONS"):
        private_state_directory()
    assert not (home / ".stratbox-work").exists()
    target = tmp_path / "private"
    monkeypatch.setenv("STRATBOX_STATE_DIRECTORY", str(target))
    state, guard = private_state_directory()
    assert state == target
    state.chmod(0o755)
    with pytest.raises(LaunchError, match="STATE_CHANGED"):
        guard()
    with pytest.raises(LaunchError, match="STATE_PERMISSIONS"):
        private_state_directory()
    state.rmdir()
    state.symlink_to(tmp_path, target_is_directory=True)
    with pytest.raises(LaunchError, match="STATE_PERMISSIONS"):
        private_state_directory()
    monkeypatch.setenv("STRATBOX_STATE_DIRECTORY", "relative")
    with pytest.raises(LaunchError, match="STATE_INVALID_PATH"):
        private_state_directory()
