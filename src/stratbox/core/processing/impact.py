"""Bounded reverse impact analysis over a verified canonical knowledge cut."""
from stratbox.shared.data.lifecycle import ImpactRequest
from stratbox.shared.errors import StratboxValueError


def assess_impact(request: ImpactRequest, *, evidence):
    if not isinstance(request, ImpactRequest) or not callable(getattr(evidence, 'impact', None)):
        raise StratboxValueError('evidence.query_invalid')
    return evidence.impact(request)
