"""frank rg / common / delivery settings."""
from __future__ import annotations
from dataclasses import dataclass


@dataclass(frozen=True)
class DeliverySettings:
    __semantic_type_id__ = 'domain.frank_rg.methods.publications.delivery_settings'
    source_id: str = ""
    formats: frozenset[str] = frozenset({"xlsx", "xlsm", "xls", "xlsb"})
