"""Methods publications selection."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.publications import PublicationListing
from stratbox.domains.russia.cbr.methods.publications._shared import _parameters


def select(inputs, settings, context):
    listing = inputs["listing"]
    if not isinstance(listing, PublicationListing) or listing.domain_id != "cbr":
        raise StratboxValueError("cbr.publication_listing_required")
    from stratbox.shared.data.selection import IssueQuery, select_publication_assets
    keys = set(IssueQuery.__dataclass_fields__) | {"source_id", "asset_id", "issue_id", "issue", "as_of", "periods", "format", "locator", "url"}
    query = inputs.get("query", {key: value for key, value in _parameters(context).items() if key in keys})
    if settings.kind == "forms_index" and not query:
        raise StratboxValueError("cbr.explicit_form_selection_required")
    from stratbox.domains.russia.cbr.common.lifecycle import consume_calendar_selection
    consume_calendar_selection(query, settings, context)
    selection, report = select_publication_assets(listing, query, source_ids=(settings.series_id,))
    return {"selection": selection, "report": report}
