"""Shared bounded diagnostic field contracts."""
from stratbox.shared.errors import ContextField

_FORM_PERIOD = {'form': ContextField('reference', required=True), 'source_ref': ContextField('reference'),
    'issue_ref': ContextField('reference'), 'rule': ContextField('enum', required=True,
        allowed_values=('interval_required', 'period_must_precede_issue', 'stock_date_mismatch',
                        'invalid_date', 'invalid_issue_date', 'reversed_interval', 'measurement_required',
                        'ytd_assertion_conflict', 'standard_ytd_scope_required')),
    'temporal_semantics': ContextField('enum', required=True, allowed_values=('flow', 'stock')),
    'period_kind': ContextField('enum', allowed_values=('interval', 'as_of')),
    'period_start': ContextField('reference'), 'period_end': ContextField('reference'),
    'period_as_of': ContextField('reference')}

def _refs(*names):
    return {name: ContextField('reference') for name in names}

def _counts(*names):
    return {name: ContextField('int', minimum=0) for name in names}
