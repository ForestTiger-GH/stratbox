"""History policy semantic contracts."""
from __future__ import annotations
from stratbox.shared.errors import StratboxValueError

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, is_dataclass, replace
from datetime import date, datetime, timezone
from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.history.models import HistoryExpectation
from stratbox.shared.data.history.models import HistoryLimits
from stratbox.shared.data.history.models import _tokens

@dataclass(frozen=True, slots=True)
class RevisionRule:
    """Publisher-qualified revision scope and ordering competence."""
    __semantic_type_id__ = 'data.revision_rule'
    id: str
    source_id: str
    scope: str = 'asset'
    ordering: str = 'unknown'
    status: str = 'unknown'
    evidence_ref: str | None = None

    def __post_init__(self):
        if any(type(value) is not str or not value or len(value) > 4096 for value in (self.id, self.source_id)):
            raise StratboxValueError('history.revision_rule_invalid')
        if (self.scope not in {'asset', 'issue'} or self.ordering not in {'unknown', 'explicit', 'published_at', 'observed_current'}
                or self.status not in {'unknown', 'qualified'}):
            raise StratboxValueError('history.revision_rule_invalid')
        if self.evidence_ref is not None and (type(self.evidence_ref) is not str or not self.evidence_ref):
            raise StratboxValueError('history.revision_rule_evidence_invalid')
        if self.status == 'qualified' and (not self.evidence_ref or self.ordering == 'unknown'):
            raise StratboxValueError('history.revision_rule_evidence_required')

    @property
    def identity(self):
        return fingerprint(self)




@dataclass(frozen=True, slots=True)
class RevisionPolicy:
    __semantic_type_id__ = 'data.revision_policy'
    __semantic_schema__ = 2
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
    mode: str = 'explicit_order'
    knowledge_cut: object | None = None
    knowledge_history_closed: bool = False
    publication_cutoff: date | datetime | None = None
    pinned_revisions: tuple[str, ...] = ()
    rule: RevisionRule | None = None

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
        if self.conflicts != "reject" and self.mode == 'explicit_order' and (not order or not self.ordering_basis):
            raise StratboxValueError("history.revision_order_required")
        if self.as_of is not None and (not self.ordering_basis or self.as_of not in order):
            raise StratboxValueError("history.as_of_order_required")
        if type(self.allow_cross_source) is not bool or type(self.max_rows) is not int or not 1 <= self.max_rows <= 10000000:
            raise StratboxValueError("history.policy_limit_invalid")
        from stratbox.shared.data.lifecycle import KnowledgeCut
        if self.mode not in {'explicit_order', 'latest_qualified', 'as_known_at', 'as_published_at', 'pinned_exact'}:
            raise StratboxValueError('history.revision_mode_invalid')
        if type(self.knowledge_history_closed) is not bool:
            raise StratboxValueError('history.knowledge_closure_invalid')
        if self.knowledge_cut is not None and not isinstance(self.knowledge_cut, KnowledgeCut):
            raise StratboxValueError('history.knowledge_cut_required')
        if self.mode == 'as_known_at' and (self.knowledge_cut is None or not self.knowledge_history_closed
                or self.knowledge_cut.retained_floor != 0):
            raise StratboxValueError('history.knowledge_history_incomplete')
        if self.publication_cutoff is not None and type(self.publication_cutoff) not in {date, datetime}:
            raise StratboxValueError('history.publication_cutoff_invalid')
        if isinstance(self.publication_cutoff, datetime):
            if self.publication_cutoff.tzinfo is None or self.publication_cutoff.utcoffset() is None:
                raise StratboxValueError('history.aware_time_required')
            object.__setattr__(self, 'publication_cutoff', self.publication_cutoff.astimezone(timezone.utc))
        if self.mode == 'as_published_at' and self.publication_cutoff is None:
            raise StratboxValueError('history.publication_cutoff_required')
        object.__setattr__(self, 'pinned_revisions', _tokens(self.pinned_revisions, 'history.pinned_revisions_invalid'))
        if self.mode == 'pinned_exact' and not self.pinned_revisions:
            raise StratboxValueError('history.pinned_revisions_required')
        if self.rule is not None and (not isinstance(self.rule, RevisionRule) or self.rule.status != 'qualified'):
            raise StratboxValueError('history.qualified_revision_rule_required')

    @property
    def identity(self):
        return fingerprint(self)


def revision_policy(value):
    if isinstance(value, RevisionPolicy):
        return value
    if not isinstance(value, Mapping) or set(value) - {f.name for f in fields(RevisionPolicy)}:
        raise StratboxValueError("history.typed_policy_required")
    return RevisionPolicy(**value)
