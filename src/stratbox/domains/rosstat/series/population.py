"""One continuing reviewed logical table, directly specialized by methods."""
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.rosstat.errors.contracts.identification import METHODS_MATERIALS_IDENTIFY
from stratbox.domains.rosstat.errors.contracts.alignment import METHODS_TABLES_ALIGN
from stratbox.domains.rosstat.errors.contracts.tables import METHODS_TABLES_EXTRACT
from stratbox.domains.rosstat.errors.contracts.interpretation import METHODS_TABLES_INTERPRET
from stratbox.domains.rosstat.errors.contracts.validation import METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.rosstat.common.publications import POPULATION_PUBLICATION
from stratbox.domains.rosstat.common.tables import TableRules

RULES = TableRules('rosstat.population_municipalities', 'rosstat.population_municipalities.publications', 'population')

PROFILE = SourceProfile("annual_stock_at_january_1", "Reviewed population 2022/2023 source rows and the 2024 TERSON-MO layout.", (
    "Current municipalities do not establish expected historical membership.",
    "Source territory identities are preserved; canonical crosswalks require independent effective-date evidence.",
    "Publication due windows and authoritative revision ordering remain unqualified."), quantities=("stock",), references=("geography",))

POPULATION = author_source(SeriesSpec(id='rosstat.population_municipalities', publication=POPULATION_PUBLICATION,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"), 'annual population stocks at January 1; native source territory identity'),
    commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.identification.materials:identify"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables.extraction:extract"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.interpretation.tables:interpret"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('duplicate_year_policy', 'issue_id', 'required_indicators', 'selected_rows', 'selected_years')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.validation.observations:validate"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.alignment.geography:align"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('require_canonical_geography',)), direct_errors=METHODS_TABLES_ALIGN),
    }), PROFILE)
