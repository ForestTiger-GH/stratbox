"""Role declarations returned by the optional runtime factory."""
from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import TYPE_CHECKING, Callable

if TYPE_CHECKING:
    from stratbox.core.runtime.capabilities import SelectedProvider
    from stratbox.core.runtime.resolution import ProviderScope


class _Absent(Enum):
    VALUE = 'absent'


ABSENT = _Absent.VALUE


@dataclass(frozen=True, slots=True)
class LazyProvider:
    """Open one adapter or binding on demand. The receiving scope owns it."""

    factory: Callable[[], object] = field(repr=False)


@dataclass(frozen=True, slots=True)
class BorrowedRole:
    """A child resolves a particular role under its owner's policy."""

    role: str
    owner: ProviderScope = field(repr=False)
    transform: Callable[[SelectedProvider], object] | None = field(default=None, repr=False)


@dataclass(frozen=True, slots=True, repr=False)
class Providers:
    """Independent role offers.

    Omission permits a policy-approved default. None disables a role. A
    bundle-wide closer, when supplied, owns both eager and lazy handles.
    Otherwise the scope closes each unique handle returned by this bundle.
    """

    filestore: object = ABSENT
    http: object = ABSENT
    secrets: object = ABSENT
    excel_styles: object = ABSENT
    close: Callable[[], None] | None = None
