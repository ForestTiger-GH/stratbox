"""Declared validation binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_TABLES_VALIDATE = (
    ErrorRef('rosstat.dataset_source_conflict'),
    ErrorRef('rosstat.duplicate_semantic_key'),
    ErrorRef('rosstat.index_unit_invalid'),
    ErrorRef('rosstat.population_stock_semantics_required'),
    ErrorRef('rosstat.unresolved_semantics'),
)
