"""Bind the active Python session to a single approved source tree and host."""
from __future__ import annotations

from pathlib import Path
import os

import stratbox
from stratbox.extensions import bind_source_factory, require_interface
from stratbox.sdk import notebook
from stratbox.sdk.source_layout import activate_sources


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
        activate_sources(require_host=True)
    return notebook.open_client(state, task=task, interface=1, revision=revision)
