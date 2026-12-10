"""Portable references for canonical state, immutable evidence and direct lineage.

Content identity identifies bytes. An accepted-use reference identifies the exact
committed occurrence which can establish authority over those bytes.
"""
from __future__ import annotations

from dataclasses import dataclass
import re

from stratbox.shared.data.source_context import SourceCoordinate
from stratbox.shared.errors import StratboxValueError

MAX_RELIANCE_OBLIGATIONS = 1_000


def _text(value, maximum=512):
    return isinstance(value, str) and 0 < len(value) <= maximum


@dataclass(frozen=True, slots=True)
class ObjectRef:
    __semantic_type_id__ = 'data.object_ref'
    kind: str
    schema: int
    digest: str
    size: int
    realm: str

    def __post_init__(self):
        if (not _text(self.kind, 80) or not re.fullmatch(r'[a-z][a-z0-9_.-]*', self.kind)
                or type(self.schema) is not int or self.schema != 1
                or not isinstance(self.digest, str) or re.fullmatch('[a-f0-9]{64}', self.digest) is None
                or type(self.size) is not int or self.size < 0 or not _text(self.realm, 128)):
            raise StratboxValueError('evidence.reference_invalid')


@dataclass(frozen=True, slots=True)
class AcceptedUseRef:
    __semantic_type_id__ = 'data.accepted_use_ref'
    stream_id: str
    accepted_value_id: str
    value_identity: str

    def __post_init__(self):
        if not all(_text(value) for value in (self.stream_id, self.accepted_value_id, self.value_identity)):
            raise StratboxValueError('evidence.accepted_use_invalid')


@dataclass(frozen=True, slots=True)
class AuthorityQuery:
    __semantic_type_id__ = 'data.authority_query'
    kind: str
    subject_identity: str
    accepted_use: AcceptedUseRef | None = None
    source_coordinate: SourceCoordinate | None = None
    producer_action_id: str | None = None
    value_identity: str | None = None

    def __post_init__(self):
        if (self.kind not in {'source_use', 'acquisition', 'validation_certificate', 'qualification_claim'}
                or not _text(self.subject_identity)
                or self.accepted_use is not None and not isinstance(self.accepted_use, AcceptedUseRef)
                or self.source_coordinate is not None and not isinstance(self.source_coordinate, SourceCoordinate)
                or self.producer_action_id is not None and not _text(self.producer_action_id)
                or self.value_identity is not None and not _text(self.value_identity)):
            raise StratboxValueError('evidence.authority_query_invalid')


@dataclass(frozen=True, slots=True)
class AuthorityDecision:
    __semantic_type_id__ = 'data.authority_decision'
    status: str
    matches: tuple[AcceptedUseRef, ...] = ()
    reason: str = ''

    def __post_init__(self):
        if (self.status not in {'authorized', 'unproven', 'ambiguous', 'mismatch', 'retired'}
                or not isinstance(self.matches, tuple) or len(self.matches) > 1000
                or any(not isinstance(ref, AcceptedUseRef) for ref in self.matches)
                or not isinstance(self.reason, str) or len(self.reason) > 512):
            raise StratboxValueError('evidence.authority_decision_invalid')

    @property
    def authorized(self):
        return self.status == 'authorized'


@dataclass(frozen=True, slots=True)
class DependencyEdge:
    __semantic_type_id__ = 'data.dependency_edge'
    dependent: AcceptedUseRef
    dependency: AcceptedUseRef
    relation: str = 'input'

    def __post_init__(self):
        if (not isinstance(self.dependent, AcceptedUseRef) or not isinstance(self.dependency, AcceptedUseRef)
                or self.dependent.stream_id != self.dependency.stream_id or not _text(self.relation, 80)):
            raise StratboxValueError('evidence.dependency_invalid')


@dataclass(frozen=True, slots=True)
class DependencyPage:
    __semantic_type_id__ = 'data.dependency_page'
    stream_id: str
    edges: tuple[DependencyEdge, ...]
    cursor: str | None
    horizon: int
    scanned: int
    bytes_used: int

