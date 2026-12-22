"""Bind the active Python session to a single approved source tree and host."""
from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path
import re
import subprocess
import sys

import stratbox
from stratbox.extensions import bind_source_factory, discover_provider_factory, require_interface
from stratbox.sdk import notebook
from stratbox.sdk.source_layout import activate_sources, host_package


_MISMATCH = "Исходники отличаются от выбранной версии. Перезапустите ядро и выполните всё."
_COMMIT = re.compile(r"[a-f0-9]{40}(?:[a-f0-9]{24})?")


def _git(root, *args):
    """Read only local checkout state, independent of the notebook's Git context."""
    env = {k: v for k, v in os.environ.items() if k.upper() in {"PATH", "HOME", "SYSTEMROOT", "TMPDIR", "TMP", "TEMP"}}
    env.update(GIT_OPTIONAL_LOCKS="0", GIT_TERMINAL_PROMPT="0", GIT_ALLOW_PROTOCOL="",
               GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1", GIT_NO_LAZY_FETCH="1",
               GIT_NO_REPLACE_OBJECTS="1")
    try:
        return subprocess.run(
            ["git", "--literal-pathspecs", "-C", str(root), "-c", "core.fsmonitor=false", *args],
            env=env, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL, timeout=15, check=True,
        ).stdout
    except (OSError, subprocess.SubprocessError):
        raise RuntimeError("Не удалось проверить локальную копию Git. Выполните блокнот заново.") from None


def _checkout(directory):
    # A single enclosing folder from an archive is allowed.
    for root in (directory, directory.parent):
        metadata = root / ".git"
        if metadata.is_symlink() or metadata.is_file():
            raise RuntimeError(_MISMATCH)
        if metadata.is_dir():
            return root
    raise RuntimeError(_MISMATCH)


def _verify(root, commit, files, directories):
    lines = _git(root, "rev-parse", "--show-toplevel", "HEAD^{commit}").splitlines()
    if (len(lines) != 2 or Path(os.fsdecode(lines[0])) != root or lines[1] != commit.encode()
            or any(not p.is_file() or p.resolve() != p for p in files)):
        raise RuntimeError(_MISMATCH)
    _git(root, "ls-files", "--error-unmatch", "--", *(p.relative_to(root).as_posix() for p in files))
    # Imports can create ordinary bytecode. Any other new or modified source
    # (including ignored modules) invalidates the revision displayed to users.
    paths = [p.relative_to(root).as_posix() for p in directories]
    status = _git(root, "status", "--porcelain=v1", "-z", "--ignored", "--untracked-files=all", "--", *paths)
    for record in status.split(b"\0"):
        if record and not (record.startswith((b"?? ", b"!! ")) and b"/__pycache__/" in record):
            raise RuntimeError(_MISMATCH)


@dataclass(frozen=True)
class _Sources:
    project: Path
    package: Path
    core: str
    host: str | None

    @property
    def commits(self):
        return {"core": self.core, **({"host": self.host} if self.host else {})}

    @property
    def marker(self):
        return self.package / "_stratbox_runtime.py"

    def verify(self):
        root = _checkout(self.project)
        core = self.project / "src/stratbox"
        metadata = self.project / "pyproject.toml"
        if (Path(stratbox.__file__).resolve() != core / "__init__.py"
                or host_package(self.project) != self.package):
            raise RuntimeError(_MISMATCH)
        files = [metadata, core / "__init__.py"]
        paths = [metadata, core]
        host_files = [self.package / "__init__.py", self.marker]
        if self.host is None:
            if not self.package.is_relative_to(self.project / "src"):
                raise RuntimeError(_MISMATCH)
            files.extend(host_files)
            paths.append(self.package)
        else:
            other = _checkout(self.package.parents[1])
            if other == root or other.parent != root.parent:
                raise RuntimeError(_MISMATCH)
            _verify(other, self.host, host_files, [self.package])
        _verify(root, self.core, files, paths)

    def verify_binding(self):
        descriptor = discover_provider_factory()
        module = self.package.name + "._stratbox_runtime"
        loaded = getattr(sys.modules.get(module), "__file__", None)
        if (descriptor is None or descriptor.installed or descriptor.origin != str(self.marker)
                or descriptor.value != module + ":create_providers"
                or not loaded or Path(loaded).resolve() != self.marker):
            raise RuntimeError(_MISMATCH)


