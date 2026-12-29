"""Declared validation binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_BUDGET_VALIDATE = (
    ErrorRef('minfin.dataset.budget_balance_inconsistent'),
    ErrorRef('minfin.dataset.duplicate_semantic_grain'),
    ErrorRef('minfin.dataset.fund_balance_invalid'),
    ErrorRef('minfin.dataset.period_basis_mismatch'),
    ErrorRef('minfin.dataset.reviewed_unit_mismatch'),
    ErrorRef('minfin.dataset.source_mismatch'),
)

METHODS_DOCUMENTS_VALIDATE = (
    ErrorRef('minfin.document.duplicate_semantic_grain'),
    ErrorRef('minfin.document.semantic_basis_invalid'),
    ErrorRef('minfin.document.source_mismatch'),
)
