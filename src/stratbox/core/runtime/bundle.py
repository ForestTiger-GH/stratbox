"""Neutral configured provider bundle; no discovery or concrete factories."""
from __future__ import annotations
from dataclasses import dataclass
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from stratbox.core.storage.filestore import FileStore
    from stratbox.core.network.contracts import HttpTransport
    from stratbox.core.runtime.secrets import SecretProvider
    from stratbox.core.rendering.excel.registry import ExcelStylesRegistry

@dataclass(frozen=True, slots=True)
class Providers:
    filestore: FileStore
    http: HttpTransport
    secrets: SecretProvider
    excel_styles: Callable[[], ExcelStylesRegistry] | None = None
    close: Callable[[], None] | None = None

