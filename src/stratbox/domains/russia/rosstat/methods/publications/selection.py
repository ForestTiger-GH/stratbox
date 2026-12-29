"""rosstat / methods / publications / selection."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError
from dataclasses import replace
from stratbox.shared.data.publications import PublicationListing
from stratbox.domains.russia.rosstat.common.publication_settings import PublicationRules


def select(inputs, settings: PublicationRules, context):
    listing = inputs["listing"]
    if not isinstance(listing, PublicationListing) or listing.domain_id != "rosstat":
        raise StratboxTypeError("rosstat.publication_listing_required")
    from stratbox.shared.data.selection import IssueQuery, issue_query, select_publication_assets
    keys = set(IssueQuery.__dataclass_fields__) | {"source_id", "asset_id", "issue_id", "issue", "as_of", "periods", "format", "locator", "url"}
    query = issue_query(inputs.get("query", {key: value for key, value in context.parameters.items() if key in keys}))
    if query.mode == "latest" and query.date_axis == "issue_id":
        query = replace(query, date_axis="issue_order")
    selection, report = select_publication_assets(listing, query, source_ids=(settings.source_id,))
    return {"selection": selection, "report": report}
