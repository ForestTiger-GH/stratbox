"""Offline provenance checks in disposable Git worktrees."""
from dataclasses import replace
import os
import shutil
import subprocess
import sys
from types import SimpleNamespace

import pytest

from stratbox.sdk import notebook_client as client
from stratbox.sdk import notebook_requirements as requirements
from stratbox.sdk import notebook_source as source


def _git(root, *args):
    env = {k: v for k, v in os.environ.items() if not k.upper().startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")
    return subprocess.check_output(
        ["git", "-C", str(root), "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
        env=env, text=True,
    ).strip()


def _commit(root):
    _git(root, "init", "-q")
    _git(root, "add", ".")
    _git(root, "commit", "-qm", "fixture")
    return _git(root, "rev-parse", "HEAD")


@pytest.fixture
def checkout(tmp_path, monkeypatch):
    if not shutil.which("git"):
        pytest.skip("local git required")
    root = tmp_path.resolve() / "stratbox"

    def prepare(*, combined=False, wrapped=False):
        other = root.parent / "stratbox-example"
        project = root / "archive" if wrapped else root
        core = project / "src/stratbox"
        core.mkdir(parents=True)
        (core / "__init__.py").write_text("")
        (project / "pyproject.toml").write_text('[project]\nname = "stratbox"')
        host = project if combined else other / "archive" if wrapped else other
        package = host / "src/stratbox_example"
        package.mkdir(parents=True)
        (package / "__init__.py").write_text("")
        (package / "_stratbox_runtime.py").write_text("")
        extra = project / "src/stratbox_extra"
        extra.mkdir()
        (extra / "__init__.py").write_text("")
        commits = {"core": _commit(root)}
        if not combined:
            commits["host"] = _commit(other)
        monkeypatch.setattr(source.stratbox, "__file__", str(core / "__init__.py"))
        monkeypatch.setenv("GIT_DIR", str(tmp_path / "irrelevant"))
        return project, package, commits

    return prepare


@pytest.mark.parametrize("combined", [False, True])
@pytest.mark.parametrize("wrapped", [False, True])
def test_local_source_identity(checkout, combined, wrapped):
    project, package, commits = checkout(combined=combined, wrapped=wrapped)
    cache = package / "__pycache__"
    cache.mkdir()
    (cache / "module.pyc").write_bytes(b"")
    selected = source._sources(project, False, commits)
    assert selected.commits == commits
    assert selected.package == package
    commits["core"] = "0" * 40
    assert selected.core != commits["core"]
    with pytest.raises(RuntimeError):
        source._sources(project, False, commits)
    (package / "_stratbox_runtime.py").write_text("# local edit\n")
    with pytest.raises(RuntimeError):
        selected.verify()


@pytest.mark.parametrize("commits", [
    {}, {"host": "0" * 40}, {"core": "a" * 7}, {"core": "A" * 40},
    {"core": "a" * 40, "other": "a" * 40}, {"core": None}, "a" * 40,
])
def test_invalid_or_unexpected_identity_is_rejected(tmp_path, commits):
    with pytest.raises(RuntimeError):
        source._sources(tmp_path, False, commits)
    with pytest.raises(RuntimeError):
        source._sources(tmp_path, True, {"core": "a" * 40})
    assert source._sources(tmp_path, True, None) is None
    assert source._sources(tmp_path, False, None) is None


def test_separate_checkout_needs_its_own_revision(checkout):
    project, package, commits = checkout()
    with pytest.raises(RuntimeError):
        source._sources(project, False, {"core": commits["core"]})
    with pytest.raises(RuntimeError):
        source._sources(project, False, dict(commits, host=commits["core"]))
    selected = source._sources(project, False, commits)
    _git(package.parents[1], "commit", "--allow-empty", "-qm", "advance")
    with pytest.raises(RuntimeError):
        selected.verify()


def test_combined_checkout_cannot_claim_two_revisions(checkout):
    project, _, commits = checkout(combined=True)
    with pytest.raises(RuntimeError):
        source._sources(project, False, dict(commits, host=commits["core"]))


def test_client_reports_only_selected_revisions_and_rechecks_origin(checkout, monkeypatch, capsys):
    project, package, commits = checkout()
    marker = package / "_stratbox_runtime.py"
    module = package.name + "._stratbox_runtime"
    adapter = SimpleNamespace(__file__=str(marker))
    descriptor = SimpleNamespace(value=module + ":create_providers", installed=False, origin=str(marker))
    monkeypatch.setitem(sys.modules, module, adapter)
    monkeypatch.setattr(source, "discover_provider_factory", lambda: descriptor)
    monkeypatch.setattr(source, "activate_sources", lambda *, require_host: None)
    monkeypatch.setattr(requirements, "source_project", lambda: project / "pyproject.toml")
    monkeypatch.setattr(client, "implementation_identity", lambda: "digest")
    monkeypatch.setattr(client, "_LOADED_BUILD", None)
    monkeypatch.setattr(client.NotebookRequest, "read", staticmethod(lambda *args: object()))
    monkeypatch.setattr(client, "_validate", lambda *args: ((), {}))
    monkeypatch.delenv("STRATBOX_APPROVED_BUILD", raising=False)
    monkeypatch.delenv("STRATBOX_MANAGED_FORMAT", raising=False)
    state = {"TASK": "example", "SHARED_DIRECTORY": "test-location"}
    public = "b" * 40
    session = source.open_source(state, project=project, hosted=False, task="example",
                                 revision=public, source_commits=commits)
    info = state["INSTALLATION"]
    assert info["revision_verified"] and info["source_revision"] == commits["core"]
    assert info["installation"] == "git" and info["source_commits"] == commits
    printed = capsys.readouterr().out
    assert all(value[:12] in printed for value in commits.values())
    assert public[:12] not in printed and "test-location" not in printed and str(project) not in printed
    with pytest.raises(RuntimeError):
        client._installed_build(public, False, replace(session._sources, host="a" * 40))
    with pytest.raises(RuntimeError):
        client._installed_build(public, False)
    adapter.__file__ = str(project / "other.py")
    with pytest.raises(RuntimeError):
        session._check(state)
