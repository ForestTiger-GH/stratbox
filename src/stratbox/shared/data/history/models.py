"""History models semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError, StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import date, datetime, timezone
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.canonical import canonical_tree
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.datasets.models import SourceDataset
import json




def _tokens(values, message, *, limit=1000000, empty=False):
    values = tuple(values)
    if (len(values) > limit or len(values) != len(set(values))
            or any(not isinstance(value, str) or (not empty and not value) for value in values)):
        raise StratboxValueError(message)
    return values


def _bounded_size(value, limit, message):
    size = 0
    for chunk in json.JSONEncoder(ensure_ascii=False, sort_keys=True,
            separators=(",", ":")).iterencode(canonical_tree(value)):
        size += len(chunk.encode("utf-8"))
        if size > limit:
            raise StratboxValueError(message)
    return size


def dataset_content_identity(dataset):
    """Bind exact content, excluding native state and validation attachments."""
    if not isinstance(dataset, SourceDataset):
        raise StratboxTypeError("history.dataset_required")
    return fingerprint((dataset.source_id, dataset.issue_id, dataset.rows,
                        dataset.semantics, dataset.source_uses))


def history_value_identity(dataset):
    """Identify portable history meaning without optional parser acceleration.

    Execution may separately include native inputs in its exact work key. A
    history transformation consumes the explicit rows, evidence and scope.
    """
    return dataset.identity if dataset.native is None else fingerprint(replace(dataset, native=None))


@dataclass(frozen=True, slots=True)
class ValidationCertificate:
    __semantic_type_id__ = 'data.validation_certificate'
    dataset_identity: str
    rule_id: str
    method_identity: str
    build_identity: str
    source_id: str
    issue_id: str = ""
    material_identities: tuple[object, ...] = ()
    coordinates: tuple[str, ...] = ()
    assessment: Assessment = Assessment()
    evidence_reference: str | None = None
    row_identities: tuple[tuple[str, str], ...] = ()
    semantics_identity: str | None = None

    def __post_init__(self):
        for name in ("dataset_identity", "rule_id", "method_identity", "build_identity", "source_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or not value or len(value) > 4096:
                raise StratboxValueError("validation.certificate_binding_required")
        if not isinstance(self.assessment, Assessment):
            raise StratboxTypeError("validation.assessment_required")
        if self.semantics_identity is not None and (not isinstance(self.semantics_identity, str) or not self.semantics_identity):
            raise StratboxValueError("validation.semantic_binding_invalid")
        coordinates = _tokens(self.coordinates, "validation.certificate_coordinates_invalid")
        coordinate_set = set(coordinates)
        object.__setattr__(self, "coordinates", coordinates)
        object.__setattr__(self, "material_identities", immutable(tuple(self.material_identities)))
        identities = tuple(tuple(pair) for pair in self.row_identities)
        if (len(identities) > 1000000 or any(len(pair) != 2 or any(not isinstance(v, str) or not v for v in pair) for pair in identities)
                or any(coordinate not in coordinate_set for coordinate, _ in identities)):
            raise StratboxValueError("validation.certificate_rows_invalid")
        object.__setattr__(self, "row_identities", identities)

    @property
    def identity(self):
        return fingerprint(self)

    def binds(self, dataset):
        return (isinstance(dataset, SourceDataset) and self.source_id == dataset.source_id
                and self.issue_id == dataset.issue_id and self.dataset_identity == dataset_content_identity(dataset))


@dataclass(frozen=True, slots=True)
class RevisionChronology:
    """Evidence for publication time, canonical known cut and qualified order.

    Retrieval time is preserved independently and never supplies revision order.
    A date-only publication remains date-only.
    """
    __semantic_type_id__ = 'data.revision_chronology'
    rule_identity: str
    evidence_ref: str
    published_at: date | datetime | None = None
    observed_at: datetime | None = None
    known_at: object | None = None
    order: int | None = None

    def __post_init__(self):
        from stratbox.shared.data.lifecycle import KnowledgeCut
        for value in (self.rule_identity, self.evidence_ref):
            if type(value) is not str or not value or len(value) > 4096:
                raise StratboxValueError('history.chronology_evidence_required')
        if self.published_at is not None and type(self.published_at) not in {date, datetime}:
            raise StratboxValueError('history.publication_time_invalid')
        for name in ('published_at', 'observed_at'):
            value = getattr(self, name)
            if value is not None and (name == 'observed_at' or isinstance(value, datetime)):
                if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
                    raise StratboxValueError('history.aware_time_required')
                object.__setattr__(self, name, value.astimezone(timezone.utc))
        if self.known_at is not None and not isinstance(self.known_at, KnowledgeCut):
            raise StratboxValueError('history.knowledge_cut_required')
        if self.order is not None and (type(self.order) is not int or self.order < 0):
            raise StratboxValueError('history.revision_order_invalid')


@dataclass(frozen=True, slots=True)
class PublicationRevision:
    """A qualified publication coordinate; chronology is supplied separately.

    ``occurrence_id`` distinguishes admitted A -> B -> A occurrences without
    duplicating A's row payload. A repeated poll alone supplies no new revision.
    """
    __semantic_type_id__ = 'data.publication_revision'
    __semantic_schema__ = 2
    source_id: str
    issue_id: str
    revision_id: str
    asset_id: str = ""
    occurrence_id: str = ""
    chronology: RevisionChronology | None = None

    def __post_init__(self):
        for name in ("source_id", "issue_id", "revision_id", "asset_id", "occurrence_id"):
            value = getattr(self, name)
            if not isinstance(value, str) or len(value) > 4096 or (name in {"source_id", "revision_id"} and not value):
                raise StratboxValueError("history.revision_identity_invalid")
        if self.chronology is not None and not isinstance(self.chronology, RevisionChronology):
            raise StratboxValueError('history.typed_chronology_required')

    @property
    def identity(self):
        return fingerprint((self.source_id, self.issue_id, self.asset_id,
                            self.revision_id, self.occurrence_id))


@dataclass(frozen=True, slots=True)
class HistoryLimits:
    __semantic_type_id__ = 'data.history_limits'
    max_members: int = 10000
    max_candidates: int = 1000000
    max_payload_bytes: int = 256 * 1024 * 1024
    max_witnesses: int = 1000000
    max_coordinates: int = 1000000
    max_encoded_bytes: int = 512 * 1024 * 1024

    def __post_init__(self):
        ceilings = {"max_members": 100000, "max_candidates": 10000000,
            "max_payload_bytes": 2 * 1024 * 1024 * 1024, "max_witnesses": 10000000,
            "max_coordinates": 10000000, "max_encoded_bytes": 4 * 1024 * 1024 * 1024}
        if any(type(getattr(self, name)) is not int or not 1 <= getattr(self, name) <= maximum
               for name, maximum in ceilings.items()):
            raise StratboxValueError("history.limit_invalid")


@dataclass(frozen=True, slots=True)
class HistoryMember:
    __semantic_type_id__ = 'data.history_member'
    content_identity: str
    source_id: str
    issue_id: str
    coordinates: tuple[str, ...]
    certificate_ids: tuple[str, ...] = ()
    asset_ids: tuple[str, ...] = ()
    revision: PublicationRevision | None = None
    assessment: Assessment = Assessment()

    def __post_init__(self):
        if (not isinstance(self.content_identity, str) or not self.content_identity
                or not isinstance(self.source_id, str) or not self.source_id or not isinstance(self.issue_id, str)
                or not isinstance(self.assessment, Assessment)):
            raise StratboxValueError("history.member_invalid")
        for name in ("coordinates", "certificate_ids", "asset_ids"):
            object.__setattr__(self, name, _tokens(getattr(self, name), "history.member_invalid"))
        if self.revision is not None and (not isinstance(self.revision, PublicationRevision)
                or self.revision.source_id != self.source_id or self.revision.issue_id != self.issue_id
                or (self.revision.asset_id and self.revision.asset_id not in self.asset_ids)):
            raise StratboxValueError("history.revision_member_mismatch")

    @property
    def identity(self):
        # Validation additions and view qualifications never change a candidate.
        return fingerprint((self.content_identity, self.source_id, self.issue_id,
            self.asset_ids, None if self.revision is None else self.revision.identity))


@dataclass(frozen=True, slots=True)
class HistoryRow:
    __semantic_type_id__ = 'data.history_row'
    value: Mapping[str, object]
    identity: str = ""

    def __post_init__(self):
        if not isinstance(self.value, Mapping):
            raise StratboxValueError("history.row_required")
        value = immutable(self.value)
        identity = fingerprint(value)
        if self.identity and self.identity != identity:
            raise StratboxValueError("history.row_identity_mismatch")
        object.__setattr__(self, "value", value)
        object.__setattr__(self, "identity", identity)


@dataclass(frozen=True, slots=True)
class HistoryCandidate:
    __semantic_type_id__ = 'data.history_candidate'
    member_id: str
    coordinate: str
    row_identity: str
    ordinal: int
    identity: str = ""

    def __post_init__(self):
        if (any(not isinstance(value, str) or not value for value in
                (self.member_id, self.coordinate, self.row_identity))
                or type(self.ordinal) is not int or self.ordinal < 0):
            raise StratboxValueError("history.candidate_invalid")
        identity = fingerprint((self.member_id, self.coordinate, self.row_identity, self.ordinal))
        if self.identity and self.identity != identity:
            raise StratboxValueError("history.candidate_identity_mismatch")
        object.__setattr__(self, "identity", identity)


@dataclass(frozen=True, slots=True)
class HistoryExpectation:
    """Expected issue/revision in its real source, asset and coordinate scope."""
    __semantic_type_id__ = 'data.history_expectation'
    source_id: str
    issue_id: str
    asset_id: str = ""
    revision_id: str | None = None
    coordinates: tuple[str, ...] = ()

    def __post_init__(self):
        if (not isinstance(self.source_id, str) or not self.source_id
                or not isinstance(self.issue_id, str) or not isinstance(self.asset_id, str)
                or (self.revision_id is not None and (not isinstance(self.revision_id, str) or not self.revision_id))):
            raise StratboxValueError("history.expectation_invalid")
        object.__setattr__(self, "coordinates", _tokens(self.coordinates, "history.expectation_invalid"))

    @property
    def identity(self):
        return fingerprint(self)

    def matches(self, member, coordinates):
        return (member.source_id == self.source_id and member.issue_id == self.issue_id
            and (not self.asset_id or self.asset_id in member.asset_ids)
            and (self.revision_id is None or member.revision is not None
                 and member.revision.revision_id == self.revision_id)
            and set(self.coordinates) <= coordinates)


@dataclass(frozen=True, slots=True)
class RevisionDecision:
    __semantic_type_id__ = 'data.revision_decision'
    coordinate: str
    selected_candidates: tuple[str, ...]
    alternative_candidates: tuple[str, ...] = ()
    rule: str = "unique"
    representative: str | None = None
    policy_identity: str | None = None

    def __post_init__(self):
        if self.rule not in {"unique", "equal", "latest", "earliest", "unavailable"} or not self.coordinate:
            raise StratboxValueError("history.revision_decision_invalid")
        for name in ("selected_candidates", "alternative_candidates"):
            object.__setattr__(self, name, _tokens(getattr(self, name), "history.revision_decision_invalid"))
        if (set(self.selected_candidates) & set(self.alternative_candidates)
                or (self.rule == "unavailable") != (not self.selected_candidates)
                or (self.selected_candidates and self.representative not in self.selected_candidates)
                or (not self.selected_candidates and self.representative is not None)):
            raise StratboxValueError("history.revision_decision_invalid")


@dataclass(frozen=True, slots=True)
class RevisionDecisions:
    """One scientific payload containing the complete finite revision ledger.

    Coordinates are bounded by the history policy. Their number does not create
    execution-graph members or independent acceptance authorities.
    """
    __semantic_type_id__ = 'data.revision_decisions'
    items: tuple[RevisionDecision, ...]
    limits: HistoryLimits = HistoryLimits()

    def __post_init__(self):
        if not isinstance(self.limits, HistoryLimits):
            raise StratboxValueError('history.typed_limits_required')
        items = tuple(self.items)
        if len(items) > self.limits.max_coordinates:
            raise StratboxValueError('history.coordinate_limit')
        if any(not isinstance(item, RevisionDecision) for item in items):
            raise StratboxValueError('history.typed_ledger_required')
        if len({item.coordinate for item in items}) != len(items):
            raise StratboxValueError('history.revision_decision_invalid')
        object.__setattr__(self, 'items', items)

    def __len__(self):
        return len(self.items)

    def __iter__(self):
        return iter(self.items)

    def __getitem__(self, index):
        return self.items[index]
