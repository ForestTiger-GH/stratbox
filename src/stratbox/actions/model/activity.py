"""Finite activity declarations carried by the selected method reference."""
from dataclasses import dataclass

from stratbox.shared.errors import StratboxValueError


@dataclass(frozen=True, slots=True)
class ProgressSpec:
    """One unit for each phase. Ordering is immaterial to method identity."""

    pairs: tuple[tuple[str, str], ...]

    def __post_init__(self):
        if (type(self.pairs) is not tuple or len(self.pairs) > 64
                or any(type(pair) is not tuple or len(pair) != 2
                       or any(type(item) is not str or len(item) > 64 or not item.isidentifier()
                              for item in pair) for pair in self.pairs)
                or len(dict(self.pairs)) != len(self.pairs)):
            raise StratboxValueError('method.invalid_progress')
        object.__setattr__(self, 'pairs', tuple(sorted(self.pairs)))


TECHNICAL_PROGRESS = ProgressSpec((
    ('download', 'decoded_bytes'),
    ('archive_extract', 'members'),
    ('archive_pack', 'members'),
    ('dbf_scan', 'records'),
    ('workbook_inspect', 'sheets'),
    ('workbook_read', 'sheets'),
    ('render_rows', 'rows'),
    ('render_sheets', 'sheets'),
    ('render_finalize', 'files'),
))
