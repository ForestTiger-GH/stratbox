"""Select portable packages from one trusted source workspace without installation."""
from __future__ import annotations

from hashlib import sha256
from importlib import import_module
from importlib.util import spec_from_file_location
from pathlib import Path
import re
import sys
from threading import RLock

import stratbox
from stratbox.extensions import bind_source_factory

_PACKAGE = re.compile(r"stratbox_[a-z][a-z0-9_]*", re.ASCII)
_REPOSITORY = re.compile(r"stratbox-[a-z][a-z0-9-]*", re.ASCII)
_MARKER = "_stratbox_runtime.py"
_LOCK = RLock()
_BOUND = None


def _packages(project):
    """Match only conventional names at fixed depths. Do not execute candidates."""
    src = project / "src"
    found = {}

    def add(directory):
        if directory.is_symlink() or directory.resolve() != directory:
            raise RuntimeError("Вместо ссылки нужна собственная папка пакета.")
        entry = directory / "__init__.py"
        if not directory.is_dir() or not entry.is_file() or entry.is_symlink():
            raise RuntimeError("В папке пакета отсутствует обычный __init__.py.")
        if directory.name in found:
            raise RuntimeError("Найдены две копии одного пакета. Оставьте одну и перезапустите сессию.")
        found[directory.name] = directory

    for directory in sorted(src.iterdir()):
        if _PACKAGE.fullmatch(directory.name):
            add(directory)
    checkout = project
    if (project.parent.name == "stratbox" and (project.parent / ".git").is_dir()
            and not (project / ".git").exists()):
        checkout = project.parent
    for base in (checkout.parent, src):
        for repo in sorted(base.iterdir()):
            if repo in (project, checkout) or not _REPOSITORY.fullmatch(repo.name):
                continue
            stems = {repo.name, repo.name.removesuffix("-main"), repo.name.removesuffix("-master")}
            for stem in sorted(stems):
                name = stem.replace("-", "_")
                if not _PACKAGE.fullmatch(name):
                    continue
                roots = [repo]
                if not (repo / "src" / name).exists() and not repo.is_symlink() and (repo / ".git").is_dir():
                    roots.extend(p for p in repo.iterdir()
                                 if p.name != ".git" and not p.is_symlink() and p.is_dir())
                for root in roots:
                    package = root / "src" / name
                    if package.exists() or package.is_symlink():
                        add(package)
    return found


def host_package(project):
    """Return the sole marked package without importing any candidate."""
    hosts = [p for p in _packages(project).values() if (p / _MARKER).is_file()]
    if len(hosts) != 1 or (hosts[0] / _MARKER).is_symlink():
        raise RuntimeError("Требуется ровно одно расширение среды с обычной точкой входа.")
    return hosts[0]


def _digest(package):
    """Hash only the portable package. Ignore repository metadata and bytecode."""
    h = sha256()
    for path in sorted(package.rglob("*")):
        relative = path.relative_to(package)
        if path.is_symlink():
            raise RuntimeError("Ссылки внутри пакета не поддерживаются.")
        if "__pycache__" in relative.parts or path.suffix in (".pyc", ".pyo"):
            continue
        if not path.is_dir():
            if not path.is_file():
                raise RuntimeError("В пакете найден неподдерживаемый тип файла.")
            h.update(relative.as_posix().encode() + b"\0")
            with path.open("rb") as stream:
                content = sha256()
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    content.update(block)
            h.update(content.digest())
    return h.digest()


class _WorkspaceImports:
    """Expose exactly the selected packages without adding source roots to sys.path."""

    def __init__(self, packages):
        self.packages = dict(packages)

    def find_spec(self, fullname, path=None, target=None):
        directory = self.packages.get(fullname)
        if directory is None or path is not None:
            return None
        entry = directory / "__init__.py"
        if not entry.is_file() or entry.resolve() != entry:
            raise ImportError("Изменился путь пакета. Перезапустите сессию.")
        return spec_from_file_location(fullname, entry, submodule_search_locations=[str(directory)])


def _check_loaded(packages):
    for key, module in tuple(sys.modules.items()):
        name = key.partition(".")[0]
        if name not in packages:
            continue
        root = packages[name]
        file = getattr(module, "__file__", None)
        paths = tuple(getattr(module, "__path__", ()))
        if (not file and not paths or file and not Path(file).resolve().is_relative_to(root)
                or any(not Path(p).resolve().is_relative_to(root) for p in paths)
                or key == name and (not file or Path(file).resolve() != root / "__init__.py"
                                    or tuple(map(Path, paths)) != (root,))):
            raise RuntimeError("В памяти другая копия пакета. Перезапустите эту сессию.")


def activate_sources(*, require_host=False):
    """Opt into the trusted checkout. Supplemental packages remain lazy.

    A single marked package can supply the session host. Plain packages may
    coexist with it. Never call this for a hosted public notebook.
    """
    global _BOUND
    with _LOCK:
        project = Path(stratbox.__file__).resolve().parents[2]
        if (Path(stratbox.__file__).resolve() != project / "src/stratbox/__init__.py"
                or not (project / "pyproject.toml").is_file()):
            raise RuntimeError("Требуется исходное дерево Stratbox.")
        packages = _packages(project)
        hosts = [name for name, path in packages.items() if (path / _MARKER).is_file()]
        if len(hosts) > 1:
            raise RuntimeError("Найдено несколько расширений среды. Выберите одно.")
        if require_host and not hosts:
            raise RuntimeError("Расширение среды не найдено. Проверьте соседний проект или пакет в src.")
        identity = tuple((name, path, _digest(path)) for name, path in sorted(packages.items()))
        if _BOUND is not None and _BOUND[0] != identity:
            raise RuntimeError("Набор исходников изменился. Перезапустите эту сессию.")
        _check_loaded(packages)
        value = origin = None
        if hosts:
            module = hosts[0] + "._stratbox_runtime"
            value = module + ":create_providers"
            origin = packages[hosts[0]] / _MARKER
        if _BOUND is None:
            finder = _WorkspaceImports(packages)
            sys.meta_path.insert(0, finder)
            try:
                bind_source_factory(value, origin)
            except BaseException:
                sys.meta_path.remove(finder)
                raise
            _BOUND = identity, finder
        elif _BOUND[1] not in sys.meta_path:
            raise RuntimeError("Изменился загрузчик исходников. Перезапустите сессию.")
        if hosts:
            adapter = import_module(module)
            if (Path(adapter.__file__).resolve() != origin
                    or not callable(getattr(adapter, "create_providers", None))
                    or not callable(getattr(adapter, "activate", None))):
                raise RuntimeError("Проверьте интерфейс расширения среды.")
            adapter.activate()
        return tuple(sorted(packages))
