"""Pure method applicability over explicit operand semantics.

Absent science yields an unknown assessment. Numeric-only arithmetic is an
explicit profile and supplies no publisher or economic comparability claim.
"""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from decimal import Decimal
import calendar
import re

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.codecs.immutable import immutable
from stratbox.shared.data.observations import PeriodRef
from stratbox.shared.data.qualifications.models import QualificationAssessment, QualificationFinding, ScopeRef
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class OperandSemantics:
    __semantic_type_id__ = 'data.operand_semantics'
    metric: str | None = None
    quantity_kind: str | None = None
    unit: str | None = None
    scale: Decimal | None = None
    period: PeriodRef | None = None
    frequency: str | None = None
    basis: str | None = None
    subject_namespace: str | None = None
    subject: str | None = None
    dimensions: Mapping[str, object] | None = None
    perimeter: str | None = None
    definition_identity: str | None = None
    methodology_identity: str | None = None
    reference_identity: str | None = None
    value_status: str | None = None
    coverage_status: str | None = None
    assumptions: tuple[str, ...] = ()

    def __post_init__(self):
        for name in ('metric', 'quantity_kind', 'unit', 'frequency', 'basis', 'subject_namespace',
                     'subject', 'perimeter', 'definition_identity', 'methodology_identity',
                     'reference_identity', 'value_status', 'coverage_status'):
            value = getattr(self, name)
            if value is not None and (not isinstance(value, str) or not value or len(value) > 4096):
                raise StratboxValueError('qualification.operand_invalid')
        if self.scale is not None and (type(self.scale) is not Decimal or not self.scale.is_finite() or self.scale <= 0):
            raise StratboxValueError('qualification.operand_scale_invalid')
        if self.period is not None:
            if not isinstance(self.period, PeriodRef):
                raise StratboxValueError('qualification.operand_period_invalid')
            points = (self.period.start, self.period.end) if self.period.kind == 'interval' else (self.period.as_of,)
            if any(type(point) is not date for point in points):
                raise StratboxValueError('qualification.operand_period_invalid')
        if self.dimensions is not None:
            if not isinstance(self.dimensions, Mapping) or len(self.dimensions) > 100:
                raise StratboxValueError('qualification.operand_dimensions_invalid')
            object.__setattr__(self, 'dimensions', immutable(self.dimensions))
        if (not isinstance(self.assumptions, tuple) or len(self.assumptions) > 100
                or len(set(self.assumptions)) != len(self.assumptions)
                or any(not isinstance(value, str) or not value for value in self.assumptions)):
            raise StratboxValueError('qualification.operand_assumptions_invalid')

    @property
    def identity(self):
        return fingerprint(self)


def _date(value):
    if type(value) is date:
        return value
    return date.fromisoformat(value) if isinstance(value, str) else None


def _period(row):
    value = row.get('period')
    if isinstance(value, PeriodRef):
        return value
    kind = row.get('period_kind')
    try:
        if kind in {'capture', 'as_of'}:
            point = _date(value)
            return PeriodRef(kind, as_of=point) if point is not None else None
        if kind == 'interval':
            start, end = row.get('period_start'), row.get('period_end')
            if isinstance(value, tuple) and len(value) == 2:
                start, end = value
            if start is not None and end is not None:
                return PeriodRef(kind, start=_date(start), end=_date(end))
            if facts_basis := row.get('basis', row.get('value_basis')):
                if facts_basis in {'ytd', 'cumulative'}:
                    return None
            if isinstance(value, str) and re.fullmatch(r'\d{4}-\d{2}', value):
                year, month = map(int, value.split('-'))
                # A monthly interval is explicit. Accumulation basis remains a
                # separate dimension and is never inferred from this label.
                return PeriodRef(kind, start=date(year, month, 1), end=date(year, month, calendar.monthrange(year, month)[1]))
            if isinstance(value, str) and re.fullmatch(r'\d{4}-Q[1-4]', value):
                year, quarter = int(value[:4]), int(value[-1])
                month = quarter * 3
                return PeriodRef(kind, start=date(year, month - 2, 1), end=date(year, month, calendar.monthrange(year, month)[1]))
    except (TypeError, ValueError):
        return None
    return None


