"""One continuing reviewed logical table, directly specialized by methods."""
from stratbox.domains.rosstat._error_contracts import METHODS_MATERIALS_IDENTIFY, METHODS_TABLES_ALIGN, METHODS_TABLES_EXTRACT, METHODS_TABLES_INTERPRET, METHODS_TABLES_VALIDATE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, ObservationSemantics, SeriesSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.rosstat.common.publications import KEP2_PUBLICATION
from stratbox.domains.rosstat.methods.types import TableRules

RULES = TableRules('rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications', 'kep2')
KEP2 = SeriesSpec(id='rosstat.short_term_indicators', publication=KEP2_PUBLICATION,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"), 'source intervals; annual, quarterly and monthly; native percent index bases'),
    commands={
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.materials:identify"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:extract"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:interpret"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('duplicate_year_policy', 'issue_id', 'required_indicators', 'selected_rows', 'selected_years')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:validate"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.rosstat.methods.tables:align"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('require_canonical_geography',)), direct_errors=METHODS_TABLES_ALIGN),
    })
