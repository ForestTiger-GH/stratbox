"""Typed publication assets for the debt and issuance source routes."""
from dataclasses import dataclass

@dataclass(frozen=True, slots=True)
class Cbr0105ADebtCorpSourceLink:
    """One discovered debt-stock publication asset."""
    __semantic_type_id__ = 'domain.cbr.methods.publications.corporate_lending.contracts.cbr0105_a_debt_corp_source_link'

    source_id: str
    url: str
    source_name: str
    report_date: str


@dataclass(frozen=True, slots=True)
class IssuanceSourceLink:
    __semantic_type_id__ = 'domain.cbr.methods.publications.corporate_lending.contracts.issuance_source_link'
    source_id: str
    url: str
    source_name: str
    report_date: str
    reference_period: str
