"""Qualified finite material routes from explicit acquisition or inspection evidence."""
from dataclasses import dataclass
from types import MappingProxyType
from stratbox.shared.errors.failures import ExecutionFailure
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.materials.carriers import ImmutableMaterialRef
from stratbox.shared.data.materials.inspection import MaterialInspection
from stratbox.shared.data.publications import PublicationAsset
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
        locator, delivery = _acquisition_locator(selected)
        if type(locator) is not str or not locator:
            raise ExecutionFailure("acquisition.unsupported_locator")
        if delivery in {"filestore", "file", "local"}:
            key = "file"
        elif locator.startswith("https://"):
            key = "http"
        elif "://" not in locator or locator.startswith("file://"):
            key = "file"
        else:
            raise ExecutionFailure("acquisition.unsupported_locator")
        return DispatchSelection(key, selected, "acquisition.unsupported_delivery")
    if type(selected) is not MaterialInspection or not isinstance(selected.format, str):
        raise ExecutionFailure("format.inspection_required")
    if selected.material_identity != physical_material(forwarded).identity:
        raise ExecutionFailure("format.inspection_identity_mismatch")
    return DispatchSelection(str.__str__(selected.format), forwarded, "format.unsupported")


def _acquisition_locator(value):
    kind = type(value)
    if kind is PublicationAsset:
        delivery = value.metadata.get("delivery")
        return value.locator, delivery if type(delivery) is str else None
    if kind is RequestSpec:
        delivery = value.metadata.get("delivery")
        return value.url, delivery if type(delivery) is str else None
    if kind is ImmutableMaterialRef:
        return value.location, "filestore"
    if kind in {dict, MappingProxyType}:
        return value.get("locator", value.get("url")), None
    return value, None
