"""Small safe text renderers for notebooks, terminals and ordinary examples."""
from __future__ import annotations

import json

from stratbox.shared.errors import Diagnostic, StratboxTypeError, StratboxValueError, standard_error_catalog


def format_diagnostic(diagnostic, *, catalog=None, include_context=True):
    """Render an occurrence identity, selected meaning and retained causal refs."""
    if not isinstance(diagnostic, Diagnostic):
        raise StratboxTypeError('machine.unsupported_projection', context={'subject': type(diagnostic).__name__})
    catalog = standard_error_catalog() if catalog is None else catalog
    definition = catalog.resolve(diagnostic.code)
    lines = [f'{diagnostic.severity.value.upper()} {diagnostic.code}: {definition.title}',
             f'Diagnostic: {diagnostic.diagnostic_id}']
    location = diagnostic.location
    labels = [('Action', location.action_id), ('Scope', location.scope_id),
              ('Task', location.task_id), ('Stage', location.stage)]
    lines.extend(f'{name}: {value}' for name, value in labels if value is not None)
    if include_context and diagnostic.context:
        lines.append('Context: ' + json.dumps(dict(diagnostic.context), ensure_ascii=True,
                                              separators=(', ', ': '), allow_nan=False))
    if diagnostic.cause_refs:
        lines.append('Causes: ' + ', '.join(diagnostic.cause_refs))
    if diagnostic.omitted_context_fields:
        lines.append(f'Omitted context fields: {diagnostic.omitted_context_fields}')
    lines.append('Retry: ' + diagnostic.retry_advice.value)
    return '\n'.join(lines)


def format_result(result, *, max_diagnostics=20):
    """Report outcome and bounded diagnostic detail without reading output data."""
    if type(max_diagnostics) is not int or not 1 <= max_diagnostics <= 200:
        raise StratboxValueError('sdk.page_invalid')
    catalog = result.error_catalog
    outcome = getattr(result, 'outcome', getattr(result, 'status', 'unknown'))
    lines = [f'{result.action_id}: {outcome}']
    for value in result.diagnostics[:max_diagnostics]:
        lines.extend(('', format_diagnostic(value, catalog=catalog)))
    omitted = getattr(result, 'diagnostics_omitted_count', 0) + max(0, len(result.diagnostics) - max_diagnostics)
    if omitted:
        lines.extend(('', f'Omitted diagnostic details: {omitted}'))
    if getattr(result, 'truncated', False):
        lines.append('Assessment incomplete: ' + str(result.truncation_reason))
    return '\n'.join(lines)
