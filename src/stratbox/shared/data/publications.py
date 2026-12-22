"""Publications semantic contracts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import date, datetime, timezone
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.materials.acquisition import RequestSpec
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class PublicationObservation:
    """One qualified listing observation, separate from release membership.

    Completeness is only meaningful within the source/window scope, proof and
    finite validity interval. Transport failure supplies no negative evidence.
    """
    __semantic_type_id__ = 'data.publication_observation'
    scope_identity: str
    source_ids: tuple[str, ...]
    observed_at: datetime
    proof_identity: str
    closed: bool = False
    access_state: str = 'observed'
    valid_until: datetime | None = None
    date_from: date | None = None
    date_to: date | None = None
    date_axis: str = 'issue_id'

    def __post_init__(self):
        if any(type(v) is not str or not v or len(v) > 4096 for v in (self.scope_identity, self.proof_identity)):
            raise StratboxValueError('publication.observation_identity_required')
        if (not isinstance(self.source_ids, tuple) or not self.source_ids or len(self.source_ids) > 10000
                or len(set(self.source_ids)) != len(self.source_ids)
                or any(type(v) is not str or not v for v in self.source_ids)
                or type(self.closed) is not bool or self.access_state not in {'observed', 'access_failed', 'conflicted'}):
            raise StratboxValueError('publication.observation_scope_invalid')
        for name in ('observed_at', 'valid_until'):
            value = getattr(self, name)
            if value is not None:
                if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
                    raise StratboxValueError('publication.aware_time_required')
                object.__setattr__(self, name, value.astimezone(timezone.utc))
        if self.observed_at is None or self.valid_until is not None and self.valid_until < self.observed_at:
            raise StratboxValueError('publication.observation_time_invalid')
        if (self.date_from is not None and type(self.date_from) is not date
                or self.date_to is not None and type(self.date_to) is not date
                or (self.date_from is None) != (self.date_to is None)
                or self.date_from is not None and self.date_from > self.date_to
                or self.date_axis not in {'issue_id', 'publication_date', 'reporting_date', 'measurement_date', 'issue_order'}
                or self.closed and self.access_state != 'observed'):
            raise StratboxValueError('publication.observation_scope_invalid')

    def closes(self, *, source_ids, evaluated_at, date_from=None, date_to=None, date_axis='issue_id'):
        if (not self.closed or self.access_state != 'observed' or not source_ids
                or not set(source_ids) <= set(self.source_ids) or not isinstance(evaluated_at, datetime)
                or evaluated_at.tzinfo is None or evaluated_at.utcoffset() is None
                or evaluated_at < self.observed_at or self.valid_until is None or evaluated_at > self.valid_until):
            return False
        if self.date_from is None:
            return True
        return (self.date_axis == date_axis and date_from is not None and date_to is not None
            and self.date_from <= date_from <= date_to <= self.date_to)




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
        if (any(type(v) is not str or not v or len(v) > 8192 for v in
                (self.source_id, self.asset_id, self.locator, self.format))
                or type(self.issue_id) is not str or len(self.issue_id) > 4096):
            raise StratboxValueError('publication.asset_identity_invalid')
        object.__setattr__(self, "metadata", immutable(self.metadata))


@dataclass(frozen=True)
class PublicationListing:
    __semantic_type_id__ = 'data.publication_listing'
    __semantic_schema__ = 3
    domain_id: str
    entries: tuple[PublicationAsset, ...]
    assessment: Assessment = Assessment()
    lineage: tuple[object, ...] = ()
    observation: PublicationObservation | None = None
    next_pages: tuple[RequestSpec, ...] = ()

    def __post_init__(self):
        if (type(self.domain_id) is not str or not self.domain_id or not isinstance(self.entries, tuple)
                or len(self.entries) > 100000 or any(not isinstance(v, PublicationAsset) for v in self.entries)
                or not isinstance(self.assessment, Assessment)
                or self.observation is not None and not isinstance(self.observation, PublicationObservation)):
            raise StratboxValueError('publication.listing_invalid')
        if (not isinstance(self.next_pages, tuple) or len(self.next_pages) > 10000
                or any(not isinstance(page, RequestSpec) or page.method != 'GET' or not page.read_only
                       for page in self.next_pages)):
            raise StratboxValueError('publication.listing_invalid')
        object.__setattr__(self, 'lineage', immutable(tuple(self.lineage)))
        if self.observation is not None and any(v.source_id not in self.observation.source_ids for v in self.entries):
            raise StratboxValueError('publication.observation_scope_invalid')


@dataclass(frozen=True)
class AssetSelection:
    __semantic_type_id__ = 'data.asset_selection'
    entries: tuple[PublicationAsset, ...]
    assessment: Assessment = Assessment()
