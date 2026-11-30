"""One continuing reviewed logical table, directly specialized by methods."""
from stratbox.domains.rosstat._error_contracts import METHODS_MATERIALS_IDENTIFY, METHODS_TABLES_ALIGN, METHODS_TABLES_EXTRACT, METHODS_TABLES_INTERPRET, METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.rosstat.common.publications import POPULATION_PUBLICATION
from stratbox.domains.rosstat.methods.types import TableRules

RULES = TableRules('rosstat.population_municipalities', 'rosstat.population_municipalities.publications', 'population')
POPULATION = SeriesSpec(id='rosstat.population_municipalities', publication=POPULATION_PUBLICATION,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"), 'annual population stocks at January 1; native source territory identity'),
    commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.materials:identify"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:extract"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:interpret"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('duplicate_year_policy', 'issue_id', 'required_indicators', 'selected_rows', 'selected_years')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:validate"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:align"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('require_canonical_geography',)), direct_errors=METHODS_TABLES_ALIGN),
    })
