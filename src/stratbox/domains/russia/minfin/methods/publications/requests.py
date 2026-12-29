"""minfin / methods / publications / requests."""
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
from stratbox.shared.data.publications import AssetSelection, PublicationAsset
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.domains.russia.minfin.common.access import ACCESS, allowed_url


def _parameters(inputs, context):
    values = dict(getattr(context, "parameters", {}) or {})
    for name in ("locator", "query"):
        if isinstance(inputs.get(name), Mapping):
            values.update(inputs[name])
    return values


def prepare_request(inputs, settings, context):
    parameters = _parameters(inputs, context)
    selection = inputs.get("selection")
    locator = inputs.get("locator")
    role = parameters.get("role")
    if role is not None and role not in {"index", "asset"}:
        raise StratboxValueError("minfin.request.role_invalid")
    if role == "index" and (isinstance(locator, PublicationAsset) or selection is not None):
        raise StratboxValueError("minfin.request.index_asset_conflict")
    if isinstance(locator, PublicationAsset):
        if locator.source_id != settings.source_id:
            raise StratboxValueError("minfin.request.source_mismatch")
        url = locator.locator
        metadata = {**locator.metadata, "issue_id": locator.issue_id, "asset_id": locator.asset_id}
        is_asset = True
    elif isinstance(selection, AssetSelection):
        if len(selection.entries) != 1 or selection.entries[0].source_id != settings.source_id:
            raise StratboxValueError("minfin.request.single_matching_asset_required")
        asset = selection.entries[0]
        url, metadata = asset.locator, {**asset.metadata, "issue_id": asset.issue_id, "asset_id": asset.asset_id}
        is_asset = True
    else:
        url = parameters.get("url", settings.index_url)
        is_asset = role == "asset" or role != "index" and url != settings.index_url
        metadata = {key: parameters[key] for key in ("issue_id", "asset_id") if key in parameters}
    if not allowed_url(url, asset=is_asset):
        raise StratboxValueError("minfin.request.url_forbidden")
    return {"request": RequestSpec(url, "GET",
        headers={"accept": "application/octet-stream,*/*" if is_asset else "text/html,application/xhtml+xml"},
        source_id=settings.source_id if is_asset else settings.family_id + ".index",
        max_bytes=ACCESS.asset_bytes if is_asset else ACCESS.index_bytes, metadata=metadata)}
