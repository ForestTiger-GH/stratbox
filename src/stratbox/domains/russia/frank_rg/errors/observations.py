"""frank rg observations failure concepts."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('frg.dataset_source_conflict', ErrorCategory.SEMANTIC, 'Dataset source conflict', 'The dataset source conflict condition is established by validate when not isinstance(dataset, SourceDataset) or dataset.source_id != settings.source_id.', 'stratbox.domains.russia.frank_rg.errors.observations'),
    ErrorDefinition('frg.duplicate_semantic_key', ErrorCategory.SEMANTIC, 'Duplicate semantic key', 'The duplicate semantic key condition is established by interpret when key in keys.', 'stratbox.domains.russia.frank_rg.errors.observations'),
)