def operand_semantics(row, semantics=None):
    """Read explicit row facts and declared dataset facts without defaults."""
    if not isinstance(row, Mapping) or semantics is not None and not isinstance(semantics, Mapping):
        raise StratboxValueError('qualification.operand_row_required')
    facts = {**(semantics or {}), **row}
    scale = facts.get('scale')
    if scale is not None:
        try:
            if type(scale) is bool:
                raise ValueError
            scale = Decimal(str(scale))
        except (ValueError, TypeError, ArithmeticError):
            raise StratboxValueError('qualification.operand_scale_invalid') from None
    axes = ('legal_kind', 'currency', 'portfolio', 'activity', 'bank', 'sex', 'age')
    dimensions = facts.get('dimensions')
    if dimensions is not None and not isinstance(dimensions, Mapping):
        try:
            dimensions = dict(dimensions)
        except (TypeError, ValueError):
            raise StratboxValueError('qualification.operand_dimensions_invalid') from None
    if dimensions is not None or any(key in facts for key in axes):
        dimensions = {**(dimensions or {}), **{key: facts[key] for key in axes if key in facts}}
    return OperandSemantics(
        facts.get('metric'), facts.get('measure_kind', facts.get('quantity_kind')), facts.get('unit'), scale,
        _period(facts), facts.get('frequency'), facts.get('basis', facts.get('value_basis')),
        facts.get('subject_namespace'), facts.get('subject'), dimensions, facts.get('perimeter'),
        facts.get('definition_identity', facts.get('definition_id')),
        facts.get('methodology_identity'), facts.get('reference_identity'),
        facts.get('value_status'), facts.get('coverage_status'), tuple(facts.get('assumptions', ())))


def assess_comparability(operands, *, scope=None, numeric_only=False, permitted_assumptions=(),
                         same_period=False, same_metric=True, same_window=False):
    return _assess('compare', operands, scope=scope, numeric_only=numeric_only,
                   permitted_assumptions=permitted_assumptions, same_period=same_period,
                   same_metric=same_metric, same_window=same_window)


def assess_applicability(method, operands, *, scope=None, numeric_only=False, permitted_assumptions=(), same_window=False):
    if method not in {'change', 'flow', 'index', 'ratio', 'formula', 'aggregate'}:
        raise StratboxValueError('qualification.method_unsupported')
    return _assess(method, operands, scope=scope, numeric_only=numeric_only,
                   permitted_assumptions=permitted_assumptions,
                   same_period=method in {'ratio', 'formula', 'aggregate'},
                   same_metric=method not in {'ratio', 'formula'}, same_window=same_window)


