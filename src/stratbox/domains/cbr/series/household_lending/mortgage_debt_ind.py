"""cbr.household_lending.mortgage_debt_ind source definition and explicit competence scope."""
from stratbox.domains.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE, METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_STATISTICS_INTERPRET
from stratbox.domains.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, SourceRequirement, MappingRules
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID

MORTGAGE_DEBT_IND_PUBLICATION = Publication(
    'cbr.household_lending.mortgage_debt_ind', FAMILY_ID, 'Household loan debt',
    'rolling', ('xlsx',), 'fixed', 'https://www.cbr.ru/vfs/statistics/BankSector/Mortgage/02_05_Debt_ind.xlsx', None,
)

MORTGAGE_DEBT_IND_TABLE = StatisticalSettings(
    MORTGAGE_DEBT_IND_PUBLICATION.series_id, (
        TableVariant('total', 'итого', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('table_2', 'в\\ т\\.ч\\.\\ просроч\\.', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('rub', 'в\\ рублях', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('table_4', 'в\\ т\\.ч\\.\\ просроч\\.\\ в\\ рублях', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('fx', 'в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
        TableVariant('table_6', 'в\\ т\\.ч\\.\\ просроч\\.\\ в\\ инвалюте', 'statistics', 'stock', 'as_of', ('source_geography_or_measure', 'denomination_group', 'lending_perimeter'), 'Explicit row unit, otherwise unambiguous table unit; unresolved units are diagnostics.', 'Household lending, mortgages, shared-construction and individual-housing perimeters remain separate; rates and terms require weights for aggregation.'),
    ),
)

MORTGAGE_DEBT_IND = author_source(SeriesSpec(
    id=MORTGAGE_DEBT_IND_PUBLICATION.series_id,
    publication=MORTGAGE_DEBT_IND_PUBLICATION,
    semantics=Semantics('publisher_defined', ('publication', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.requests:prepare_request"),
            MORTGAGE_DEBT_IND_PUBLICATION, Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.discovery:scan"),
            MORTGAGE_DEBT_IND_PUBLICATION, Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.selection:select"),
            MORTGAGE_DEBT_IND_PUBLICATION, Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.publications.assessment:assess"),
            MORTGAGE_DEBT_IND_PUBLICATION, Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.materials.identification:identify"),
            SourceRequirement(MORTGAGE_DEBT_IND_PUBLICATION.series_id, MORTGAGE_DEBT_IND_PUBLICATION.formats, issue_required=MORTGAGE_DEBT_IND_PUBLICATION.issue_model == 'dated', locator=MORTGAGE_DEBT_IND_PUBLICATION.locator, filename_pattern=MORTGAGE_DEBT_IND_PUBLICATION.filename_pattern, publication_kind=MORTGAGE_DEBT_IND_PUBLICATION.kind), Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.validation.observations:validate"),
            SourceRequirement(MORTGAGE_DEBT_IND_PUBLICATION.series_id, MORTGAGE_DEBT_IND_PUBLICATION.formats, issue_required=MORTGAGE_DEBT_IND_PUBLICATION.issue_model == 'dated', locator=MORTGAGE_DEBT_IND_PUBLICATION.locator, filename_pattern=MORTGAGE_DEBT_IND_PUBLICATION.filename_pattern, publication_kind=MORTGAGE_DEBT_IND_PUBLICATION.kind), Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.alignment.observations:align"),
            MappingRules(MORTGAGE_DEBT_IND_PUBLICATION.series_id), Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.tables.statistics.extraction:extract"),
            MORTGAGE_DEBT_IND_TABLE, Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.interpretation.statistics:interpret"),
            MORTGAGE_DEBT_IND_TABLE, Applicability(source_ids=frozenset({MORTGAGE_DEBT_IND_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings')), direct_errors=METHODS_INTERPRETATION_STATISTICS_INTERPRET),
    }),
), SourceProfile(
    measurement='publisher_defined',
    scientific_scope='Reviewed declared table variants; each measure retains published quantity, unit and perimeter.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Workbook observation periods do not define a publication issue calendar.'),
    quantities=('stock',),
    expected_members=('total', 'table_2', 'rub', 'table_4', 'fx', 'table_6'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
