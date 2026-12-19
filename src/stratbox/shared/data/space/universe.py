"""Closed portable query and result types. No handles or local locators."""
from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import date
import json
import re
from typing import Mapping

from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.identity import canonical_manifest_bytes


@dataclass(frozen=True, slots=True)
class SliceQuery:
    """All supplied predicates must hold. Date limits cover whole intervals."""

    __semantic_type_id__ = "data.slice_query"
    measures: tuple[str, ...] = ()
    entities: tuple[str, ...] = ()
    period_from: str = ""
    period_to: str = ""
    statuses: tuple[str, ...] = ()
    scope: str = ""
    conflicts: str = "include"
    page_size: int = 256
    projection: str = "contributions"

    def __post_init__(self):
        for name in ("measures", "entities", "statuses"):
            values = getattr(self, name)
            if (not isinstance(values, (list, tuple)) or len(values) > 2048
                    or any(not isinstance(v, str) or not v or len(v) > 1024 for v in values)
                    or len(values) != len(set(values))):
                raise ValueError("universe.query_invalid")
            object.__setattr__(self, name, tuple(sorted(values)))
        for day in (self.period_from, self.period_to):
            if not isinstance(day, str) or (day and date.fromisoformat(day).isoformat() != day):
                raise ValueError("universe.query_date_invalid")
        if (self.period_to and self.period_from > self.period_to
                or not isinstance(self.scope, str) or len(self.scope) > 1024
                or type(self.page_size) is not int or not 1 <= self.page_size <= 2000
                or self.conflicts not in ("include", "exclude", "reject")
                or self.projection not in ("contributions", "facts")
                or set(self.statuses) - {"accepted", "unmapped", "conflict", "missing", "derived"}
                or ("conflict" in self.statuses and self.conflicts == "exclude")):
            raise ValueError("universe.query_invalid")

    @classmethod
    def parse(cls, value=None):
        if isinstance(value, cls):
            return value
        if value is None:
            return cls()
        if not isinstance(value, Mapping) or set(value) - cls.__dataclass_fields__.keys():
            raise ValueError("universe.query_invalid")
        return cls(**value)

    def to_dict(self):
        return asdict(self)


@dataclass(frozen=True, slots=True)
class UniversePin:
    __semantic_type_id__ = "data.universe_pin"
    space_id: str
    snapshot_id: str
    content_sha256: str
    basis_sha256: str
    kind: str
    scope: str

    def __post_init__(self):
        if (not self.space_id or self.kind not in ("integration", "derivation")
                or not re.fullmatch("s[a-f0-9]{32}", self.snapshot_id)
                or not re.fullmatch("[a-f0-9]{64}", self.content_sha256)
                or not re.fullmatch("[a-f0-9]{64}", self.basis_sha256)
                or not isinstance(self.scope, str) or not self.scope):
            raise ValueError("universe.pin_invalid")

    def to_dict(self):
        return asdict(self)


@dataclass(frozen=True, slots=True)
class UniverseSlice:
    __semantic_type_id__ = "data.universe_slice"
    snapshot_id: str
    content_sha256: str
    basis: Mapping
    rows: tuple[Mapping, ...]
    next_cursor: str
    query: SliceQuery
    proof: str
    space_id: str

    def __post_init__(self):
        if (not isinstance(self.query, SliceQuery) or not isinstance(self.basis, Mapping)
                or not isinstance(self.basis.get("scope"), str) or not self.basis["scope"]
                or not self.space_id or not re.fullmatch("s[a-f0-9]{32}", self.snapshot_id)
                or not re.fullmatch("[a-f0-9]{64}", self.content_sha256)
                or not re.fullmatch("[a-f0-9]{64}", self.proof)
                or len(self.rows) > self.query.page_size or any(not isinstance(row, Mapping) for row in self.rows)
                or not isinstance(self.next_cursor, str) or len(self.next_cursor) > 32768):
            raise ValueError("universe.slice_invalid")
        object.__setattr__(self, "basis", immutable(self.basis))
        object.__setattr__(self, "rows", tuple(immutable(row) for row in self.rows))

    @property
    def scope(self):
        return self.basis["scope"]

    def to_dict(self):
        return json.loads(canonical_manifest_bytes(dict(
            snapshot_id=self.snapshot_id, content_sha256=self.content_sha256,
            basis=self.basis, rows=self.rows, next_cursor=self.next_cursor,
            query=self.query.to_dict(), proof=self.proof, space_id=self.space_id,
            scope=self.scope, kind="slice")))
