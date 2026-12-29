"""rosstat / methods / publications / requests."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from pathlib import PurePosixPath
from urllib.parse import urlsplit
from stratbox.shared.data.publications import AssetSelection, PublicationAsset
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.domains.russia.rosstat.common.publication_rules import parse_issue
from stratbox.domains.russia.rosstat.common.publication_settings import PublicationRules
from stratbox.domains.russia.rosstat.methods.publications.discovery import _file_url
from stratbox.domains.russia.rosstat.methods.publications.discovery import _official


def request(inputs, settings: PublicationRules, context):
    locator = inputs.get("locator")
    selection = inputs.get("selection")
    if selection is not None:
        if not isinstance(selection, AssetSelection) or not selection.assessment.complete or len(selection.entries) != 1:
            raise StratboxValueError("rosstat.request_single_qualified_asset_required")
        if locator is not None and locator != selection.entries[0]:
            raise StratboxValueError("rosstat.asset_identity_conflict")
        locator = selection.entries[0]
    query = inputs.get("query")
    parameters = dict(context.parameters)
    if isinstance(query, dict) or hasattr(query, "items"):
        parameters.update(query)
    role = parameters.get("role", "asset" if isinstance(locator, PublicationAsset) else "index")
    if role not in {"index", "asset"}:
        raise StratboxValueError("rosstat.request_role_invalid")
    if role == "index" and isinstance(locator, PublicationAsset):
        raise StratboxValueError("rosstat.index_asset_conflict")
    if role == "asset" and not isinstance(locator, PublicationAsset):
        raise StratboxValueError("rosstat.request_asset_required")
    if isinstance(locator, PublicationAsset):
        if locator.source_id != settings.source_id or locator.format not in settings.formats:
            raise StratboxValueError("rosstat.asset_source_conflict")
        name = PurePosixPath(urlsplit(locator.locator).path).name
        parsed_issue, _, conflicts = parse_issue(settings.issue_rule, name, str(locator.metadata.get("label", "")))
        parsed_asset, _, _ = settings.issue_rule.asset_id(str(locator.metadata.get("label", "")), name)
        if conflicts or parsed_issue != locator.issue_id or parsed_asset != locator.asset_id:
            raise StratboxValueError("rosstat.asset_identity_conflict")
        url, issue, asset = locator.locator, locator.issue_id, locator.asset_id
        format = locator.format
    else:
        url = locator if isinstance(locator, str) else settings.landing_url
        issue, asset = "", "index"
        format = "html"
    if not _official(url) or (asset != "index" and not _file_url(url)):
        raise StratboxValueError("rosstat.official_url_required")
    return {"request": RequestSpec(url, max_bytes=int(context.parameters.get("max_bytes", 100 * 1024 * 1024)),
        source_id=settings.source_id if role == "asset" else settings.source_id + ".index",
        metadata={"issue_id": issue, "asset_id": asset, "format": format, "role": role})}
