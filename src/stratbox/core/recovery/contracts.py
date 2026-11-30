"""Resource limits for one bounded local recovery package."""
from dataclasses import dataclass, fields
from stratbox.shared.errors import StratboxValueError

@dataclass(frozen=True, slots=True)
class RecoveryLimits:
    max_files: int = 1000000
    max_bytes: int = 64 * 1024**3
    max_file_bytes: int = 64 * 1024**3
    max_index_bytes: int = 256 * 1024**2
    max_manifest_bytes: int = 4 * 1024**2

    def __post_init__(self):
        if any(type(getattr(self, field.name)) is not int or getattr(self, field.name) < 1 for field in fields(self)):
            raise StratboxValueError('recovery.limits_invalid')

