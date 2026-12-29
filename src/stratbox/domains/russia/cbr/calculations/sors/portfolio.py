from __future__ import annotations

from stratbox.shared.errors import StratboxValueError, StratboxRuntimeError, StratboxTypeError, StratboxKeyError
from stratbox.domains.russia.cbr.calculations.sors._diagnostics import diagnostic_context

PRIMARY_PORTFOLIO_SCOPE = 'CORPORATE_TOTAL'
PORTFOLIO_SCOPES = (
    PRIMARY_PORTFOLIO_SCOPE,
    'SME',
    'SME_IE',
)
PORTFOLIO_SCOPE_ORDER = {scope: index for index, scope in enumerate(PORTFOLIO_SCOPES)}
PORTFOLIO_PARENT_SCOPE = {
    'SME': PRIMARY_PORTFOLIO_SCOPE,
    'SME_IE': 'SME',
}


def validate_portfolio_scopes(scopes: tuple[str, ...] | list[str] | set[str]) -> tuple[str, ...]:
    normalized = tuple({str(scope) for scope in scopes})
    unknown = sorted(set(normalized) - set(PORTFOLIO_SCOPES))
    if unknown:
        raise StratboxValueError('sors.portfolio_scope_unknown', context=diagnostic_context(numbers={'unknown_count': len(unknown)}, sequences={'unknown_scopes': unknown}))
    missing = tuple(scope for scope in PORTFOLIO_SCOPES if scope not in normalized)
    if missing:
        raise StratboxValueError('sors.portfolio_scope_incomplete', context=diagnostic_context(numbers={'missing_count': len(missing)}, sequences={'missing_scopes': missing, 'required_scopes': PORTFOLIO_SCOPES}))
    return tuple(sorted(normalized, key=PORTFOLIO_SCOPE_ORDER.get))
