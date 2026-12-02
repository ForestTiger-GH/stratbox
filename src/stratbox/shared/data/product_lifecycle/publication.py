"""Exact conditional canonical publication transitions and history values."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime

from stratbox.shared.data.state_evidence import AcceptedUseRef
from stratbox.shared.errors import StratboxValueError
from ._validation import Identity, text, utc
from .definitions import ProductSlotKey


@dataclass(frozen=True, slots=True)
class PublicationToken(Identity):
    __semantic_type_id__ = 'data.product_publication_token'
    stream_id: str
    slot: ProductSlotKey
    generation: int = 0
    current: AcceptedUseRef | None = None
    last_transition_id: str | None = None

    def __post_init__(self):
        text(self.stream_id, 'product.token_invalid')
        if (not isinstance(self.slot, ProductSlotKey) or type(self.generation) is not int
                or not 0 <= self.generation < 2**63
                or self.current is not None and (not isinstance(self.current, AcceptedUseRef)
                    or self.current.stream_id != self.stream_id)
                or self.generation == 0 and (self.current is not None or self.last_transition_id is not None)
                or self.generation > 0 and self.last_transition_id is None):
            raise StratboxValueError('product.token_invalid')
        if self.last_transition_id is not None:
            text(self.last_transition_id, 'product.token_invalid')


@dataclass(frozen=True, slots=True)
class ProductPublicationIntent(Identity):
    __semantic_type_id__ = 'data.product_publication_intent'
    transition_id: str
    operation: str
    slot: ProductSlotKey
    expected: PublicationToken
    edition: AcceptedUseRef
    reason: str
    evaluated_at: datetime
    predecessor: AcceptedUseRef | None = None

    def __post_init__(self):
        text(self.transition_id, 'product.transition_invalid')
        text(self.reason, 'product.transition_invalid')
        if (self.operation not in {'publish', 'replace', 'withdraw'}
                or not isinstance(self.slot, ProductSlotKey) or not isinstance(self.expected, PublicationToken)
                or self.slot != self.expected.slot
                or not isinstance(self.edition, AcceptedUseRef)
                or self.edition.stream_id != self.expected.stream_id
                or self.predecessor is not None and (not isinstance(self.predecessor, AcceptedUseRef)
                    or self.predecessor.stream_id != self.expected.stream_id)
                or self.operation == 'publish' and (self.expected.current is not None
                    or self.predecessor == self.edition)
                or self.operation == 'replace' and (self.expected.current is None
                    or self.predecessor != self.expected.current or self.edition == self.predecessor)
                or self.operation == 'withdraw' and (self.predecessor is not None
                    and self.predecessor != self.expected.current)):
            raise StratboxValueError('product.transition_invalid')
        object.__setattr__(self, 'evaluated_at', utc(self.evaluated_at, 'product.transition_invalid'))


@dataclass(frozen=True, slots=True)
class ProductPublicationReceipt(Identity):
    __semantic_type_id__ = 'data.product_publication_receipt'
    transition_identity: str
    transition_id: str
    operation: str
    previous: PublicationToken
    current: PublicationToken
    edition: AcceptedUseRef
    sequence: int
    confirmation: str

    def __post_init__(self):
        text(self.transition_identity, 'product.receipt_invalid')
        text(self.transition_id, 'product.receipt_invalid')
        if (self.operation not in {'publish', 'replace', 'withdraw'}
                or self.confirmation not in {'confirmed', 'unknown', 'rejected'}
                or not isinstance(self.previous, PublicationToken) or not isinstance(self.current, PublicationToken)
                or self.previous.slot != self.current.slot or self.previous.stream_id != self.current.stream_id
                or not isinstance(self.edition, AcceptedUseRef)
                or self.edition.stream_id != self.current.stream_id
                or type(self.sequence) is not int or self.sequence < 0):
            raise StratboxValueError('product.receipt_invalid')
        if self.confirmation == 'confirmed' and (
                self.sequence < 1 or self.current.generation != self.previous.generation + 1
                or self.current.last_transition_id != self.transition_id
                or self.operation != 'withdraw' and self.current.current != self.edition
                or self.operation == 'withdraw' and self.current.current != (
                    None if self.previous.current == self.edition else self.previous.current)):
            raise StratboxValueError('product.receipt_invalid')
        if self.confirmation != 'confirmed' and self.previous != self.current:
            raise StratboxValueError('product.receipt_invalid')


@dataclass(frozen=True, slots=True)
class EditionRelation(Identity):
    __semantic_type_id__ = 'data.product_edition_relation'
    kind: str
    predecessor: AcceptedUseRef
    successor: AcceptedUseRef | None
    slot: ProductSlotKey
    reason: str
    transition_id: str

    def __post_init__(self):
        if (self.kind not in {'supersedes', 'corrects', 'withdraws'}
                or not isinstance(self.predecessor, AcceptedUseRef) or not isinstance(self.slot, ProductSlotKey)
                or self.successor is not None and (not isinstance(self.successor, AcceptedUseRef)
                    or self.successor.stream_id != self.predecessor.stream_id or self.successor == self.predecessor)
                or (self.kind == 'withdraws') != (self.successor is None)):
            raise StratboxValueError('product.transition_invalid')
        text(self.reason, 'product.transition_invalid')
        text(self.transition_id, 'product.transition_invalid')
