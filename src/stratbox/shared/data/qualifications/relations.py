"""Explicit operand roles for scientifically meaningful dimensional ratios."""
from __future__ import annotations

from dataclasses import dataclass, replace
from decimal import Decimal

from stratbox.shared.data.codecs.identity import fingerprint
from stratbox.shared.data.qualifications.models import QualificationFinding, ScopeRef
from stratbox.shared.data.qualifications.operands import OperandSemantics, assess_applicability
from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class OperandRole:
    __semantic_type_id__ = 'data.operand_role'
    metric: str
    quantity_kind: str
    unit: str
    scale: Decimal = Decimal(1)

    def __post_init__(self):
        if (any(not isinstance(value, str) or not 1 <= len(value) <= 4096
                for value in (self.metric, self.quantity_kind, self.unit))
                or type(self.scale) is not Decimal or not self.scale.is_finite() or self.scale <= 0):
            raise StratboxValueError('qualification.operand_invalid')


@dataclass(frozen=True, slots=True)
class RatioSignature:
    """Two exact roles; temporal, population and reference checks remain strict."""
    __semantic_type_id__ = 'data.ratio_signature'
    id: str
    numerator: OperandRole
    denominator: OperandRole
    output_unit: str
    output_quantity_kind: str = 'ratio'
    output_scale: Decimal = Decimal(1)
    multiplier: Decimal = Decimal(1)

    def __post_init__(self):
        if (any(not isinstance(value, str) or not 1 <= len(value) <= 4096
                for value in (self.id, self.output_unit, self.output_quantity_kind))
                or not isinstance(self.numerator, OperandRole)
                or not isinstance(self.denominator, OperandRole)
                or type(self.output_scale) is not Decimal or not self.output_scale.is_finite() or self.output_scale <= 0
                or type(self.multiplier) is not Decimal or not self.multiplier.is_finite()):
            raise StratboxValueError('qualification.operand_invalid')

    @property
    def identity(self):
        return fingerprint(self)


def assess_ratio(signature, operands, *, permitted_assumptions=()):
    """Admit differing dimensions only through the exact declared roles."""
    if (not isinstance(signature, RatioSignature) or not isinstance(operands, (tuple, list))
            or len(operands) != 2 or any(not isinstance(value, OperandSemantics) for value in operands)):
        raise StratboxValueError('qualification.operands_invalid')
    findings = []
    for operand, role in zip(operands, (signature.numerator, signature.denominator)):
        for field in ('metric', 'quantity_kind', 'unit', 'scale'):
            actual = getattr(operand, field)
            if actual is None:
                findings.append(QualificationFinding(field, 'unknown', 'qualification.' + field + '_unknown'))
            elif actual != getattr(role, field):
                findings.append(QualificationFinding(field, 'fail', 'qualification.' + field + '_mismatch'))
    # Role validation establishes only these three differences. All population,
    # time, basis, definition, methodology and reference checks still run.
    normalized = tuple(replace(value, quantity_kind=signature.numerator.quantity_kind,
        unit=signature.numerator.unit, scale=signature.numerator.scale) for value in operands)
    scope = ScopeRef('ratio_signature', fingerprint((signature.identity, tuple(value.identity for value in operands))))
    assessed = assess_applicability('ratio', normalized, scope=scope,
        permitted_assumptions=permitted_assumptions)
    findings = tuple(dict.fromkeys((*assessed.findings, *findings)))
    outcomes = {value.outcome for value in findings}
    outcome = ('conflicted' if 'conflicted' in outcomes else 'fail' if 'fail' in outcomes
        else 'unknown' if 'unknown' in outcomes else 'conditional' if assessed.assumptions else 'pass')
    return replace(assessed, operand_identities=tuple(value.identity for value in operands),
        findings=findings, outcome=outcome)
