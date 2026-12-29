"""rosstat / common / publication settings."""
from __future__ import annotations
from dataclasses import dataclass
from stratbox.domains.russia.rosstat.common.publication_rules import FamilyRule


@dataclass(frozen=True)
class PublicationRules:
    __semantic_type_id__ = 'domain.rosstat.methods.publications.publication_rules'
    source_id: str
    landing_url: str
    formats: frozenset[str]
    issue_rule: FamilyRule
    primary_asset: str
