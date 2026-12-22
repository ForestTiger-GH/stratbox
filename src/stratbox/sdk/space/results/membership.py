"""Close an authorised file group over its record evidence and in-memory members."""
from __future__ import annotations

from dataclasses import dataclass
from threading import RLock
from uuid import uuid4

from stratbox.core.formats.archives.store import ArchiveEntry
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.identity import ByteIdentity, canonical_manifest_bytes


class Payloads:
    """A frozen selection can outlive its owner, but its borrowed bytes cannot."""

    def __init__(self, space_id, stack):
        self.space_id, self.id = space_id, uuid4().hex
        self._data, self._lock = {}, RLock()
        stack.callback(self.close)

    def pin(self, name, data):
        if not isinstance(data, bytes):
            raise TypeError('goals.buffered_file_required')
        with self._lock:
            if self._data is None:
                raise ValueError('goals.expired_lease')
            identity = ByteIdentity.of(data)
            self._data.setdefault(identity.sha256, data)
            return Borrowed(self, name, identity)

    def read(self, token):
        with self._lock:
            if self._data is None:
                raise ValueError('goals.expired_lease')
            return self._data[token]

    def close(self):
        with self._lock:
            self._data = None


@dataclass(frozen=True)
class Borrowed:
    owner: Payloads
    name: str
    identity: ByteIdentity

    @property
    def key(self):
        return 'lease/' + self.owner.id + '/' + self.identity.sha256

    def bytes(self):
        return self.owner.read(self.identity.sha256)


@dataclass(frozen=True)
class Companion:
    pin: object

    @property
    def key(self):
        return self.pin.key + '.descriptor.json'

    def bytes(self):
        descriptor = self.pin.metadata['descriptor']
        group = self.pin.metadata['group_identity']
        if fingerprint(descriptor) != group or descriptor['sha256'] != self.pin.sha256:
            raise ValueError('records.pin_mismatch')
        return canonical_manifest_bytes({'descriptor': descriptor, 'identity': group})


@dataclass(frozen=True)
class MemberSet:
    refs: tuple
    borrowed: tuple


def members(payloads, values):
    refs, temporary = {}, {}
    for key, port, value in values:
        if port == 'group':
            for pin in value:
                refs[pin.key] = pin
        elif port in ('representation', 'material'):
            media = (value.media_type or '').split(';')[0]
            extension = {'text/csv': 'csv', 'application/json': 'json', 'application/zip': 'zip',
                         'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': 'xlsx',
                         'application/vnd.ms-excel': 'xls', 'application/pdf': 'pdf'}.get(media, 'bin')
            name = key + '.' + extension
            temporary[key, port] = payloads.pin(name, value.data)
        else:
            raise ValueError('goals.file_port_required')
    if not refs and not temporary:
        raise ValueError('goals.empty_selection')
    return MemberSet(tuple(refs.values()), tuple(temporary.values()))


def complete(space, request, entries, limit):
    items = list(entries)
    for entry in entries:
        ref = entry.source
        if ref.role == 'records' and ref.metadata.get('descriptor') is not None:
            companion = Companion(ref)
            items.append(ArchiveEntry(companion, entry.name + '.descriptor.json',
                                      ByteIdentity.of(companion.bytes())))
    for item in request.borrowed:
        if (type(item) is not Borrowed or type(item.owner) is not Payloads
                or item.owner.space_id != space.space_id or item.identity != ByteIdentity.of(item.bytes())):
            raise ValueError('goals.foreign_or_changed_lease')
        items.append(ArchiveEntry(item, item.name, item.identity))
    if not 0 < len(items) <= limit:
        raise ValueError('goals.invalid_member_count')
    return tuple(items)
