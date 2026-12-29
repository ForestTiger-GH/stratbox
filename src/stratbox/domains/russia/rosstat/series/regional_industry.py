"""One continuing reviewed logical table, directly specialized by methods."""
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.russia.rosstat.errors.contracts.identification import METHODS_MATERIALS_IDENTIFY
from stratbox.domains.russia.rosstat.errors.contracts.alignment import METHODS_TABLES_ALIGN
from stratbox.domains.russia.rosstat.errors.contracts.tables import METHODS_TABLES_EXTRACT
from stratbox.domains.russia.rosstat.errors.contracts.interpretation import METHODS_TABLES_INTERPRET
from stratbox.domains.russia.rosstat.errors.contracts.validation import METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.rosstat.common.publications import REGIONS
from stratbox.domains.russia.rosstat.common.tables import TableRules

RULES = TableRules('rosstat.socioeconomic_regions.industrial_production', 'rosstat.socioeconomic_regions', 'regional_industry')

PROFILE = SourceProfile("published_index_interval_and_comparison_base", "Reviewed regional industrial production layouts for June and August 2026.", (
    "Index bases, source territories and activity classifications remain distinct.",
    "Text decoding of other PDF tables does not establish numerical table support.",
    "Unreviewed layouts, public due windows and revision ordering remain unknown."), quantities=("index",), references=("geography", "okved2"))

REGIONAL_INDUSTRY = author_source(SeriesSpec(id='rosstat.socioeconomic_regions.industrial_production', publication=REGIONS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"), 'monthly and cumulative year-to-date industrial indices with explicit comparison bases'),
    commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions.industrial_production', 'rosstat.socioeconomic_regions'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.tables.extraction:extract"),
            RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions.industrial_production', 'rosstat.socioeconomic_regions'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.interpretation.tables:interpret"),
            RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions.industrial_production', 'rosstat.socioeconomic_regions'})), parameters=parameter_contracts(('duplicate_year_policy', 'issue_id', 'required_indicators', 'selected_rows', 'selected_years')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.validation.observations:validate"),
            RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions.industrial_production', 'rosstat.socioeconomic_regions'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.alignment.geography:align"),
            RULES, Applicability(source_ids=frozenset({'rosstat.socioeconomic_regions.industrial_production', 'rosstat.socioeconomic_regions'})), parameters=parameter_contracts(('require_canonical_geography',)), direct_errors=METHODS_TABLES_ALIGN),
    }), PROFILE)
