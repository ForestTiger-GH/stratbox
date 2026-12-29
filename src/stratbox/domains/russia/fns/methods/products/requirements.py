"""Domain-owned member bindings for regional monthly and prepared products."""
from stratbox.domains.russia.fns.common.calendars import aligned, candidate
from stratbox.domains.russia.fns.common.indicators import COUNTERS, LEGAL, SME
from stratbox.domains.russia.fns.common.mappings import MEASURE_ORDER, PREFIXES, epoch


SERIES = (LEGAL, SME)
LEGAL_METRICS = tuple(LEGAL + '.all.' + role for role in MEASURE_ORDER)
REGISTER_ROLES = tuple(key for key, *_ in COUNTERS) + ('all_micro', 'all_mini', 'all_normal')
REGISTER_METRICS = tuple(SME + '.' + key for key in REGISTER_ROLES)
PREPARED = (SME, 'sme_entities', 'count', 'same_month_tenth', REGISTER_METRICS[0])


def boundary(series, day):
    result = aligned(series, day)
    if result is None:
        raise ValueError('Unreviewed register observation date.')
    return result


def applicable(metric, period_boundary):
    issue = candidate(LEGAL, period_boundary)
    if issue is None:
        return False
    return metric in {LEGAL + '.all.' + role for role in PREFIXES[epoch(issue)].values()}
