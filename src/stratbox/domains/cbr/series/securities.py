"""Explicit Bank of Russia securities source records and action settings."""
from stratbox.domains.cbr._error_contracts import METHODS_ACTIONS_OBSERVATIONS_ALIGN, METHODS_ACTIONS_OBSERVATIONS_VALIDATE, METHODS_ACTIONS_PUBLICATIONS_ASSESS, METHODS_ACTIONS_PUBLICATIONS_IDENTIFY, METHODS_ACTIONS_PUBLICATIONS_PREPARE_REQUEST, METHODS_ACTIONS_PUBLICATIONS_SCAN, METHODS_ACTIONS_PUBLICATIONS_SELECT, METHODS_ACTIONS_SERIALIZATION_DECODE, METHODS_ACTIONS_SERIALIZATION_ENCODE, METHODS_ACTIONS_STATISTICS_EXTRACT, METHODS_ACTIONS_STATISTICS_INTERPRET
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, FormSettings, FamilySettings, SourceRequirement, MappingRules
from stratbox.domains.cbr.common.publications import SORS_INDEX, FORMS_INDEX, ESCROW_INDEX, OFFICES_PAGE, TERRITORIAL_INDEX

FAMILY_ID = 'cbr.securities'

DEBT_SECURITIES_PUBLICATION = Publication(
    'cbr.securities.debt_securities', FAMILY_ID, 'Domestic debt securities issued: nominal and market value',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/debt_securities/66-debt_securities.xlsx', None,
)
DEBT_SECURITIES_TABLE = StatisticalSettings(
    DEBT_SECURITIES_PUBLICATION.series_id, (
        TableVariant('table_1', 'Квартал\\ \\(номинальная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
        TableVariant('table_2', 'Месяц\\ \\(номинальная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
        TableVariant('table_3', 'Квартал\\ \\(рыночная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
        TableVariant('table_4', 'Месяц\\ \\(рыночная\\ стоимость\\)', 'statistics', 'stock', 'as_of', ('source_hierarchy', 'valuation_basis', 'frequency'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Debt securities issued on the domestic market, separate nominal and market valuations and monthly/quarterly tables.'),
    ),
)
DEBT_SECURITIES = SeriesSpec(
    id=DEBT_SECURITIES_PUBLICATION.series_id,
    publication=DEBT_SECURITIES_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:encode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:decode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:prepare_request"),
            DEBT_SECURITIES_PUBLICATION, Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:scan"),
            DEBT_SECURITIES_PUBLICATION, Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:select"),
            DEBT_SECURITIES_PUBLICATION, Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:assess"),
            DEBT_SECURITIES_PUBLICATION, Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:identify"),
            SourceRequirement(DEBT_SECURITIES_PUBLICATION.series_id, DEBT_SECURITIES_PUBLICATION.formats, issue_required=DEBT_SECURITIES_PUBLICATION.issue_model == 'dated', locator=DEBT_SECURITIES_PUBLICATION.locator, filename_pattern=DEBT_SECURITIES_PUBLICATION.filename_pattern, publication_kind=DEBT_SECURITIES_PUBLICATION.kind), Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:validate"),
            SourceRequirement(DEBT_SECURITIES_PUBLICATION.series_id, DEBT_SECURITIES_PUBLICATION.formats, issue_required=DEBT_SECURITIES_PUBLICATION.issue_model == 'dated', locator=DEBT_SECURITIES_PUBLICATION.locator, filename_pattern=DEBT_SECURITIES_PUBLICATION.filename_pattern, publication_kind=DEBT_SECURITIES_PUBLICATION.kind), Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:align"),
            MappingRules(DEBT_SECURITIES_PUBLICATION.series_id), Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.statistics:extract"),
            DEBT_SECURITIES_TABLE, Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_ACTIONS_STATISTICS_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.statistics:interpret"),
            DEBT_SECURITIES_TABLE, Applicability(source_ids=frozenset({DEBT_SECURITIES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings')), direct_errors=METHODS_ACTIONS_STATISTICS_INTERPRET),
    }),
)

