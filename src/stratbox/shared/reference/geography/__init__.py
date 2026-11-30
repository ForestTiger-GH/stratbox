"""Typed territory-name matching without source-specific statistical aggregation."""
from stratbox.shared.reference.geography.models import RegionNameContext, RegionNameMatch, RegionNameRule
from stratbox.shared.reference.geography.names import normalize_region_label
from stratbox.shared.reference.geography.resolver import RegionNameResolver
from stratbox.shared.reference.geography.territories import TerritoryUnit, TerritoryTransition, TerritoryDataset, territory_snapshot, territory_from_snapshot
