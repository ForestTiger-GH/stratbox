"""Methods tables project_finance evidence."""
from dataclasses import dataclass


@dataclass(frozen=True)
class EscrowTable:
    __semantic_type_id__ = 'domain.cbr.methods.tables.project_finance.evidence.escrow_table'
    name: str
    header_row: int
    headers: tuple
    rows: tuple[tuple, ...]
