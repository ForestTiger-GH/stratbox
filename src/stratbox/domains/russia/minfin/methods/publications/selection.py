"""minfin / methods / publications / selection."""
from stratbox.shared.errors import StratboxValueError
from stratbox.shared.data.publications import PublicationListing
from stratbox.domains.russia.minfin.methods.publications.requests import _parameters


def select(inputs, settings, context):
    listing = inputs["listing"]
    if not isinstance(listing, PublicationListing) or listing.domain_id != "minfin":
        raise StratboxValueError("minfin.publication_listing_required")
    from stratbox.shared.data.selection import IssueQuery, select_publication_assets
    keys = set(IssueQuery.__dataclass_fields__) | {"source_id", "asset_id", "issue_id", "issue", "as_of", "periods", "format", "locator", "url"}
    query = inputs.get("query", {key: value for key, value in _parameters(inputs, context).items() if key in keys})
    selection, report = select_publication_assets(listing, query, source_ids=(settings.source_id,))
    return {"selection": selection, "report": report}
