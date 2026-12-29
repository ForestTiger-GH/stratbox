"""Narrow immutable settings for one standard action; no executable catalog."""
from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal
from datetime import date


@dataclass(frozen=True, slots=True)
class Publication:
    __semantic_type_id__ = 'domain.cbr.common.contracts.publication'
    __semantic_schema__ = 2
    series_id: str
    family_id: str
    title: str
    issue_model: str
    formats: tuple[str, ...]
    kind: str
    locator: str
    filename_pattern: str | None = None
    archive_mode: str | None = None
    feed_id: str | None = None
    feed_asset_id: str | None = None
    memberships: tuple[tuple[str, str], ...] = ()
    calendar_rule: object | None = None

    @property
    def descriptor(self):
        from stratbox.actions.model.domains import PublicationDescriptor
        category = ("archive" if self.archive_mode else "page" if self.kind == "page"
                    else "workbook" if set(self.formats) <= {"xls", "xlsx", "xlsm", "xlsb"}
                    else "publication")
        return PublicationDescriptor(self.series_id, "cbr", self.title, self.issue_model,
            "fixed_url" if self.kind in {"fixed", "page"} else "index", category,
            frozenset(self.formats), (self.family_id,),
            calendar_rule_ref=getattr(self.calendar_rule, 'identity', None))


@dataclass(frozen=True, slots=True)
class Semantics:
    __semantic_type_id__ = 'domain.cbr.common.contracts.semantics'
    period_model: str
    grain: tuple[str, ...]
    scope: str


@dataclass(frozen=True, slots=True)
class TableVariant:
    __semantic_type_id__ = 'domain.cbr.common.contracts.table_variant'
    variant_id: str
    sheet_pattern: str
    role: str
    quantity_kind: str | None
    period_basis: str
    dimensions: tuple[str, ...]
    unit_policy: str
    qualification: str
    unit_anchor: str | None = None


@dataclass(frozen=True, slots=True)
class CorporateMeaning:
    __semantic_type_id__ = 'domain.cbr.common.contracts.corporate_meaning'
    publisher_code: str
    layout: str
    row_dimension: str
    quantity_kind: str
    portfolio_scope: str


@dataclass(frozen=True, slots=True)
class StatisticalSettings:
    __semantic_type_id__ = 'domain.cbr.common.contracts.statistical_settings'
    series_id: str
    variants: tuple[TableVariant, ...]
    source_kind: str = "workbook"
    strict: bool = False
    corporate: CorporateMeaning | None = None


@dataclass(frozen=True, slots=True)
class FormSettings:
    __semantic_type_id__ = 'domain.cbr.common.contracts.form_settings'
    __semantic_schema__ = 2
    series_id: str
    code: str
    numeric_fields: tuple[str, ...] = ()
    row_fields: tuple[str, ...] = ()
    subject_field: str = "REGN"
    quantity_kind: str = "stock"
    unit: str = "RUB"
    scale: Decimal = Decimal(1000)
    required_fields: tuple[tuple[str, str, int], ...] = ()
    require_measurement: bool = False
    period_rule: str = 'published'


@dataclass(frozen=True, slots=True)
class FamilySettings:
    __semantic_type_id__ = 'domain.cbr.common.contracts.family_settings'
    series_id: str
    kind: str


@dataclass(frozen=True, slots=True)
class SourceRequirement:
    __semantic_type_id__ = 'domain.cbr.common.contracts.source_requirement'
    series_id: str
    formats: tuple[str, ...]
    issue_required: bool = False
    feed_id: str | None = None
    feed_asset_id: str | None = None
    locator: str | None = None
    filename_pattern: str | None = None
    publication_kind: str | None = None


@dataclass(frozen=True, slots=True)
class SourceContentEvidence:
    __semantic_type_id__ = 'domain.cbr.common.contracts.source_content_evidence'
    output: object
    inputs: tuple[object, ...]
    context_identity: str | None = None


@dataclass(frozen=True, slots=True)
class SubjectBinding:
    __semantic_type_id__ = 'domain.cbr.common.contracts.subject_binding'
    source_namespace: str
    source_id: str
    target_namespace: str
    target_id: str
    reference_identity: str
    valid_from: date | None = None
    valid_until: date | None = None


@dataclass(frozen=True, slots=True)
class MappingRules:
    __semantic_type_id__ = 'domain.cbr.common.contracts.mapping_rules'
    series_id: str
    subjects: tuple[tuple[str, str, str], ...] = ()
    metrics: tuple[tuple[str, str], ...] = ()
    require_all: bool = False
    bindings: tuple[SubjectBinding, ...] = ()
