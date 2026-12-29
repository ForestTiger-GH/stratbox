"""frank rg / methods / publications / selection."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError
from dataclasses import replace
from stratbox.shared.data.publications import PublicationListing
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings


def select(inputs, settings: DeliverySettings, context):
    listing = inputs["listing"]
    if not isinstance(listing, PublicationListing) or listing.domain_id != "frank_rg":
        raise StratboxTypeError("frg.publication_listing_required")
    from stratbox.shared.data.selection import IssueQuery, issue_query, select_publication_assets
    keys = set(IssueQuery.__dataclass_fields__) | {"source_id", "asset_id", "issue_id", "issue", "as_of", "periods", "format", "locator", "url"}
    raw = inputs.get("query", {key: value for key, value in context.parameters.items() if key in keys})
    query = issue_query(raw)
    if not settings.source_id and not query.source_ids:
        raise StratboxValueError("frg.source_selection_required")
    if query.mode == "latest" and query.date_axis == "issue_id":
        query = replace(query, date_axis="issue_order")
    selection, report = select_publication_assets(listing, query,
        source_ids=(settings.source_id,) if settings.source_id else query.source_ids)
    return {"selection": selection, "report": report}
