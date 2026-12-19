"""Compact intent and exact positive evidence for a recipient-confirmed handoff."""
from __future__ import annotations

from collections.abc import Iterable, Iterator, Mapping
from itertools import islice
from typing import Protocol, runtime_checkable
from dataclasses import asdict, dataclass
import re

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.space.layout import relative_path
from stratbox.shared.identity import ByteIdentity

LEVELS = frozenset(('accepted', 'delivered', 'stored'))
MAX_MEMBERS = 10_000
MAX_BYTES = 16 * 1024**3


def coverage_digest(members: Iterable[tuple[str, str, int]]) -> str:
    """Hash ordered (portable name, observed SHA-256, byte count) triples."""
    rows = tuple(islice(members, MAX_MEMBERS + 1))
    if not 1 <= len(rows) <= MAX_MEMBERS:
        raise ValueError('Invalid transfer coverage.')
    names, total = set(), 0
    for name, digest, size in rows:
        key = relative_path(name).casefold()
        total += ByteIdentity(digest, size).size
        if key in names or total > MAX_BYTES:
            raise ValueError('Invalid transfer coverage.')
        names.add(key)
    return fingerprint(rows)


def _token(value):
    return type(value) is str and 0 < len(value) <= 1024 and value.isprintable() and bool(value.strip())


@dataclass(frozen=True, slots=True)
class TransferIntent:
    """One exact atomic batch or independently acknowledged member."""
    space_id: str
    attempt_id: str
    ordinal: int
    provider_scope: str
    target: str
    member: str | None
    expected_token: str
    level: str
    mode: str
    selection_digest: str
    package_digest: str
    coverage_digest: str
    plan_digest: str
    count: int
    size: int
    atomic_batch: bool

    def __post_init__(self):
        if (not all(map(_token, (self.space_id, self.attempt_id, self.provider_scope,
                                  self.target, self.expected_token)))
                or self.level not in LEVELS
                or self.mode not in ('files', 'zip')
                or any(not isinstance(value, str) or not re.fullmatch('[a-f0-9]{64}', value)
                       for value in (self.selection_digest, self.package_digest, self.coverage_digest, self.plan_digest))
                or type(self.count) is not int or not 1 <= self.count <= MAX_MEMBERS
                or type(self.ordinal) is not int or not 0 <= self.ordinal < MAX_MEMBERS
                or type(self.size) is not int or not 0 <= self.size <= MAX_BYTES
                or type(self.atomic_batch) is not bool
                or self.mode == 'zip' and (not self.size or self.ordinal or self.count != 1)
                or self.atomic_batch and (self.ordinal != 0 or self.member is not None)
                or not self.atomic_batch and (self.count != 1 or self.member is None)):
            raise ValueError('Invalid transfer intent.')
        if self.member is not None:
            relative_path(self.member)

    @property
    def effect_id(self):
        # Changing a recipient, acknowledgement or payload cannot create a fresh grant.
        return handoff_id(self.space_id, self.attempt_id, self.ordinal)

    @property
    def resource(self):
        return fingerprint((self.provider_scope, self.target, self.member))


def handoff_id(space_id, attempt_id, ordinal):
    if not _token(attempt_id) or type(ordinal) is not int or not 0 <= ordinal < MAX_MEMBERS:
        raise ValueError('Invalid transfer occurrence.')
    return fingerprint(('transfer.handoff', space_id, attempt_id, ordinal))


@dataclass(frozen=True, slots=True)
class HandoffEvidence:
    """A destination must bind its acknowledgement to every field of the accepted intent."""
    intent: TransferIntent
    acknowledgement: str
    actual_level: str
    coverage_digest: str
    size: int

    def __post_init__(self):
        if (type(self.intent) is not TransferIntent or not _token(self.acknowledgement)
                or self.actual_level not in LEVELS or type(self.coverage_digest) is not str
                or not re.fullmatch('[a-f0-9]{64}', self.coverage_digest)
                or type(self.size) is not int or not 0 <= self.size <= MAX_BYTES):
            raise ValueError('Invalid transfer acknowledgement.')

    def document(self, *, read_back=False):
        return {'intent': asdict(self.intent), 'status': self.actual_level,
                'acknowledgement': self.acknowledgement, 'coverage_digest': self.coverage_digest,
                'size': self.size, 'read_back': read_back}


def matches_acknowledgement(intent, value):
    """Apply the same qualification to synchronous confirmation and restart lookup."""
    if not isinstance(intent, Mapping) or not isinstance(value, Mapping):
        return False
    try:
        request = TransferIntent(**intent)
        actual = HandoffEvidence(request, value['acknowledgement'], value['status'],
                                 value['coverage_digest'], value['size'])
        return (actual.actual_level == request.level
                and actual.coverage_digest == request.coverage_digest
                and actual.size == request.size and type(value['read_back']) is bool
                and (actual.actual_level != 'stored' or value['read_back'])
                and fingerprint(value) == fingerprint(actual.document(read_back=value['read_back'])))
    except (TypeError, ValueError, KeyError):
        return False


@runtime_checkable
class TransferPayload(Protocol):
    """A synchronous, one-pass view with no local paths or source handles."""

    @property
    def names(self) -> tuple[str, ...]: ...

    def chunks(self, name: str) -> Iterator[bytes]: ...


@runtime_checkable
class TransferDestination(Protocol):
    """Recipient with a stable authority, conditional writes and exact lookup.

    Scope, target, preconditions and receipt IDs must be durable, non-secret
    identifiers. The recipient owns authorization and the final atomic check
    of expected_token. Raise MutationRejected only for a proven non-write.
    A timeout, missing receipt or inconclusive read-back leaves delivery unknown.
    """

    @property
    def scope_id(self) -> str: ...

    @property
    def atomic_batch(self) -> bool: ...

    @property
    def supported_levels(self) -> frozenset[str]: ...

    def precondition(self, target: str, member: str | None) -> str:
        """Return the version of this member, or of the whole atomic batch for None."""
        ...

    def send(self, intent: TransferIntent, payload: TransferPayload) -> HandoffEvidence | None:
        """Consume every member and commit conditionally under intent.effect_id."""
        ...

    def lookup(self, intent: TransferIntent) -> HandoffEvidence | None:
        """Recover only this exact occurrence, verifying stored bytes when required."""
        ...
