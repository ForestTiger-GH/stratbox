"""Methods publications requests."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from collections.abc import Mapping
import re
from stratbox.shared.data.publications import AssetSelection, PublicationAsset
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.domains.russia.cbr.common.access import CBR_ACCESS
from stratbox.domains.russia.cbr.methods.publications._shared import _allowed, _asset_matches, _date, _parameters


def _query(inputs, context):
    parameters = dict(_parameters(context))
    query = inputs.get("query")
    if isinstance(query, Mapping):
        parameters.update(query)
    elif query is not None:
        from stratbox.shared.data.selection import IssueQuery
        if not isinstance(query, IssueQuery):
            raise StratboxValueError("cbr.publication_query_invalid")
        if len(query.issues) == 1:
            parameters["issue_id"] = query.issues[0]
        if query.formats:
            parameters["format"] = query.formats[0]
    return parameters


def prepare_request(inputs, settings, context):
    locator = inputs.get("locator")
    query = _query(inputs, context)
    role = query.get("role", "asset" if locator is not None or inputs.get("selection") is not None
        or query.get("issue_id") or settings.kind in {"fixed", "page"} else "index")
    if role not in {"index", "asset"}:
        raise StratboxValueError("cbr.request_role_invalid")
    if role == "index":
        if isinstance(locator, PublicationAsset):
            raise StratboxValueError("cbr.index_asset_conflict")
        return {"request": RequestSpec(_allowed(settings.locator), max_bytes=CBR_ACCESS.max_response_bytes,
            timeout=CBR_ACCESS.deadline_seconds, source_id=settings.series_id + ".index",
            headers={"accept": "text/html,application/octet-stream,*/*"},
            metadata={"asset_id": "index", "role": "index"})}
    selection = inputs.get("selection")
    if selection is not None:
        if (not isinstance(selection, AssetSelection) or not selection.assessment.complete
                or len(selection.entries) != 1):
            raise StratboxValueError("cbr.request_single_qualified_asset_required")
        if locator is not None and locator != selection.entries[0]:
            raise StratboxValueError("cbr.request_asset_mismatch")
        locator = selection.entries[0]
    if "locator" in inputs and (locator is None or isinstance(locator, str) and not locator.strip()):
        raise StratboxValueError("cbr.source_url_invalid")
    if isinstance(locator, PublicationAsset):
        if (not _asset_matches(locator, settings) or locator.format not in settings.formats
                or query.get("issue_id") is not None and str(query["issue_id"]) != locator.issue_id):
            raise StratboxValueError("cbr.request_asset_mismatch")
    url = locator.locator if isinstance(locator, PublicationAsset) else locator or settings.locator
    if settings.family_id == "cbr.reporting_forms" and query.get("issue_id") and locator is None:
        issued = _date(query["issue_id"])
        if issued is None:
            raise StratboxValueError("cbr.issue_date_invalid")
        if settings.kind == "forms_index":
            code = str(query.get("form_code", ""))
            if not re.fullmatch(r"\d{3}", code):
                raise StratboxValueError("cbr.explicit_form_code_required")
        else:
            code = settings.series_id.rsplit(".f", 1)[1]
        fmt = query.get("format", "rar")
        if fmt not in settings.formats:
            raise StratboxValueError("cbr.source_format_unavailable")
        url = f"https://www.cbr.ru/vfs/credit/forms/{code}-{issued.replace('-', '')}.{fmt}"
    request = RequestSpec(_allowed(str(url)), max_bytes=CBR_ACCESS.max_response_bytes,
        timeout=CBR_ACCESS.deadline_seconds, source_id=locator.source_id if isinstance(locator, PublicationAsset) else settings.series_id,
        headers={"accept": "application/octet-stream,text/html,*/*"}, metadata={
            "issue_id": locator.issue_id if isinstance(locator, PublicationAsset) else str(query.get("issue_id", "")),
            "asset_id": locator.asset_id if isinstance(locator, PublicationAsset) else (
                "form-0409" + code if settings.kind == "forms_index" and query.get("issue_id") else "main"),
            "role": "asset", "discovery": "observed_index" if isinstance(locator, PublicationAsset)
                and locator.metadata.get("discovery") == "observed_index" else "explicit_locator"})
    return {"request": request}
