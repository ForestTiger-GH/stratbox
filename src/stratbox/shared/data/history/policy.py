"""History policy semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history.models import HistoryExpectation
from stratbox.shared.data.history.models import HistoryLimits
from stratbox.shared.data.history.models import _tokens




@dataclass(frozen=True, slots=True)
class RevisionPolicy:
    __semantic_type_id__ = 'data.revision_policy'
    grain: tuple[str, ...] = ()
    equal_duplicates: str = "coalesce"
    conflicts: str = "reject"
    ordered_issues: tuple[str, ...] = ()
    ordering_basis: str | None = None
    as_of: str | None = None
    expected_issues: tuple[str, ...] = ()
    allow_cross_source: bool = False
    max_rows: int = 1000000
    ordered_revisions: tuple[str, ...] = ()
    expected_members: tuple[HistoryExpectation, ...] = ()
    limits: HistoryLimits = HistoryLimits()
    provenance_fields: tuple[str, ...] = ("source_issue", "source_issue_id", "source_row", "source_cell",
        "source_locator", "evidence", "evidence_ref", "lineage")

    def __post_init__(self):
        for name in ("grain", "ordered_issues", "ordered_revisions", "expected_issues", "provenance_fields"):
            object.__setattr__(self, name, _tokens(getattr(self, name), "history.policy_members_invalid"))
        if set(self.provenance_fields) & {"period", "metric", "subject", "subject_namespace", "unit", "scale",
                "value", "value_status", "perimeter", "measure_kind", "frequency", "period_kind", "basis",
                "value_basis", "dimensions", "legal_kind", "currency", "portfolio", "activity", "bank", "sex", "age",
                *self.grain}:
            raise StratboxValueError("history.economic_field_is_not_provenance")
        if isinstance(self.limits, Mapping):
            object.__setattr__(self, "limits", HistoryLimits(**self.limits))
        if not isinstance(self.limits, HistoryLimits):
            raise StratboxValueError("history.typed_limits_required")
        expected = tuple(HistoryExpectation(**value) if isinstance(value, Mapping) else value for value in self.expected_members)
        if any(not isinstance(value, HistoryExpectation) for value in expected):
            raise StratboxValueError("history.expectation_invalid")
        object.__setattr__(self, "expected_members", expected)
        if self.ordered_issues and self.ordered_revisions:
            raise StratboxValueError("history.single_order_basis_required")
        order = self.ordered_revisions or self.ordered_issues
        if self.equal_duplicates not in {"coalesce", "reject"} or self.conflicts not in {"reject", "latest", "earliest"}:
            raise StratboxValueError("history.revision_policy_invalid")
        if self.conflicts != "reject" and (not order or not self.ordering_basis):
            raise StratboxValueError("history.revision_order_required")
        if self.as_of is not None and (not self.ordering_basis or self.as_of not in order):
            raise StratboxValueError("history.as_of_order_required")
        if type(self.allow_cross_source) is not bool or type(self.max_rows) is not int or not 1 <= self.max_rows <= 10000000:
            raise StratboxValueError("history.policy_limit_invalid")

    @property
    def identity(self):
        return fingerprint(self)


def revision_policy(value):
    if isinstance(value, RevisionPolicy):
        return value
    if not isinstance(value, Mapping) or set(value) - {f.name for f in fields(RevisionPolicy)}:
        raise StratboxValueError("history.typed_policy_required")
    return RevisionPolicy(**value)
