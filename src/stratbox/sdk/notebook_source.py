"""Bind the active Python session to a single approved source tree and host."""
from __future__ import annotations

from hashlib import sha256
from importlib import import_module
from pathlib import Path
import os
import re
import sys
import tomllib

import stratbox
from stratbox.extensions import bind_source_factory, require_interface
from stratbox.sdk import notebook

_BOUND = None


def _digest(root):
    h = sha256()
    for path in [root / "pyproject.toml", *sorted((root / "src").rglob("*"))]:
        if "__pycache__" in path.parts:
            continue
        if path.is_symlink():
            raise RuntimeError("В исходниках обнаружена ссылка. Проверьте распаковку.")
        if path.is_file() and path.suffix not in (".pyc", ".pyo"):
            h.update(path.relative_to(root).as_posix().encode() + b"\0")
            h.update(sha256(path.read_bytes()).digest())
    return h.digest()


def _bind(root):
    global _BOUND
    if root.resolve() != root:
        raise RuntimeError("Укажите распакованный каталог расширения без перенаправлений.")
    src = root / "src"
    project = root / "pyproject.toml"
    if not project.is_file() or not src.is_dir() or src.is_symlink():
        raise RuntimeError("Не найден проект extensions/default. Распакуйте расширение в папку StrategyBox.")
    cfg = tomllib.loads(project.read_text(encoding="utf-8-sig"))
    entries = cfg["project"].get("entry-points", {}).get("stratbox.runtime", {})
    value = entries.get("default", "")
    if set(entries) != {"default"} or not re.fullmatch(r"[a-zA-Z_]\w*(?:\.[a-zA-Z_]\w*)+:[a-zA-Z_]\w*", value):
        raise RuntimeError("Проверьте точку подключения расширения.")
    module = value.partition(":")[0]
    package = module.split(".")[0]
    origin = src.joinpath(*module.split(".")).with_suffix(".py")
    if (package in ("stratbox", "sys", "os") or not origin.is_file()
            or not (src / package / "__init__.py").is_file()):
        raise RuntimeError("Неполная поставка расширения.")
    identity = root, value, _digest(root)
    if _BOUND is not None and _BOUND != identity:
        raise RuntimeError("Расширение изменилось. Перезапустите эту сессию и выполните все ячейки.")
    for key, item in tuple(sys.modules.items()):
        if key == package or key.startswith(package + "."):
            file = getattr(item, "__file__", None)
            if _BOUND is None or not file or not Path(file).resolve().is_relative_to(src / package):
                raise RuntimeError("Загружено другое расширение. Перезапустите эту сессию.")
    if str(src) not in sys.path:
        sys.path.insert(0, str(src))
    bind_source_factory(value, origin)
    adapter = import_module(module)
    if Path(adapter.__file__).resolve() != origin:
        raise RuntimeError("Источник расширения изменился.")
    _BOUND = identity
    adapter.activate()


def open_source(state, *, project, hosted, task, revision):
    """Use one source, without mixing package metadata from other installations."""
    require_interface(1, ("notebook", "http", "directory", "history"))
    if Path(stratbox.__file__).resolve() != project / "src/stratbox/__init__.py":
        raise RuntimeError("Проверьте путь к исходникам Stratbox.")
    if os.environ.get("STRATBOX_MANAGED_FORMAT") and not os.environ.get("STRATBOX_APPROVED_BUILD"):
        raise RuntimeError("Не удалось подтвердить разрешённую сборку рабочей среды.")
    from stratbox.shared.build import implementation_identity
    approved = os.environ.get("STRATBOX_APPROVED_BUILD")
    if approved and implementation_identity() != approved:
        raise RuntimeError("Сборка отличается от закреплённой владельцем среды.")
    state["REQUIRE_SHARED"] = not hosted
    if hosted:
        if state.get("SHARED_DIRECTORY"):
            raise RuntimeError("Внешняя сессия не принимает адрес общего ресурса.")
        bind_source_factory(None, None)
        state.update(PROVIDER_DISCOVERY=False, PROVIDERS=None)
    else:
        address = state.get("SHARED_DIRECTORY")
        if not isinstance(address, str) or not address.strip():
            raise RuntimeError("Укажите SHARED_DIRECTORY в первой ячейке и выполните всё.")
        state.update(HTTP_POLICY="routed_only", PROVIDER_DISCOVERY=True, PROVIDERS=None, DATA_ROOT=None)
        _bind(project.parent / "extensions" / "default")
    return notebook.open_client(state, task=task, interface=1, revision=revision)
