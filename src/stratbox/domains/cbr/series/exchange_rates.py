"""Explicit Bank of Russia exchange_rates source records and action settings."""
from stratbox.domains.cbr._error_contracts import METHODS_ACTIONS_OBSERVATIONS_ALIGN, METHODS_ACTIONS_OBSERVATIONS_VALIDATE, METHODS_ACTIONS_PUBLICATIONS_ASSESS, METHODS_ACTIONS_PUBLICATIONS_IDENTIFY, METHODS_ACTIONS_PUBLICATIONS_PREPARE_REQUEST, METHODS_ACTIONS_PUBLICATIONS_SCAN, METHODS_ACTIONS_PUBLICATIONS_SELECT, METHODS_ACTIONS_SERIALIZATION_DECODE, METHODS_ACTIONS_SERIALIZATION_ENCODE, METHODS_ACTIONS_STATISTICS_EXTRACT, METHODS_ACTIONS_STATISTICS_INTERPRET
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, FormSettings, FamilySettings, SourceRequirement, MappingRules
from stratbox.domains.cbr.common.publications import SORS_INDEX, FORMS_INDEX, ESCROW_INDEX, OFFICES_PAGE, TERRITORIAL_INDEX

FAMILY_ID = 'cbr.exchange_rates'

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
EXCHANGE_RATE = SeriesSpec(
    id=EXCHANGE_RATE_PUBLICATION.series_id,
    publication=EXCHANGE_RATE_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:encode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:decode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:prepare_request"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:scan"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:select"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:assess"),
            EXCHANGE_RATE_PUBLICATION, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:identify"),
            SourceRequirement(EXCHANGE_RATE_PUBLICATION.series_id, EXCHANGE_RATE_PUBLICATION.formats, issue_required=EXCHANGE_RATE_PUBLICATION.issue_model == 'dated', locator=EXCHANGE_RATE_PUBLICATION.locator, filename_pattern=EXCHANGE_RATE_PUBLICATION.filename_pattern, publication_kind=EXCHANGE_RATE_PUBLICATION.kind), Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:validate"),
            SourceRequirement(EXCHANGE_RATE_PUBLICATION.series_id, EXCHANGE_RATE_PUBLICATION.formats, issue_required=EXCHANGE_RATE_PUBLICATION.issue_model == 'dated', locator=EXCHANGE_RATE_PUBLICATION.locator, filename_pattern=EXCHANGE_RATE_PUBLICATION.filename_pattern, publication_kind=EXCHANGE_RATE_PUBLICATION.kind), Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:align"),
            MappingRules(EXCHANGE_RATE_PUBLICATION.series_id), Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.statistics:extract"),
            EXCHANGE_RATE_TABLE, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_ACTIONS_STATISTICS_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.statistics:interpret"),
            EXCHANGE_RATE_TABLE, Applicability(source_ids=frozenset({EXCHANGE_RATE_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings')), direct_errors=METHODS_ACTIONS_STATISTICS_INTERPRET),
    }),
)

