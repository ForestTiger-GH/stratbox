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
from stratbox.actions.model.reuse import WorkDependency
from stratbox.shared.errors import ErrorRef
from stratbox.domains.russia.rosstat.common.publications import KEP2_PUBLICATION
from stratbox.domains.russia.rosstat.common.tables import TableRules

from stratbox.domains.russia.rosstat.common.kep2 import KEP2_INDICATORS

RULES = TableRules('rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications', 'kep2')

PROFILE = SourceProfile("source_month_quarter_year_intervals_and_native_index_base", "The eleven reviewed KEP2 indicators and declared physical layouts.", (
    "A rolling workbook and observation grid do not imply a monthly public issue calendar.",
    "Index comparison bases remain explicit; indices retain their native comparison base.",
    "Unreviewed indicators, layouts and historical classification bridges remain unsupported.",
    "Revision ordering and public due windows require additional competent evidence."),
    quantities=("index", "flow", "ratio"), expected_members=tuple(item.id for item in KEP2_INDICATORS), references=("geography", "okved2"))

KEP2 = author_source(SeriesSpec(id='rosstat.short_term_indicators', publication=KEP2_PUBLICATION,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"), 'source intervals; annual, quarterly and monthly; native percent index bases'),
    commands={
        "command.workbook.decode": CommandSpec(MethodRef(
            "stratbox.domains.russia.rosstat.methods.tables.extraction:decode_kep2",
            work_dependencies=(WorkDependency('workbook_parser', 'revision', 'workbook.physical.v2'),)),
            RULES, Applicability(source_ids={'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'}),
            parameters=parameter_contracts(('required_indicators',)), direct_errors=tuple(ErrorRef(code) for code in (
                'rosstat.kep2.contents_ambiguous', 'rosstat.kep2.contents_empty', 'rosstat.kep2.contents_required',
                'rosstat.kep2.indicators_invalid', 'rosstat.kep2.sheet_ambiguous', 'rosstat.kep2.sheet_unresolved'))),
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.identification.materials:identify"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('format', 'issue_id')), direct_errors=METHODS_MATERIALS_IDENTIFY),
        "command.table.extract": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.tables.extraction:extract"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_EXTRACT),
        "command.table.interpret": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.interpretation.tables:interpret"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('duplicate_year_policy', 'issue_id', 'required_indicators', 'selected_rows', 'selected_years')), direct_errors=METHODS_TABLES_INTERPRET),
        "command.observations.validate": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.validation.observations:validate"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), direct_errors=METHODS_TABLES_VALIDATE),
        "command.observations.align": CommandSpec(MethodRef("stratbox.domains.russia.rosstat.methods.alignment.geography:align"),
            RULES, Applicability(source_ids=frozenset({'rosstat.short_term_indicators', 'rosstat.short_term_indicators.publications'})), parameters=parameter_contracts(('require_canonical_geography',)), direct_errors=METHODS_TABLES_ALIGN),
    }), PROFILE)
