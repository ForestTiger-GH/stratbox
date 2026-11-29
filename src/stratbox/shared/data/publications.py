"""Publications semantic contracts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.immutable import immutable




@dataclass(frozen=True)
class PublicationAsset:
    __semantic_type_id__ = 'data.publication_asset'
    source_id: str
    issue_id: str
    asset_id: str
    locator: str
    format: str
    metadata: Mapping[str, object] = field(default_factory=dict)

    def __post_init__(self):
        object.__setattr__(self, "metadata", immutable(self.metadata))


@dataclass(frozen=True)
class PublicationListing:
    __semantic_type_id__ = 'data.publication_listing'
    domain_id: str
    entries: tuple[PublicationAsset, ...]
    assessment: Assessment = Assessment()
    lineage: tuple[object, ...] = ()


@dataclass(frozen=True)
class AssetSelection:
    __semantic_type_id__ = 'data.asset_selection'
    entries: tuple[PublicationAsset, ...]
    assessment: Assessment = Assessment()