def _sources(project, hosted, commits):
    if commits is None:
        return None
    if (hosted or type(commits) is not dict or set(commits) not in ({"core"}, {"core", "host"})
            or any(type(value) is not str or not _COMMIT.fullmatch(value) for value in commits.values())):
        raise RuntimeError("Проверьте выбранные версии исходников.")
    sources = _Sources(project, host_package(project), commits["core"], commits.get("host"))
    sources.verify()
    return sources


def open_source(state, *, interface, project, hosted, task, revision, source_commits=None, settings_binding=None):
    """Use one source, without mixing package metadata from other installations."""
    require_interface(interface, ("notebook", "http", "directory", "history", "binding", "notebook_home"))
    if Path(stratbox.__file__).resolve() != project / "src/stratbox/__init__.py":
        raise RuntimeError("Проверьте путь к исходникам Stratbox.")
    if os.environ.get("STRATBOX_MANAGED_FORMAT") and not os.environ.get("STRATBOX_APPROVED_BUILD"):
        raise RuntimeError("Не удалось подтвердить разрешённую сборку рабочей среды.")
    from stratbox.shared.build import implementation_identity
    approved = os.environ.get("STRATBOX_APPROVED_BUILD")
    if approved and implementation_identity() != approved:
        raise RuntimeError("Сборка отличается от закреплённой владельцем среды.")
    sources = _sources(project, hosted, source_commits)
    local = os.environ.get("STRATBOX_LAUNCH") == "local"
    if hosted and local or local and source_commits is not None:
        raise RuntimeError("binding.conflicting_authorities")
    state["REQUIRE_SHARED"] = not (hosted or local)
    if hosted or local:
        from stratbox.sdk import notebook_client
        if notebook_client._LOCATION_RESOLVER is not None:
            raise RuntimeError("binding.conflicting_authorities")
        from stratbox.sdk.binding import bind_local
        path = "/content" if hosted else os.environ.get("STRATBOX_DATA_ROOT", "")
        bound = bind_local(path)
        bind_source_factory(None, None)
        state.update(DATA_ROOT=bound.path, HOST_DIRECTORY=True, PROVIDER_DISCOVERY=False,
                     PROVIDERS=None, RAISE_ON_FAILURE=True)
    else:
        state.update(HTTP_POLICY="routed_only", PROVIDER_DISCOVERY=True, PROVIDERS=None, DATA_ROOT=None,
                     RAISE_ON_FAILURE=True)
        from stratbox.sdk.launch_settings import bind_settings
        if settings_binding is not None:
            bind_settings(settings_binding)
        activate_sources(require_host=True)
        if "STARTUP" in state:
            state["STARTUP"]["Расширение"] = "подключено"
            state["STARTUP"]["Этап"] = "Пространство данных"
    if sources is not None:
        from stratbox.sdk.notebook_client import NotebookClient
        sources.verify_binding()
        return NotebookClient(state, task=task, interface=1, revision=revision, _sources=sources)
    client = notebook.open_client(state, task=task, interface=1, revision=revision)
    from stratbox.sdk.source_layout import _digest
    roots = (project / "src/stratbox",) if hosted or local else (project / "src/stratbox", host_package(project))
    def signature():
        return (tuple(_digest(p) for p in roots), (project / "pyproject.toml").read_bytes())
    original = signature()

    def recheck():
        if signature() != original or (not (hosted or local) and host_package(project) != roots[-1]):
            raise RuntimeError(_MISMATCH)

    client._source_guard = recheck
    return client
