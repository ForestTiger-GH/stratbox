"""Datasets models semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxTypeError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.assessment import Assessment
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable




@dataclass(frozen=True)
class SourceDataset:
    __semantic_type_id__ = 'data.source_dataset'
    source_id: str
    rows: tuple[Mapping[str, object], ...]
    semantics: Mapping[str, object] = field(default_factory=dict)
    issue_id: str = ""
    lineage: tuple[object, ...] = ()
    assessment: Assessment = Assessment()
    native: object = None
    source_uses: tuple[object, ...] = ()
    validation_certificates: tuple[object, ...] = ()
    history_membership: object | None = None

    def __post_init__(self):
        object.__setattr__(self, "rows", tuple(immutable(row) for row in self.rows))
        object.__setattr__(self, "semantics", immutable(self.semantics))
        from stratbox.shared.data.source_context import SourceUse
        if any(not isinstance(item, SourceUse) for item in self.source_uses):
            raise StratboxTypeError("source.typed_uses_required")
        object.__setattr__(self, "source_uses", tuple(self.source_uses))
        object.__setattr__(self, "validation_certificates", tuple(self.validation_certificates))

    @property
    def identity(self):
        return fingerprint(self)


@dataclass(frozen=True)
class IntegratedDataset(SourceDataset):
    __semantic_type_id__ = 'data.integrated_dataset'
    pass


@dataclass(frozen=True)
class DerivedDataset(SourceDataset):
    __semantic_type_id__ = 'data.derived_dataset'
    pass


@dataclass(frozen=True)
class SnapshotRef:
    __semantic_type_id__ = 'data.snapshot_ref'
    snapshot_id: str
    provider_id: str
    identity: str
    provider_scope: str | None = None


def dataset_kind(value):
    """Classify a statistical port by explicit evidence, never by inheritance.

    Prior integrated datasets lack property receipts. An integrated value is
    therefore its own category until a reviewed adapter supplies those proofs.
    """
    from stratbox.shared.data.datasets.statistical import StatisticalTable
    if type(value) is StatisticalTable:
        return value.kind
    if type(value) is SourceDataset:
        return 'native'
    if type(value) is DerivedDataset:
        return 'derived'
    if type(value) is IntegratedDataset:
        return 'integrated'
    return None
