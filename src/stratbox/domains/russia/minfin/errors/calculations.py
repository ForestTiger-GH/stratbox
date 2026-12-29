"""minfin calculations failure concepts."""
from stratbox.shared.errors.contracts import ContextField, ErrorCategory, ErrorDefinition, RetryAdvice

DEFINITIONS = (
    ErrorDefinition('minfin.calculation.liquid_contract_required', ErrorCategory.SEMANTIC, 'Reviewed liquid-assets definition required', 'The NWF method requires the authored same-date total-assets minus other-assets formula, output metric and currency.', 'stratbox.domains.russia.minfin.errors.calculations'),
)
