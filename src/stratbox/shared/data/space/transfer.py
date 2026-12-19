"""Compact intent and exact positive evidence for a recipient-confirmed handoff."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import asdict, dataclass
import re

from stratbox.shared.data.codecs.identity import fingerprint


def _token(value):
    return isinstance(value, str) and 0 < len(value) <= 1024 and all(c.isprintable() for c in value)


@dataclass(frozen=True, slots=True)
class TransferIntent:
    """One exact atomic batch or independently acknowledged member."""
    space_id: str
    attempt_id: str
    ordinal: int
    provider_scope: str
    target: str
    expected_token: str
    level: str
    mode: str
    selection_digest: str
    package_digest: str
    coverage_digest: str
    count: int
    size: int
    atomic_batch: bool

    def __post_init__(self):
        if (not all(map(_token, (self.space_id, self.attempt_id, self.provider_scope,
                                  self.target, self.expected_token)))
                or self.level not in ('accepted', 'delivered', 'stored')
                or self.mode not in ('files', 'zip')
                or any(not isinstance(value, str) or not re.fullmatch('[a-f0-9]{64}', value)
                       for value in (self.selection_digest, self.package_digest, self.coverage_digest))
                or type(self.count) is not int or not 1 <= self.count <= 10000
                or type(self.ordinal) is not int or not 0 <= self.ordinal < 10000
                or type(self.size) is not int or not 0 <= self.size <= 16 * 1024**3
                or type(self.atomic_batch) is not bool
                or self.atomic_batch and self.ordinal != 0
                or not self.atomic_batch and self.count != 1):
            raise ValueError('Invalid transfer intent.')

    @property
    def effect_id(self):
        # Changing a recipient, acknowledgement or payload cannot create a fresh grant.
        return handoff_id(self.space_id, self.attempt_id, self.ordinal)

    @property
    def resource(self):
        return fingerprint((self.provider_scope, self.target))


def handoff_id(space_id, attempt_id, ordinal):
    if not _token(attempt_id) or type(ordinal) is not int or not 0 <= ordinal < 10000:
        raise ValueError('Invalid transfer occurrence.')
    return fingerprint(('transfer.handoff', space_id, attempt_id, ordinal))


@dataclass(frozen=True, slots=True)
class HandoffEvidence:
    """A destination must bind its acknowledgement to every field of the accepted intent."""
    intent: TransferIntent
    acknowledgement: str

    def __post_init__(self):
        if not isinstance(self.intent, TransferIntent) or not _token(self.acknowledgement):
            raise ValueError('Invalid transfer acknowledgement.')

    def document(self):
        return {'intent': asdict(self.intent), 'status': self.intent.level,
                'acknowledgement': self.acknowledgement}


def matches_acknowledgement(intent, value):
    """The same predicate protects both synchronous confirmation and restart lookup."""
    if not isinstance(intent, Mapping) or not isinstance(value, Mapping):
        return False
    try:
        expected = HandoffEvidence(TransferIntent(**intent), value['acknowledgement']).document()
        return fingerprint(value) == fingerprint(expected)
    except (TypeError, ValueError, KeyError):
        return False
