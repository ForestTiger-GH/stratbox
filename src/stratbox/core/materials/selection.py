"""Qualified finite material routes from explicit acquisition or inspection evidence."""
from collections.abc import Mapping
from dataclasses import dataclass
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.core.materials.access import physical_material


@dataclass(frozen=True, slots=True)
class DispatchSelection:
    __portable__ = False
    key: str
    value: object
    missing_code: str


def select_dispatch(selector_kind, selected, forwarded=None):
    """Select a declared graph alternative without discovering or executing work."""
    if selector_kind == "acquisition_kind":
        locator = selected.url if isinstance(selected, RequestSpec) else getattr(selected, "locator", selected)
        if isinstance(locator, Mapping):
            locator = locator.get("locator", locator.get("url"))
        delivery = getattr(selected, "metadata", {}).get("delivery")
        if delivery in {"filestore", "file", "local"}:
            key = "file"
        elif isinstance(locator, str) and locator.startswith("https://"):
            key = "http"
        elif isinstance(locator, str) and ("://" not in locator or locator.startswith("file://")):
            key = "file"
        else:
            raise ExecutionFailure("acquisition.unsupported_locator")
        return DispatchSelection(key, selected, "acquisition.unsupported_delivery")
    if not isinstance(selected, MaterialInspection):
        raise ExecutionFailure("format.inspection_required")
    if selected.material_identity != physical_material(forwarded).identity:
        raise ExecutionFailure("format.inspection_identity_mismatch")
    return DispatchSelection(selected.format, forwarded, "format.unsupported")
