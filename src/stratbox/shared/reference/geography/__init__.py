"""Typed territory-name matching without source-specific statistical aggregation."""
from stratbox.shared.reference.geography.models import RegionNameContext, RegionNameMatch, RegionNameRule
from stratbox.shared.reference.geography.names import normalize_region_label
from stratbox.shared.reference.geography.resolver import RegionNameResolver
from stratbox.shared.reference.geography.territories import TerritoryUnit, TerritoryTransition, TerritoryDataset, territory_snapshot, territory_from_snapshot
from stratbox.shared.reference.geography.regional import (
    EDITION, ROWS, RegionalMatch, RegionalResolutionError, RegionalReview, RegionalRow,
    format_regions, order_regions, registry_bytes, registry_digest, replace_regions,
    resolve_region, resolve_regions, resolve_row, review_region_aliases,
)
