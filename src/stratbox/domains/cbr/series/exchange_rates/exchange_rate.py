"""cbr.exchange_rates.exchange_rate source definition and explicit competence scope."""
from stratbox.domains.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE, METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_STATISTICS_INTERPRET
from stratbox.domains.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, SourceRequirement, MappingRules
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

EXCHANGE_RATE_PUBLICATION = Publication(
    'cbr.exchange_rates.exchange_rate', FAMILY_ID, 'Exchange rate indices',
    'rolling', ('xlsx',), 'fixed', 'https://cbr.ru/vfs/statistics/credit_statistics/ex_rate_ind/exchange_rate.xlsx', None,
)

EXCHANGE_RATE_TABLE = StatisticalSettings(
    EXCHANGE_RATE_PUBLICATION.series_id, (
        TableVariant('table_1', 'Ежемесячные', 'statistics', None, 'month', ('source_measure_or_country', 'frequency', 'reference_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Nominal rates, averages, published indices and trade weights retain separate metric identities and reference bases.'),
        TableVariant('table_2', 'Ежеквартальные', 'statistics', None, 'quarter', ('source_measure_or_country', 'frequency', 'reference_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Nominal rates, averages, published indices and trade weights retain separate metric identities and reference bases.'),
        TableVariant('table_3', 'Доли', 'statistics', 'ratio', 'year', ('source_measure_or_country', 'frequency', 'reference_basis'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Nominal rates, averages, published indices and trade weights retain separate metric identities and reference bases.'),
    ),
)

EXCHANGE_RATE = author_source(SeriesSpec(
    id=EXCHANGE_RATE_PUBLICATION.series_id,
    publication=EXCHANGE_RATE_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.requests:prepare_request"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.discovery:scan"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.selection:select"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.assessment:assess"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.materials.identification:identify"),
            SourceRequirement(EXCHANGE_RATE_PUBLICATION.series_id, EXCHANGE_RATE_PUBLICATION.formats, issue_required=EXCHANGE_RATE_PUBLICATION.issue_model == 'dated', locator=EXCHANGE_RATE_PUBLICATION.locator, filename_pattern=EXCHANGE_RATE_PUBLICATION.filename_pattern, publication_kind=EXCHANGE_RATE_PUBLICATION.kind), Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.validation.observations:validate"),
            SourceRequirement(EXCHANGE_RATE_PUBLICATION.series_id, EXCHANGE_RATE_PUBLICATION.formats, issue_required=EXCHANGE_RATE_PUBLICATION.issue_model == 'dated', locator=EXCHANGE_RATE_PUBLICATION.locator, filename_pattern=EXCHANGE_RATE_PUBLICATION.filename_pattern, publication_kind=EXCHANGE_RATE_PUBLICATION.kind), Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.alignment.observations:align"),
            MappingRules(EXCHANGE_RATE_PUBLICATION.series_id), Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.tables.statistics.extraction:extract"),
            EXCHANGE_RATE_TABLE, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.interpretation.statistics:interpret"),
            EXCHANGE_RATE_TABLE, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings')), direct_errors=METHODS_INTERPRETATION_STATISTICS_INTERPRET),
    }),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('ratio',),
    expected_members=('table_1', 'table_2', 'table_3'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
