"""Bounded product reads and exact requests to existing lifecycle services."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from stratbox.shared.data.cuts import KnowledgeCut
from stratbox.shared.data.lifecycle import CurrentnessAssessment, ImpactAssessment, ImpactRequest
from stratbox.shared.data.qualifications import ScopeRef
from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError
from ._validation import Identity, boolean, limit, text, texts, utc, values
from .definitions import ProductSlotKey
from .delivery import AvailabilityObservation, ProductDeliveryRecord
from .publication import ProductPublicationReceipt, PublicationToken


def _query(cut, count, scan, size, cursor):
    if cut is not None and not isinstance(cut, KnowledgeCut):
        raise StratboxValueError('product.query_invalid')
    limit(count, 'product.query_invalid', 10000)
    limit(scan, 'product.query_invalid')
    limit(size, 'product.query_invalid', 1024**3)
    if cursor is not None:
        text(cursor, 'product.query_invalid', 65536)


def _page(records, cls, cut, cursor, scanned, bytes_used):
    values(records, cls, 'product.query_invalid', 10000)
    if (not isinstance(cut, KnowledgeCut) or type(scanned) is not int
            or not len(records) <= scanned <= 100000 or type(bytes_used) is not int
            or not 0 <= bytes_used <= 1024**3):
        raise StratboxValueError('product.query_invalid')
    if cursor is not None:
        text(cursor, 'product.query_invalid', 65536)


@dataclass(frozen=True, slots=True)
class ProductEditionQuery(Identity):
    __semantic_type_id__ = 'data.product_edition_query'
    slot: ProductSlotKey | None = None
    definition_identity: str | None = None
    cut: KnowledgeCut | None = None
    limit: int = 100
    scan_limit: int = 1000
    max_bytes: int = 4 * 1024**2
    cursor: str | None = None

    def __post_init__(self):
        _query(self.cut, self.limit, self.scan_limit, self.max_bytes, self.cursor)
        if self.slot is not None and not isinstance(self.slot, ProductSlotKey):
            raise StratboxValueError('product.query_invalid')
        if self.definition_identity is not None:
            text(self.definition_identity, 'product.query_invalid')


@dataclass(frozen=True, slots=True)
class ProductHistoryQuery(Identity):
    __semantic_type_id__ = 'data.product_history_query'
    slot: ProductSlotKey
    cut: KnowledgeCut | None = None
    limit: int = 100
    scan_limit: int = 1000
    max_bytes: int = 4 * 1024**2
    cursor: str | None = None

    def __post_init__(self):
        _query(self.cut, self.limit, self.scan_limit, self.max_bytes, self.cursor)
        if not isinstance(self.slot, ProductSlotKey):
            raise StratboxValueError('product.query_invalid')


@dataclass(frozen=True, slots=True)
class ProductDeliveryQuery(Identity):
    __semantic_type_id__ = 'data.product_delivery_query'
    edition: AcceptedUseRef | None = None
    cut: KnowledgeCut | None = None
    limit: int = 100
    scan_limit: int = 1000
    max_bytes: int = 4 * 1024**2
    cursor: str | None = None

    def __post_init__(self):
        _query(self.cut, self.limit, self.scan_limit, self.max_bytes, self.cursor)
        if self.edition is not None and not isinstance(self.edition, AcceptedUseRef):
            raise StratboxValueError('product.query_invalid')


@dataclass(frozen=True, slots=True)
class ProductEditionRecord(Identity):
    __semantic_type_id__ = 'data.product_edition_record'
    accepted_use: AcceptedUseRef
    slot: ProductSlotKey
    definition_identity: str
    manifest_identity: str
    sequence: int
    retired: bool = False

    def __post_init__(self):
        if (not isinstance(self.accepted_use, AcceptedUseRef) or not isinstance(self.slot, ProductSlotKey)
                or type(self.sequence) is not int or self.sequence < 1):
            raise StratboxValueError('product.query_invalid')
        for value in (self.definition_identity, self.manifest_identity):
            text(value, 'product.query_invalid')
        boolean(self.retired, 'product.query_invalid')


@dataclass(frozen=True, slots=True)
class ProductEditionPage(Identity):
    __semantic_type_id__ = 'data.product_edition_page'
    records: tuple[ProductEditionRecord, ...]
    knowledge_cut: KnowledgeCut
    cursor: str | None
    scanned: int
    bytes_used: int

    def __post_init__(self):
        _page(self.records, ProductEditionRecord, self.knowledge_cut, self.cursor, self.scanned, self.bytes_used)
        if any(record.sequence > self.knowledge_cut.sequence
               or record.accepted_use.stream_id != self.knowledge_cut.stream_id for record in self.records):
            raise StratboxValueError('product.query_invalid')

    @property
    def complete(self):
        return self.cursor is None


@dataclass(frozen=True, slots=True)
class ProductHistoryPage(Identity):
    __semantic_type_id__ = 'data.product_history_page'
    records: tuple[ProductPublicationReceipt, ...]
    knowledge_cut: KnowledgeCut
    cursor: str | None
    scanned: int
    bytes_used: int

    def __post_init__(self):
        _page(self.records, ProductPublicationReceipt, self.knowledge_cut, self.cursor, self.scanned, self.bytes_used)
        if any(record.sequence > self.knowledge_cut.sequence
               or record.current.stream_id != self.knowledge_cut.stream_id for record in self.records):
            raise StratboxValueError('product.query_invalid')

    @property
    def complete(self):
        return self.cursor is None


@dataclass(frozen=True, slots=True)
class ProductDeliveryPage(Identity):
    __semantic_type_id__ = 'data.product_delivery_page'
    records: tuple[ProductDeliveryRecord, ...]
    knowledge_cut: KnowledgeCut
    cursor: str | None
    scanned: int
    bytes_used: int

    def __post_init__(self):
        _page(self.records, ProductDeliveryRecord, self.knowledge_cut, self.cursor, self.scanned, self.bytes_used)
        if any(record.created_sequence > self.knowledge_cut.sequence
               or (record.outcome_sequence or 0) > self.knowledge_cut.sequence
               or record.delivery_intent.edition.stream_id != self.knowledge_cut.stream_id for record in self.records):
            raise StratboxValueError('product.query_invalid')

    @property
    def complete(self):
        return self.cursor is None


@dataclass(frozen=True, slots=True)
class ProductUseRequest(Identity):
    __semantic_type_id__ = 'data.product_use_request'
    edition: AcceptedUseRef
    scope: ScopeRef
    knowledge_cut: KnowledgeCut
    evaluated_at: datetime
    purpose: str = 'current'
    policy: str = 'latest'
    require_available: bool = True
    max_scan: int = 10000
    max_bytes: int = 4 * 1024**2
    permitted_assumptions: tuple[str, ...] = ()

    def __post_init__(self):
        if (not isinstance(self.edition, AcceptedUseRef) or not isinstance(self.scope, ScopeRef)
                or not isinstance(self.knowledge_cut, KnowledgeCut)
                or self.edition.stream_id != self.knowledge_cut.stream_id
                or self.purpose not in {'current', 'historical', 'correction', 'delivery'}
                or self.policy not in {'latest', 'pinned', 'as_of'}):
            raise StratboxValueError('product.query_invalid')
        boolean(self.require_available, 'product.query_invalid')
        limit(self.max_scan, 'product.query_invalid')
        limit(self.max_bytes, 'product.query_invalid', 1024**3)
        texts(self.permitted_assumptions, 'product.query_invalid', 100)
        object.__setattr__(self, 'evaluated_at', utc(self.evaluated_at, 'product.query_invalid'))


@dataclass(frozen=True, slots=True)
class ProductUseAssessment(Identity):
    __semantic_type_id__ = 'data.product_use_assessment'
    edition: AcceptedUseRef
    purpose: str
    policy: str
    knowledge_cut: KnowledgeCut
    publication_status: str
    qualification_status: str
    currentness: CurrentnessAssessment
    availability: tuple[AvailabilityObservation, ...] = ()
    reasons: tuple[str, ...] = ()
    complete: bool = False
    usable: bool = False
    publication: PublicationToken | None = None

    def __post_init__(self):
        if (not isinstance(self.edition, AcceptedUseRef) or not isinstance(self.knowledge_cut, KnowledgeCut)
                or self.edition.stream_id != self.knowledge_cut.stream_id
                or self.purpose not in {'current', 'historical', 'correction', 'delivery'}
                or self.policy not in {'latest', 'pinned', 'as_of'}
                or self.publication_status not in {'unpublished', 'current', 'superseded', 'withdrawn', 'historical', 'unknown'}
                or self.qualification_status not in {'pass', 'conditional', 'fail', 'unknown', 'conflicted', 'disputed', 'invalidated'}
                or not isinstance(self.currentness, CurrentnessAssessment)
                or self.currentness.accepted_use != self.edition
                or self.currentness.knowledge_cut != self.knowledge_cut
                or self.publication is not None and (not isinstance(self.publication, PublicationToken)
                    or self.publication.stream_id != self.edition.stream_id)):
            raise StratboxValueError('product.query_invalid')
        values(self.availability, AvailabilityObservation, 'product.query_invalid', 10000)
        texts(self.reasons, 'product.query_invalid', 1000)
        boolean(self.complete, 'product.query_invalid')
        boolean(self.usable, 'product.query_invalid')
        if self.usable and (not self.complete or self.qualification_status not in {'pass', 'conditional'}
                or not self.currentness.complete or self.publication_status == 'withdrawn'
                or self.currentness.status not in {'current', 'historical'}
                or self.purpose == 'current' and self.publication_status != 'current'):
            raise StratboxValueError('product.query_invalid')


@dataclass(frozen=True, slots=True)
class ProductImpactRequest(Identity):
    __semantic_type_id__ = 'data.product_impact_request'
    impact: ImpactRequest
    product_id: str | None = None

    def __post_init__(self):
        if not isinstance(self.impact, ImpactRequest):
            raise StratboxValueError('product.query_invalid')
        if self.product_id is not None:
            text(self.product_id, 'product.query_invalid')


@dataclass(frozen=True, slots=True)
class ProductImpactPage(Identity):
    __semantic_type_id__ = 'data.product_impact_page'
    impact: ImpactAssessment
    editions: tuple[ProductEditionRecord, ...]
    complete: bool
    cursor: str | None = None

    def __post_init__(self):
        if not isinstance(self.impact, ImpactAssessment):
            raise StratboxValueError('product.query_invalid')
        values(self.editions, ProductEditionRecord, 'product.query_invalid', 10000)
        boolean(self.complete, 'product.query_invalid')
        if (self.complete and (not self.impact.complete or self.cursor is not None)
                or any(record.accepted_use.stream_id != self.impact.knowledge_cut.stream_id for record in self.editions)):
            raise StratboxValueError('product.query_invalid')
        if self.cursor is not None:
            text(self.cursor, 'product.query_invalid', 65536)


@dataclass(frozen=True, slots=True)
class ProductAvailabilityRequest(Identity):
    __semantic_type_id__ = 'data.product_availability_request'
    edition: AcceptedUseRef
    checked_at: datetime
    max_scan: int = 1000
    max_bytes: int = 64 * 1024**2

    def __post_init__(self):
        if not isinstance(self.edition, AcceptedUseRef):
            raise StratboxValueError('product.query_invalid')
        object.__setattr__(self, 'checked_at', utc(self.checked_at, 'product.query_invalid'))
        limit(self.max_scan, 'product.query_invalid')
        limit(self.max_bytes, 'product.query_invalid', 1024**3)


@dataclass(frozen=True, slots=True)
class ProductCorrectionRequest(Identity):
    __semantic_type_id__ = 'data.product_correction_request'
    __semantic_schema__ = 2
    editions: tuple[AcceptedUseRef, ...]
    reason: str
    evidence: AcceptedUseRef
    knowledge_cut: KnowledgeCut
    withdraw: bool = False
    max_scan: int = 10000
    max_bytes: int = 4 * 1024**2

    def __post_init__(self):
        values(self.editions, AcceptedUseRef, 'product.query_invalid', 1000, distinct=True)
        if (not self.editions or not isinstance(self.evidence, AcceptedUseRef)
                or not isinstance(self.knowledge_cut, KnowledgeCut)
                or self.evidence.stream_id != self.knowledge_cut.stream_id
                or any(ref.stream_id != self.knowledge_cut.stream_id for ref in self.editions)):
            raise StratboxValueError('product.query_invalid')
        text(self.reason, 'product.query_invalid')
        boolean(self.withdraw, 'product.query_invalid')
        limit(self.max_scan, 'product.query_invalid')
        limit(self.max_bytes, 'product.query_invalid', 1024**3)
