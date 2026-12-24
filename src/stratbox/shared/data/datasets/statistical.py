"""Portable statistical rows, their explicit kind and admissible record layouts."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date, datetime
from decimal import Decimal

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.datasets.coverage import StatisticalCoverage, identifiers
from stratbox.shared.data.harmonisation.proof import PropertyReceipt, exact, positive_scale
from stratbox.shared.errors import StratboxValueError


KINDS = ('native', 'enriched', 'aligned', 'derived')


def _payload(value):
    """Own nested source cells. Reject mutable objects and inexact numbers."""
    frozen = immutable(value)
    pending = [frozen]
    while pending:
        item = pending.pop()
        if isinstance(item, Mapping):
            if any(type(name) is not str or not name.strip() for name in item):
                raise StratboxValueError('statistics.invalid_row')
            pending.extend(item.values())
        elif type(item) is tuple:
            pending.extend(item)
        elif item is not None and type(item) not in (str, bool, bytes, date, datetime) and not exact(item):
            raise StratboxValueError('statistics.invalid_row')
    return frozen


def _check_row(row, kind, key):
    required = {'value', 'value_status', 'period', 'unit', 'scale', 'evidence_ref', *key}
    if not isinstance(row, Mapping) or not required <= row.keys():
        raise StratboxValueError('statistics.invalid_row')
    for name in ('unit', 'evidence_ref', 'value_status'):
        identifiers((row[name],))
    period = row['period']
    endpoints = period if type(period) is tuple else (period,)
    if (len(endpoints) != (2 if type(period) is tuple else 1)
            or any(type(day) is not date and (type(day) is not str or not day.strip()) for day in endpoints)
            or len(endpoints) == 2 and (type(endpoints[0]) is not type(endpoints[1])
                                        or endpoints[0] > endpoints[1])):
        raise StratboxValueError('statistics.invalid_row')
    positive_scale(row['scale'])
    status, value = row['value_status'], row['value']
    if status in ('reported', 'derived'):
        if (status == 'derived') != (kind == 'derived'):
            raise StratboxValueError('statistics.kind_mismatch')
        if not exact(value):
            raise StratboxValueError('statistics.invalid_quantity')
    elif value is not None:
        raise StratboxValueError('statistics.invalid_quantity')
    if kind != 'derived' and 'raw_token' not in row:
        raise StratboxValueError('statistics.invalid_row')
    if any(row[name] is None or row[name] == '' for name in key):
        raise StratboxValueError('statistics.invalid_row')


@dataclass(frozen=True, slots=True)
class RecordProfile:
    """Source-approved column order and the promise made by its inverse."""
    __semantic_type_id__ = 'statistics.record_profile'
    id: str
    kind: str
    schema: str
    order: tuple[str, ...]
    key: tuple[str, ...]
    projected_roles: tuple[str, ...]
    status_encoding: str
    evidence_requirements: tuple[str, ...]
    writer: str
    inverse: str
    loss_policy: str
    eligible_uses: tuple[str, ...]
    wide: tuple = field(default=(), kw_only=True)
    formulas: tuple = field(default=(), kw_only=True)

    def __post_init__(self):
        for name in ('id', 'schema', 'status_encoding', 'writer', 'inverse'):
            identifiers((getattr(self, name),))
        for name in ('order', 'key', 'projected_roles', 'evidence_requirements', 'eligible_uses'):
            object.__setattr__(self, name, identifiers(getattr(self, name),
                                                       required=name in ('order', 'key', 'eligible_uses')))
        object.__setattr__(self, 'wide', _payload(self.wide))
        object.__setattr__(self, 'formulas', _payload(self.formulas))
        if (self.kind not in KINDS or self.loss_policy not in ('exact', 'projection')
                or not set(self.key) <= set(self.order)):
            raise StratboxValueError('statistics.profile_invalid')

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True, slots=True)
class StatisticalTable:
    """One occurrence, with immutable native rows or explicit calculated rows.

    An addition is a side column in row order. Its receipt covers this exact
    native basis and selection. Requalification never edits the native row.
    """
    __semantic_type_id__ = 'statistics.table'
    kind: str
    series: str
    issue: str
    edition: str
    table: str
    rows: tuple[Mapping[str, object], ...]
    key: tuple[str, ...]
    coverage: StatisticalCoverage
    origin: str = field(kw_only=True)
    method: str = field(kw_only=True)
    definition: str = field(kw_only=True)
    parents: tuple[str, ...] = field(default=(), kw_only=True)
    receipts: tuple[PropertyReceipt, ...] = field(default=(), kw_only=True)
    semantics: Mapping[str, object] = field(default_factory=dict, kw_only=True)
    native_identity: str = field(default='', kw_only=True)
    additions: Mapping[str, tuple] = field(default_factory=dict, kw_only=True)

    def __post_init__(self):
        if type(self) is not StatisticalTable or self.kind not in KINDS:
            raise StratboxValueError('statistics.kind_mismatch')
        for name in ('series', 'issue', 'edition', 'table', 'origin', 'method', 'definition'):
            identifiers((getattr(self, name),))
        if (type(self.coverage) is not StatisticalCoverage or type(self.rows) not in (tuple, list)
                or not isinstance(self.semantics, Mapping) or not isinstance(self.additions, Mapping)
                or type(self.receipts) not in (tuple, list) or type(self.native_identity) is not str):
            raise StratboxValueError('statistics.invalid_row')
        object.__setattr__(self, 'key', identifiers(self.key, required=True))
        object.__setattr__(self, 'parents', identifiers(self.parents))
        if (self.kind == 'derived') != bool(self.parents):
            raise StratboxValueError('statistics.kind_mismatch')
        object.__setattr__(self, 'semantics', _payload(self.semantics))
        object.__setattr__(self, 'rows', tuple(_payload(row) for row in self.rows))
        object.__setattr__(self, 'receipts', tuple(self.receipts))
        object.__setattr__(self, 'additions', _payload(self.additions))
        if not self.rows and self.coverage.observed:
            raise StratboxValueError('statistics.coverage_conflict')
        seen = set()
        for row in self.rows:
            _check_row(row, self.kind, self.key)
            coordinate = tuple(row[name] for name in self.key)
            if any(type(item) not in (str, int, date, datetime, tuple, Decimal) for item in coordinate):
                raise StratboxValueError('statistics.invalid_row')
            try:
                if coordinate in seen:
                    raise StratboxValueError('statistics.duplicate_coordinate')
                seen.add(coordinate)
            except TypeError as error:
                raise StratboxValueError('statistics.invalid_row') from error
        self._verify_properties()

    def _verify_properties(self):
        if self.kind in ('native', 'derived'):
            if self.receipts or self.additions or self.native_identity:
                raise StratboxValueError('statistics.kind_mismatch')
            return
        if not self.native_identity:
            raise StratboxValueError('statistics.native_basis_required')
        if (not self.receipts or any(type(item) is not PropertyReceipt for item in self.receipts)
                or ('comparable' in self.additions) != (self.kind == 'aligned')):
            raise StratboxValueError('statistics.receipt_mismatch')
        native = replace(self, kind='native', receipts=(), native_identity='', additions={})
        if native.identity != self.native_identity:
            raise StratboxValueError('statistics.receipt_mismatch')
        evidence = {}
        coverage_id = self.coverage.identity
        for item in self.receipts:
            column = self.additions.get(item.property_id)
            if (item.native_identity != self.native_identity or item.subset != self.coverage.scope
                    or item.coverage_identity != coverage_id or type(column) is not tuple
                    or len(column) != len(self.rows) or item.output_identity != fingerprint(column)
                    or item.property_id in evidence or any(evidence.get(name) != digest
                        for name, digest in item.prerequisites.items())):
                raise StratboxValueError('statistics.receipt_mismatch')
            evidence[item.property_id] = item.identity
        if evidence.keys() != self.additions.keys():
            raise StratboxValueError('statistics.receipt_mismatch')

    @property
    def properties(self):
        return tuple(receipt.property_id for receipt in self.receipts)

    @property
    def source_uses(self):
        """Bind native and aligned records to the same admitted occurrence, including archive inputs."""
        from stratbox.shared.data.source_context import SourceCoordinate, SourceUse

        # A plain origin label cannot qualify a table as identified source evidence.
        if self.kind == 'derived' or len(self.origin) != 64 or set(self.origin) - set('0123456789abcdef'):
            return ()
        coordinate = SourceCoordinate(source_id=self.series, issue_id=self.issue,
                                      semantic_identity=self.native_identity or self.identity)
        return (SourceUse(coordinate, qualification='identified', evidence_ref=self.origin),)

    @property
    def source_id(self):
        return self.series

    @property
    def issue_id(self):
        return self.issue

    @property
    def identity(self):
        return fingerprint(self)
