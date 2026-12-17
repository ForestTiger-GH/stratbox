"""Physical DBF preservation contracts, without publisher-specific rules."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

import codecs
from dataclasses import dataclass

from stratbox.shared.identity import ByteIdentity
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint


def _encoding(value: str) -> str:
    try:
        return codecs.lookup(value).name
    except (LookupError, TypeError):
        raise StratboxValueError("dbf.encoding_invalid") from None


@dataclass(frozen=True, slots=True)
class DBFHeaderEvidence:
    __semantic_type_id__ = 'data.dbf_header_evidence'
    source_identity: ByteIdentity
    version: int
    header_date: bytes
    header_length: int
    record_length: int
    record_count: int
    language_driver: int
    encoding: str
    encoding_basis: str
    eof_marker: bool

    def __post_init__(self):
        if (not isinstance(self.source_identity, ByteIdentity)
                or type(self.version) is not int or not 0 <= self.version <= 255
                or type(self.header_date) is not bytes or len(self.header_date) != 3
                or type(self.language_driver) is not int or not 0 <= self.language_driver <= 255
                or type(self.eof_marker) is not bool
                or not isinstance(self.encoding_basis, str) or not self.encoding_basis
                or any(type(value) is not int or value < lower for value, lower in (
                    (self.header_length, 33), (self.record_length, 1), (self.record_count, 0)))):
            raise StratboxValueError("dbf.header_evidence_invalid")
        if self.header_length + self.record_length * self.record_count + int(self.eof_marker) != self.source_identity.size:
            raise StratboxValueError("dbf.file_geometry_invalid")
        object.__setattr__(self, "encoding", _encoding(self.encoding))


@dataclass(frozen=True, slots=True)
class DBFEncodingOverride:
    """A reviewed encoding choice for one source, issue and exact member path."""
    __semantic_type_id__ = 'data.dbf_encoding_override'

    source_id: str
    issue_id: str
    member: str
    encoding: str
    basis: str
    asset_id: str | None = None

    def __post_init__(self):
        if any(not isinstance(value, str) or not value or len(value) > 4096
               for value in (self.source_id, self.issue_id, self.member, self.basis)):
            raise StratboxValueError("dbf.encoding_override_scope_required")
        if self.asset_id is not None and (not isinstance(self.asset_id, str) or not self.asset_id or len(self.asset_id) > 4096):
            raise StratboxValueError("dbf.encoding_override_scope_required")
        object.__setattr__(self, "encoding", _encoding(self.encoding))


@dataclass(frozen=True, slots=True)
class DBFPreservationPolicy:
    """Caller-selected strict lexical export; formatting never guesses types.

    Character fields lose only right space/NUL padding. N/F/D/L fields lose
    space/NUL padding at both ends. CSV uses UTF-8, comma, minimal double-quote
    quoting and LF. Binary and memo fields require separate admitted dialects.
    """
    __semantic_type_id__ = 'data.dbf_preservation_policy'

    encoding: str = "cp866"
    encoding_basis: str = "caller"
    overrides: tuple[DBFEncodingOverride, ...] = ()
    include_deleted: bool = True

    def __post_init__(self):
        object.__setattr__(self, "encoding", _encoding(self.encoding))
        object.__setattr__(self, "overrides", tuple(self.overrides))
        if (type(self.include_deleted) is not bool or not isinstance(self.encoding_basis, str)
                or not self.encoding_basis or any(not isinstance(item, DBFEncodingOverride)
                                                for item in self.overrides)):
            raise StratboxValueError("dbf.preservation_policy_invalid")
        scopes = {}
        for item in self.overrides:
            assets = scopes.setdefault((item.source_id, item.issue_id, item.member), set())
            if item.asset_id in assets or None in assets or item.asset_id is None and assets:
                raise StratboxValueError("dbf.encoding_override_ambiguous")
            assets.add(item.asset_id)
        # Unique scopes have no precedence. Validate all of them before
        # removing redundant declarations so overlap still fails closed.
        effective = (item for item in self.overrides
                     if (item.encoding, item.basis) != (self.encoding, self.encoding_basis))
        object.__setattr__(self, "overrides", tuple(sorted(effective, key=lambda item:
            (item.source_id, item.issue_id, item.asset_id or "", item.member))))

    def resolve(self, *, source_id=None, issue_id=None, member=None, asset_id=None) -> tuple[str, str]:
        for override in self.overrides:
            if ((source_id, issue_id, member) == (override.source_id, override.issue_id, override.member)
                    and override.asset_id in {None, asset_id}):
                return override.encoding, override.basis
        return self.encoding, self.encoding_basis


__all__ = ("DBFHeaderEvidence", "DBFEncodingOverride", "DBFPreservationPolicy")


@dataclass(frozen=True)
class DbfEvidence:
    __semantic_type_id__ = 'data.dbf_evidence'
    material: Material
    fields: tuple[object, ...]
    records: tuple[object, ...]
    assessment: Assessment = Assessment()
    decoded_identity: str | None = None
    encoding: str = "cp866"
    header: object | None = None

    def __post_init__(self):
        object.__setattr__(self, "fields", tuple(self.fields))
        object.__setattr__(self, "records", tuple(self.records))
        self.validate_integrity()

    @classmethod
    def from_decoded(cls, material, fields, records, *, encoding, header=None):
        """Seal freshly decoded rows once, after normalizing and checking geometry."""
        value = cls(material, fields, records, encoding=encoding, header=header)
        object.__setattr__(value, "decoded_identity", fingerprint(value._decoded_basis()))
        return value

    def _decoded_basis(self):
        basis = (self.material.identity, self.fields, self.records, self.encoding)
        return basis if self.header is None else (*basis, self.header)

    def validate_integrity(self):
        basis = self._decoded_basis()
        if self.header is not None:
            if (not isinstance(self.header, DBFHeaderEvidence)
                    or self.header.source_identity != basis[0]
                    or self.header.record_count != len(self.records)
                    or self.header.header_length != 33 + 32 * len(self.fields)
                    or self.header.record_length != 1 + sum(field.length for field in self.fields)
                    or codecs.lookup(self.header.encoding).name != codecs.lookup(self.encoding).name):
                raise StratboxValueError("dbf.header_evidence_mismatch")
        if self.decoded_identity is not None and self.decoded_identity != fingerprint(basis):
            raise StratboxValueError("dbf.decoded_content_mismatch")


@dataclass(frozen=True)
class DBFField:
    __semantic_type_id__ = 'data.dbf_field'
    name: str
    field_type: str
    length: int
    decimals: int
    offset: int


@dataclass(frozen=True)
class DBFRecord:
    __semantic_type_id__ = 'data.dbf_record'
    ordinal: int
    deleted: bool
    values: tuple[str, ...]
