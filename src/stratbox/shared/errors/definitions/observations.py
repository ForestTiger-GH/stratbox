"""Canonical observations failure definitions."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('observations.datasets_required', ErrorCategory.SEMANTIC, 'Datasets required', 'The datasets required condition is established by observations_merge when not datasets or any((not isinstance(item, SourceDataset) for item in datasets)).', 'stratbox.shared.data.datasets.operations'),
    ErrorDefinition('observations.duplicate_grain', ErrorCategory.SEMANTIC, 'Duplicate grain', 'The duplicate grain condition is established by observations_validate when key in keys.', 'stratbox.shared.data.datasets.operations', context_schema={'subject': ContextField('reference')}),
    ErrorDefinition('observations.semantic_mismatch', ErrorCategory.SEMANTIC, 'Semantic mismatch', 'The semantic mismatch condition is established by _compatible when any((stable_semantics(dataset) != semantics for dataset in datasets[1:])).', 'stratbox.shared.data.history.ledger'),
    ErrorDefinition('observations.source_mismatch', ErrorCategory.SEMANTIC, 'Source mismatch', 'The source mismatch condition is established by _compatible when len(sources) > 1 and (not allow_cross_source).', 'stratbox.shared.data.history.ledger'),
)
