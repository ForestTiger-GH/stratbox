"""Declared alignment binding failures."""
from stratbox.shared.errors import ErrorRef

METHODS_LEGAL_ENTITIES_ALIGN = (
    ErrorRef('fns.1yur.source_mismatch'),
    ErrorRef('fns.publication.date_required'),
    ErrorRef('fns.source.date_before_reviewed_history'),
    ErrorRef('fns.source.unexpected_source_column'),
    ErrorRef('fns.source.unreviewed_source_indicator'),
)

METHODS_SME_ALIGN_OBSERVATIONS = (
    ErrorRef('fns.sme.source_mismatch'),
    ErrorRef('fns.sme.unreviewed_metric'),
)
