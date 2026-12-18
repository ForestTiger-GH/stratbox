"""Path validation and process-local bindings for already accepted values."""
from dataclasses import dataclass

from stratbox.shared.errors import StratboxTypeError, StratboxValueError


def projection_path(path):
    """Validate named fields and canonical nonnegative sequence indices."""
    if not isinstance(path, str) or path and any(
            not ((part.isidentifier() and not part.startswith('_'))
                 or (part.isascii() and part.isdecimal() and (part == '0' or part[0] != '0')))
            for part in path.split('.')):
        raise StratboxValueError('predicate.invalid_path')
    return path


@dataclass(frozen=True, slots=True)
class CanonicalValueRef:
    """An explicit body binding, distinct from a portable reference value."""
    __portable__ = False
    reference: object
    path: str = ''

    def __post_init__(self):
        projection_path(self.path)
        from stratbox.shared.data.state_evidence import AcceptedUseRef
        if not isinstance(self.reference, AcceptedUseRef):
            raise StratboxTypeError('evidence.accepted_use_invalid')
