"""fns / methods / publications / requests."""
from stratbox.shared.errors import StratboxValueError
from urllib.parse import urlsplit
from stratbox.shared.data.publications import AssetSelection, PublicationAsset
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.domains.russia.fns.common.access import ACCESS
from stratbox.domains.russia.fns.common.dates import parse_day


def _query(inputs, context):
    parameters = dict(getattr(context, "parameters", {}) or {})
    query = inputs.get("query", inputs.get("locator", {}))
    if isinstance(query, dict) or hasattr(query, "items"):
        parameters.update(query)
    elif query is not None:
        from stratbox.shared.data.selection import IssueQuery
        if isinstance(query, IssueQuery):
            if len(query.issues) == 1:
                parameters["issue_id"] = query.issues[0]
            elif query.issues and parameters.get("role") != "index":
                raise StratboxValueError("fns.request.single_issue_required")
    return parameters


def prepare_request(inputs, settings, context):
    query = _query(inputs, context)
    selection = inputs.get("selection")
    locator = inputs.get("locator")
    claimed = tuple(query[key] for key in ("issue_id", "as_of", "date") if query.get(key))
    if isinstance(locator, PublicationAsset):
        if locator.source_id != settings.source_id:
            raise StratboxValueError("fns.request.source_mismatch")
        query.update(url=locator.locator, issue_id=locator.issue_id)
    if isinstance(selection, AssetSelection):
        if len(selection.entries) != 1:
            raise StratboxValueError("fns.request.single_asset_required")
        asset = selection.entries[0]
        if asset.source_id != settings.source_id:
            raise StratboxValueError("fns.request.source_mismatch")
        query.update(url=asset.locator, issue_id=asset.issue_id)
    if isinstance(locator, PublicationAsset):
        claimed += (locator.issue_id,)
    if isinstance(selection, AssetSelection):
        claimed += (selection.entries[0].issue_id,)
    reference = query.get("as_of", query.get("issue_id", query.get("date")))
    role = query.get("role", "asset" if reference is not None or selection or isinstance(locator, PublicationAsset) else "index")
    if role not in {"index", "asset"}:
        raise StratboxValueError("fns.request.role_invalid")
    if role == "index":
        if isinstance(locator, PublicationAsset) or selection is not None:
            raise StratboxValueError("fns.request.index_asset_conflict")
        url = query.get("url", settings.index_url)
        parts = urlsplit(url)
        if (parts.scheme != "https" or parts.hostname not in ACCESS.hosts
                or parts.username or parts.password or parts.fragment or parts.port not in {None, 443}):
            raise StratboxValueError("fns.request.host_invalid")
        return {"request": RequestSpec(url, max_bytes=ACCESS.max_index_bytes,
            source_id=settings.source_id + ".index")}
    day = parse_day(reference)
    if not settings.accepts(day) or any(parse_day(value) != day for value in claimed):
        raise StratboxValueError("fns.request.date_invalid")
    url = settings.data_url or query.get("url")
    if not isinstance(url, str) or settings.method == "POST" and query.get("url", url) != url:
        raise StratboxValueError("fns.request.asset_url_required")
    parts = urlsplit(url)
    if (parts.scheme != "https" or parts.hostname not in ACCESS.hosts
            or parts.username or parts.password or parts.fragment or parts.port not in {None, 443}):
        raise StratboxValueError("fns.request.asset_url_required")
    form = {"statDate": day.strftime("%d.%m.%Y")} if settings.method == "POST" else None
    return {"request": RequestSpec(url, settings.method,
        headers={"accept": "application/json"} if form else {}, form=form,
        source_id=settings.source_id, max_bytes=settings.max_bytes,
        read_only=True, metadata={"issue_id": day.isoformat(), "as_of": day.isoformat(),
            "asset_id": "statistics" if form else "main"})}
