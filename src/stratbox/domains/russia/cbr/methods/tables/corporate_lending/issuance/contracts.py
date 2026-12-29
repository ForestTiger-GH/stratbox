"""Typed corporate lending contracts owned by this processing boundary."""
from __future__ import annotations

from dataclasses import dataclass


from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySpec
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustryRegionSpec as RegionSpec
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustryValidationIssue as ValidationIssue
from stratbox.domains.russia.cbr.methods.tables.corporate_lending.industry.contracts import IndustrySelection

from typing import TYPE_CHECKING
if TYPE_CHECKING:
    import pandas as pd


@dataclass(frozen=True, slots=True)
class IssuanceSheetSpec:
    __semantic_type_id__ = 'domain.cbr.methods.tables.corporate_lending.issuance.contracts.issuance_sheet_spec'
    code: str
    currency_scope: str
    currency_scope_name_ru: str
    workbook_sheet_name: str
    order: int
    measure: str = "new_loans"
    measure_name_ru: str = "Объем предоставленных кредитов"




@dataclass(frozen=True, slots=True)
class IssuanceSourceFailure:
    __semantic_type_id__ = 'domain.cbr.methods.tables.corporate_lending.issuance.contracts.issuance_source_failure'
    stage: str
    source_id: str
    source_name: str
    code: str


@dataclass(frozen=True)
class ParsedIssuanceFile:
    __semantic_type_id__ = 'domain.cbr.methods.tables.corporate_lending.issuance.contracts.parsed_issuance_file'
    source_id: str
    source_name: str
    source_url: str | None
    source_sha256: str
    report_date: str
    reference_period: str
    sheets: tuple[IssuanceSheetSpec, ...]
    industries: tuple[IndustrySpec, ...]
    regions: tuple[RegionSpec, ...]
    validation_issues: tuple[ValidationIssue, ...]
    df_stream: pd.DataFrame
    rows_stream: int
    evidence: object | None = None
    unmapped_headers: tuple[tuple[str, str], ...] = ()
    selection: IndustrySelection = IndustrySelection()
    source_validation_scope: str = "full"
    geography_reference: str = "cbr-industry-geography-2026-06-01"
