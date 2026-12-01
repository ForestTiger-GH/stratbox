"""Pure request boundary for canonical currentness evaluation."""
from stratbox.shared.data.lifecycle import CurrentnessRequest
from stratbox.shared.errors import StratboxValueError


def assess_currentness(request: CurrentnessRequest, *, evidence):
    if not isinstance(request, CurrentnessRequest) or not callable(getattr(evidence, 'currentness', None)):
        raise StratboxValueError('evidence.query_invalid')
    return evidence.currentness(request)
