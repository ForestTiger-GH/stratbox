"""Exercise the actual startup cell. No hosted service or user directory is used."""
from pathlib import Path
from types import SimpleNamespace
import subprocess

import pytest

from scripts.build_analytical_notebooks import START


CORE = "https://git.example.test/group/core.git"
HOST = "https://git.example.test/group/environment.git"


def _session():
    ns = dict(environ={"STRATBOX_GIT_CORE": CORE, "STRATBOX_GIT_HOST": HOST},
              Path=Path, sys=SimpleNamespace(modules={}))
    exec(START.split("def _start():")[0], ns)
    ns["_personal_token"] = lambda: ""
    ns["_bootstrap_settings"] = lambda: {}
    return ns


@pytest.mark.parametrize("bad", [
    "http://git.example.test/p", "https://user@site.test/p", CORE + "?x=y", CORE + "#ref",
    "https://git.example.test/../p", "https://other.example.test/p",
])
def test_untrusted_or_ambiguous_source(bad):
    ns = _session()
    ns["environ"]["STRATBOX_GIT_CORE"] = bad
    with pytest.raises(RuntimeError):
        ns["_source_settings"]()


def _write(root, name, host):
    package = root / "src" / name
    package.mkdir(parents=True)
    (package / "__init__.py").touch()
    if host:
        (package / "_stratbox_runtime.py").touch()
    else:
        (root / "pyproject.toml").touch()


def _transport(ns, *, wrapped=False, combined=False, fail_host=False, race=False):
    calls = []
    versions = {CORE: "a" * 40, HOST: "b" * 40}
    folders = {}

    def send(root, config, args, label, payload=None, timeout=None):
        calls.append(args)
        if args[0] == "credential-cache":
            return b""
        if args[0] == "ls-remote":
            if fail_host and args[2] == HOST:
                raise RuntimeError("unavailable")
            return (versions[args[2]] + "\t" + args[3] + "\n").encode()
        if args[0] == "clone":
            url, path = args[-2:]
            folders[path] = url
            folder = Path(path) / "archive" if wrapped else Path(path)
            if url == CORE:
                _write(folder, "stratbox", False)
            if combined or url == HOST:
                _write(folder, "stratbox_example", True)
            if race and url == CORE:
                versions[CORE] = "c" * 40
            return b""
        assert args[0] == "-C"
        return versions[folders[args[1]]].encode()

    ns["_git_call"] = send
    return calls, versions


@pytest.mark.parametrize("wrapped", [True, False])
@pytest.mark.parametrize("combined", [True, False])
def test_fetch_reuse_and_change(wrapped, combined):
    ns = _session()
    if combined:
        del ns["environ"]["STRATBOX_GIT_HOST"]
    ns["environ"]["STRATBOX_GIT_CORE_BRANCH"] = "release/current"
    calls, versions = _transport(ns, wrapped=wrapped, combined=combined)
    sources = ns["_source_settings"]()
    project, commits = ns["_git_sources"](sources)
    try:
        assert (project / "pyproject.toml").exists()
        assert commits["core"] == versions[CORE] and ("host" in commits) != combined
        assert calls[0][-1] == "refs/heads/release/current"
        assert ns["_git_sources"](sources) == (project, commits)
        assert sum(a[0] == "clone" for a in calls) == len(sources)
        versions[CORE] = "d" * 40
        with pytest.raises(RuntimeError, match="Перезапустите"):
            ns["_git_sources"](sources)
        assert project.is_dir()
    finally:
        ns["_STRATBOX_SOURCE_SESSION"][3].cleanup()


def test_separate_kernels_and_retry():
    sessions = [_session(), _session()]
    roots = []
    try:
        for ns in sessions:
            calls, _ = _transport(ns, race=True)
            project, commits = ns["_git_sources"](ns["_source_settings"]())
            roots.append(project)
            assert commits["core"] == "c" * 40 and sum(a[0] == "clone" for a in calls) == 3
        assert roots[0] != roots[1]
        sessions[0]["_STRATBOX_SOURCE_SESSION"][3].cleanup()
        assert roots[1].exists()
    finally:
        for ns in sessions:
            if "_STRATBOX_SOURCE_SESSION" in ns:
                ns["_STRATBOX_SOURCE_SESSION"][3].cleanup()


def test_failed_second_remote_leaves_no_session():
    ns = _session()
    calls, _ = _transport(ns, fail_host=True)
    with pytest.raises(RuntimeError, match="unavailable"):
        ns["_git_sources"](ns["_source_settings"]())
    assert "_STRATBOX_SOURCE_SESSION" not in ns
    assert all(a[0] == "ls-remote" for a in calls)


def test_token_is_only_in_stdin_and_a_failed_git_call_is_sanitized(monkeypatch):
    ns = _session()
    marker = "test-only-private-input"
    ns["environ"]["GITLAB_PAT_TOKEN"] = marker
    ns["_personal_token"] = lambda: marker
    operations = []

    def run(argv, **kwargs):
        operations.append(argv[-1])
        assert marker not in repr(argv) and marker not in repr(kwargs["env"])
        if argv[-1] == "store":
            assert marker.encode() in kwargs["input"] and b"path=group/" in kwargs["input"]
        else:
            assert not kwargs["input"]
        return SimpleNamespace(returncode=int("ls-remote" in argv), stderr=marker.encode(), stdout=b"")

    monkeypatch.setattr(subprocess, "run", run)
    with pytest.raises(RuntimeError) as err:
        ns["_git_sources"](ns["_source_settings"]())
    assert marker not in str(err.value)
    assert operations == ["store", "store", "HEAD", "exit"]


def test_empty_user_file_does_not_hide_token_in_second_location(monkeypatch, tmp_path):
    ns = dict(environ={}, Path=Path)
    exec(START.split("def _start():")[0], ns)
    monkeypatch.setattr(Path, "home", lambda: tmp_path.resolve())
    (tmp_path / "keys").mkdir()
    first = tmp_path / "keys" / "stratbox.env"
    first.write_text("OTHER=value\n")
    first.chmod(0o600)
    second = tmp_path / "stratbox.env"
    second.write_text('GITLAB_PAT_TOKEN="sample"\n')
    second.chmod(0o600)
    assert ns["_personal_token"]() == "sample"


def test_protected_git_group_and_pins(monkeypatch, tmp_path):
    ns = _session()
    ns["environ"].clear()
    exec(START.split("def _start():")[0], ns)
    config = tmp_path / "source.env"
    ns["environ"]["STRATBOX_SETTINGS_FILE"] = str(config)
    config.write_text(f"STRATBOX_GIT_CORE={CORE}\nSTRATBOX_GIT_HOST={HOST}\n")
    config.chmod(0o600)
    assert ns["_source_settings"]() == {"core": (CORE, ""), "host": (HOST, "")}
    ns["environ"]["STRATBOX_GIT_CORE"] = CORE
    with pytest.raises(RuntimeError):
        ns["_source_settings"]()
    del ns["environ"]["STRATBOX_GIT_CORE"]
    config.write_text(config.read_text() + "STRATBOX_GIT_CORE_COMMIT=" + "a" * 40 + "\n")
    with pytest.raises(RuntimeError):
        ns["_source_settings"]()
    config.write_text(config.read_text() + "STRATBOX_GIT_HOST_COMMIT=" + "d" * 40 + "\n")
    calls, _ = _transport(ns)
    with pytest.raises(RuntimeError):
        ns["_git_sources"](ns["_source_settings"]())
    assert all(call[0] == "ls-remote" for call in calls)
    config.chmod(0o644)
    with pytest.raises(RuntimeError):
        ns["_source_settings"]()
