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
from stratbox.domains.russia.rosstat.common.publications import POPULATION_PUBLICATION, OPERATIONAL_PUBLICATION
from stratbox.domains.russia.rosstat.common.population.editions import OPERATIONAL
from stratbox.shared.errors import ErrorRef
from stratbox.domains.russia.rosstat.common.tables import TableRules

RULES = TableRules('rosstat.population_municipalities', 'rosstat.population_municipalities.publications', 'population')

PROFILE = SourceProfile("annual_stock_at_january_1", "January estimates in persons for 2012–2024 and published annual means from the 2018 bulletin onward.", (
    "Current municipalities do not establish expected historical membership.",
    "Source territory identities are preserved; canonical crosswalks require independent effective-date evidence.",
    "Publication due windows and authoritative revision ordering remain unqualified."), quantities=("stock", "annual_mean"), references=("geography",))

def _encode(rules):
    return CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.population.extract:encode"),
        rules, Applicability(source_ids=frozenset({rules.source_id, rules.publication_id})),
        parameters=parameter_contracts(('format', 'issue_id')),
        direct_errors=tuple(ErrorRef('rosstat.population_' + key) for key in (
            'issue_date_mismatch', 'layout_unsupported', 'table_missing', 'columns_unreviewed',
            'units_unreviewed', 'code_system_unreviewed', 'count_invalid', 'series_mismatch',
            'selection_incomplete', 'stock_date_unreviewed', 'title_missing')))


POPULATION = author_source(SeriesSpec(id='rosstat.population_municipalities', publication=POPULATION_PUBLICATION,
    statistical_service='stratbox.domains.russia.rosstat.common.population.compact',
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"), 'January population stocks and preceding calendar year means in the bulletin.'),
    commands={
        'command.records.extract_group': _encode(RULES),
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.tables.extraction:extract"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.interpretation.tables:interpret"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('duplicate_year_policy', 'issue_id', 'required_indicators', 'selected_rows', 'selected_years')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.validation.observations:validate"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.alignment.geography:align"),
            RULES, Applicability(source_ids=frozenset({'rosstat.population_municipalities', 'rosstat.population_municipalities.publications'})), parameters=parameter_contracts(('require_canonical_geography',)), direct_errors=METHODS_TABLES_ALIGN),
    }), PROFILE)

OPERATIONAL_RULES = TableRules(OPERATIONAL, OPERATIONAL_PUBLICATION.id, 'population')
OPERATIVE = author_source(SeriesSpec(id=OPERATIONAL, publication=OPERATIONAL_PUBLICATION,
    statistical_service='stratbox.domains.russia.rosstat.common.population.compact',
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "January stocks published on the municipal sheet, without annual averages."),
    commands={
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            OPERATIONAL_RULES, Applicability(source_ids=frozenset({OPERATIONAL, OPERATIONAL_PUBLICATION.id})),
            parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.records.extract_group": _encode(OPERATIONAL_RULES),
    }), SourceProfile("annual_stock_at_january_1", "Operational January estimates for 2020–2025.",
        ("Source names do not prove municipal continuity.", "No annual mean is supplied."),
        quantities=("stock",), references=("geography",)))