def _assess(method, operands, *, scope, numeric_only, permitted_assumptions, same_period, same_metric, same_window):
    if not isinstance(operands, (tuple, list)) or not 1 <= len(operands) <= 10000:
        raise StratboxValueError('qualification.operands_invalid')
    operands = tuple(operands)
    if (not operands or len(operands) > 10000 or any(not isinstance(item, OperandSemantics) for item in operands)
            or type(numeric_only) is not bool):
        raise StratboxValueError('qualification.operands_invalid')
    if scope is None:
        scope = ScopeRef('operands', fingerprint(tuple(item.identity for item in operands)))
    if not isinstance(scope, ScopeRef):
        raise StratboxValueError('qualification.scope_invalid')
    permitted = set(permitted_assumptions)
    findings = []
    def add(dimension, outcome, code):
        finding = QualificationFinding(dimension, outcome, 'qualification.' + code)
        if finding not in findings:
            findings.append(finding)
    def equal(name, required=True):
        values = [getattr(item, name) for item in operands]
        present = [value for value in values if value is not None]
        if present and any(value != present[0] for value in present[1:]):
            add(name, 'fail', name + '_mismatch')
        elif required and len(present) != len(values):
            add(name, 'unknown', name + '_unknown')
    assumptions = tuple(sorted({value for item in operands for value in item.assumptions}))
    for item in operands:
        if item.value_status in {'withheld', 'missing', 'blank', 'dash', 'suppressed', 'not_applicable', 'undefined'}:
            add('value_status', 'fail', 'numeric_status_required')
        elif item.value_status is None:
            add('value_status', 'unknown', 'value_status_unknown')
        elif item.value_status == 'reconstructed' and not item.assumptions:
            add('value_status', 'unknown', 'reconstruction_proof_required')
        if item.coverage_status in {'partial', 'conflicted'}:
            add('coverage', 'conflicted' if item.coverage_status == 'conflicted' else 'fail', 'coverage_' + item.coverage_status)
    if not numeric_only:
        for name in ('quantity_kind', 'unit', 'scale', 'subject', 'perimeter'):
            equal(name)
        # Namespace, definitions and reference editions have independent
        # identities. Missing facts cannot be replaced with equality of None.
        for name in ('subject_namespace', 'methodology_identity', 'reference_identity'):
            equal(name)
        if same_metric:
            equal('definition_identity')
        elif any(item.definition_identity is None for item in operands):
            add('definition_identity', 'unknown', 'definition_identity_unknown')
        equal('dimensions')
        equal('basis', required=any(item.quantity_kind == 'flow' for item in operands))
        equal('frequency', required=method in {'change', 'flow'})
        if same_metric:
            equal('metric')
        if any(item.period is None for item in operands):
            add('period', 'unknown', 'period_unknown')
        else:
            periods = [item.period for item in operands]
            if len({item.kind for item in periods}) != 1:
                add('period', 'fail', 'period_kind_mismatch')
            elif same_period and len(set(periods)) != 1:
                add('period', 'fail', 'period_mismatch')
            elif method in {'change', 'flow'} and len(periods) > 1:
                points = [item.as_of if item.as_of is not None else item.end for item in periods]
                if any(a >= b for a, b in zip(points, points[1:])):
                    add('period', 'fail', 'period_order_invalid')
            if same_window and len(periods) > 1:
                windows = [(item.start.month, item.start.day, item.end.month, item.end.day)
                           for item in periods if item.kind == 'interval']
                if len(windows) != len(periods) or len(set(windows)) != 1:
                    add('period', 'fail', 'accumulation_window_mismatch')
        if method == 'flow' and any(item.quantity_kind != 'flow' or item.basis not in {'ytd', 'cumulative'} for item in operands):
            add('quantity_kind', 'fail', 'cumulative_flow_required')
        if method == 'flow' and all(item.period is not None for item in operands):
            periods = [item.period for item in operands]
            if any(item.kind != 'interval' for item in periods):
                add('period', 'fail', 'cumulative_interval_required')
            elif len({item.start for item in periods}) != 1:
                add('period', 'fail', 'accumulation_start_mismatch')
            elif any(operand.basis == 'ytd' and period.start != date(period.end.year, 1, 1)
                     for operand, period in zip(operands, periods)):
                add('period', 'fail', 'accumulation_start_mismatch')
        if method == 'index' and any(item.quantity_kind != 'index' for item in operands):
            add('quantity_kind', 'fail', 'index_required')
        if method == 'aggregate':
            # Aggregation needs a separately admitted disjointness/coverage
            # proof; compatible labels alone cannot prove this relation.
            add('aggregation', 'unknown', 'disjoint_coverage_proof_required')
    if assumptions and not set(assumptions) <= permitted:
        add('assumptions', 'fail', 'assumptions_not_admitted')
    outcomes = {item.outcome for item in findings}
    outcome = ('conflicted' if 'conflicted' in outcomes else 'fail' if 'fail' in outcomes
               else 'unknown' if 'unknown' in outcomes else 'conditional' if assumptions else 'pass')
    return QualificationAssessment(method, scope, tuple(item.identity for item in operands), outcome,
                                   tuple(findings), assumptions)
