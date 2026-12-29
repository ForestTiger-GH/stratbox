"""Declared validation binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_VALIDATION_VALIDATE = (
    ErrorRef('fns.count_invalid'),
    ErrorRef('fns.duplicate_semantic_grain'),
    ErrorRef('fns.source_mismatch'),
)
