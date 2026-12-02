"""Declared validation binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_TABLES_VALIDATE = (
    ErrorRef('frg.dataset_source_conflict'),
    ErrorRef('frg.duplicate_semantic_key'),
)
