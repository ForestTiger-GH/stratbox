"""Translate finite work decisions to the existing preparation entrance."""
from collections.abc import Mapping
from stratbox.shared.data.processing import ProcessingAssessment
from stratbox.shared.errors import StratboxValueError


def prepare_processing(box, assessment, requests, *, snapshot=None, constraints=None):
    """Compile an explicitly bound request per actionable decision into one plan.

    Keys are decision ordinals. Inputs, scientific selections and destinations
    remain caller-owned; every selected command is admitted by the usual compiler.
    Reuse contributes exact accepted references without executing another command.
    """
    if not isinstance(assessment, ProcessingAssessment) or not isinstance(requests, Mapping):
        raise StratboxValueError('processing.typed_input_required', context={'subject': 'processing_requests'})
    if len(assessment.decisions) > 100 or any(type(key) is not int or not 0 <= key < len(assessment.decisions) for key in requests):
        raise StratboxValueError('processing.requirement_invalid')
    members = tuple(requests.get(ordinal) for ordinal in range(len(assessment.decisions)))
    return box.prepare('operation.processing.apply', inputs={'assessment': assessment, 'requests': members}, snapshot=snapshot, constraints=constraints)

