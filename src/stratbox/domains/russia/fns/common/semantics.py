"""Reviewed FNS meanings and narrow settings for command methods."""
from dataclasses import dataclass

from stratbox.domains.russia.fns.common.indicators import COUNTERS as _BINDINGS

COUNTERS = tuple(key for key, *_ in _BINDINGS)
COUNTER_ALIASES = tuple((key, alias) for key, alias, *_ in _BINDINGS)
IDENTIFIERS = frozenset({"stat_date", "cnt_level", "cnt_name", "ssrf", "name"})


@dataclass(frozen=True)
class SmeRules:
    __semantic_type_id__ = 'domain.fns.common.semantics.sme_rules'
    source_id: str = "fns.sme"
    counters: tuple[str, ...] = COUNTERS
    aliases: tuple[tuple[str, str], ...] = COUNTER_ALIASES
    max_records: int = 10_000


@dataclass(frozen=True)
class LegalRules:
    __semantic_type_id__ = 'domain.fns.common.semantics.legal_rules'
    source_id: str = "fns.1yur"
    section: str = "I"
    fields: tuple[str, ...] = ("not_ceased", "bankruptcy_proceedings",
                               "ceased_bankruptcy_liquidation")


SME_RULES = SmeRules()
LEGAL_RULES = LegalRules()
