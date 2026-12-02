"""Exact scoped claims and pure operand qualification; no authority by flags."""
from .models import (
    QUALIFICATION_KINDS, QUALIFICATION_OUTCOMES, ScopeRef, RuleRef, RuleDefinition,
    QualificationSubject, QualificationClaim, QualificationRequirement,
    QualificationFinding, QualificationAssessment,
)
from .operands import OperandSemantics, operand_semantics, assess_comparability, assess_applicability
from .relations import OperandRole, RatioSignature, assess_ratio


def qualification_types():
    return (ScopeRef, RuleRef, RuleDefinition, QualificationSubject, QualificationClaim,
            QualificationRequirement, QualificationFinding, QualificationAssessment, OperandSemantics,
            OperandRole, RatioSignature)
