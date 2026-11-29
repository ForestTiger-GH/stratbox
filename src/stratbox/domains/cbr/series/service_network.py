"""Explicit Bank of Russia service_network source records and action settings."""
from stratbox.domains.cbr._error_contracts import METHODS_ACTIONS_NETWORK_TERRITORIAL_EXTRACT, METHODS_ACTIONS_NETWORK_DECODE_DOCUMENT, METHODS_ACTIONS_NETWORK_EXTRACT, METHODS_ACTIONS_NETWORK_INTERPRET, METHODS_ACTIONS_OBSERVATIONS_ALIGN, METHODS_ACTIONS_OBSERVATIONS_VALIDATE, METHODS_ACTIONS_PUBLICATIONS_ASSESS, METHODS_ACTIONS_PUBLICATIONS_IDENTIFY, METHODS_ACTIONS_PUBLICATIONS_PREPARE_REQUEST, METHODS_ACTIONS_PUBLICATIONS_SCAN, METHODS_ACTIONS_PUBLICATIONS_SELECT, METHODS_ACTIONS_SERIALIZATION_DECODE, METHODS_ACTIONS_SERIALIZATION_ENCODE
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.cbr.common.contracts import Publication, Semantics, StatisticalSettings, TableVariant, FormSettings, FamilySettings, SourceRequirement, MappingRules
from stratbox.domains.cbr.common.publications import SORS_INDEX, FORMS_INDEX, ESCROW_INDEX, OFFICES_PAGE, TERRITORIAL_INDEX

FAMILY_ID = 'cbr.service_network'

BANK_OFFICES_PUBLICATION = Publication(
    'cbr.service_network.bank_offices', FAMILY_ID, 'Credit institution offices by bank and territory',
    'capture', ('html',), 'page', OFFICES_PAGE, None,
)
BANK_OFFICES_TABLE = FamilySettings(BANK_OFFICES_PUBLICATION.series_id, 'bank_offices')
BANK_OFFICES = SeriesSpec(
    id=BANK_OFFICES_PUBLICATION.series_id,
    publication=BANK_OFFICES_PUBLICATION,
    semantics=Semantics('qualified_official_date_or_capture', ('capture_date', 'territory', 'office_type'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:encode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:decode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_DECODE),
        "command.document.decode": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.network:decode_document"),
            BANK_OFFICES_TABLE, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_materialized_bytes',)), direct_errors=METHODS_ACTIONS_NETWORK_DECODE_DOCUMENT),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:prepare_request"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:scan"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:select"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:assess"),
            BANK_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:identify"),
            SourceRequirement(BANK_OFFICES_PUBLICATION.series_id, BANK_OFFICES_PUBLICATION.formats, issue_required=BANK_OFFICES_PUBLICATION.issue_model == 'dated', locator=BANK_OFFICES_PUBLICATION.locator, filename_pattern=BANK_OFFICES_PUBLICATION.filename_pattern, publication_kind=BANK_OFFICES_PUBLICATION.kind), Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:validate"),
            SourceRequirement(BANK_OFFICES_PUBLICATION.series_id, BANK_OFFICES_PUBLICATION.formats, issue_required=BANK_OFFICES_PUBLICATION.issue_model == 'dated', locator=BANK_OFFICES_PUBLICATION.locator, filename_pattern=BANK_OFFICES_PUBLICATION.filename_pattern, publication_kind=BANK_OFFICES_PUBLICATION.kind), Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:align"),
            MappingRules(BANK_OFFICES_PUBLICATION.series_id), Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.network:extract"),
            BANK_OFFICES_TABLE, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('as_of', 'issue_id', 'last_row', 'national_row', 'sheet')), direct_errors=METHODS_ACTIONS_NETWORK_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.network:interpret"),
            BANK_OFFICES_TABLE, Applicability(source_ids=frozenset({BANK_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('as_of', 'captured_on', 'issue_id', 'official_as_of')), direct_errors=METHODS_ACTIONS_NETWORK_INTERPRET),
    }),
)

TERRITORIAL_OFFICES_PUBLICATION = Publication(
    'cbr.service_network.territorial_offices', FAMILY_ID, 'Credit institution offices by territory',
    'dated', ('xlsx',), 'territorial_index', TERRITORIAL_INDEX, None,
)
TERRITORIAL_OFFICES_TABLE = FamilySettings(TERRITORIAL_OFFICES_PUBLICATION.series_id, 'territorial_offices')
TERRITORIAL_OFFICES = SeriesSpec(
    id=TERRITORIAL_OFFICES_PUBLICATION.series_id,
    publication=TERRITORIAL_OFFICES_PUBLICATION,
    semantics=Semantics('qualified_official_date_or_capture', ('capture_date', 'territory', 'office_type'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:encode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.cbr.methods.actions.serialization:decode"), direct_errors=METHODS_ACTIONS_SERIALIZATION_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:prepare_request"),
            TERRITORIAL_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:scan"),
            TERRITORIAL_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:select"),
            TERRITORIAL_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:assess"),
            TERRITORIAL_OFFICES_PUBLICATION, Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.publications:identify"),
            SourceRequirement(TERRITORIAL_OFFICES_PUBLICATION.series_id, TERRITORIAL_OFFICES_PUBLICATION.formats, issue_required=TERRITORIAL_OFFICES_PUBLICATION.issue_model == 'dated', locator=TERRITORIAL_OFFICES_PUBLICATION.locator, filename_pattern=TERRITORIAL_OFFICES_PUBLICATION.filename_pattern, publication_kind=TERRITORIAL_OFFICES_PUBLICATION.kind), Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_ACTIONS_PUBLICATIONS_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:validate"),
            SourceRequirement(TERRITORIAL_OFFICES_PUBLICATION.series_id, TERRITORIAL_OFFICES_PUBLICATION.formats, issue_required=TERRITORIAL_OFFICES_PUBLICATION.issue_model == 'dated', locator=TERRITORIAL_OFFICES_PUBLICATION.locator, filename_pattern=TERRITORIAL_OFFICES_PUBLICATION.filename_pattern, publication_kind=TERRITORIAL_OFFICES_PUBLICATION.kind), Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.observations:align"),
            MappingRules(TERRITORIAL_OFFICES_PUBLICATION.series_id), Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         direct_errors=METHODS_ACTIONS_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.network:extract"),
            TERRITORIAL_OFFICES_TABLE, Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('as_of', 'issue_id', 'last_row', 'national_row', 'sheet')), direct_errors=METHODS_ACTIONS_NETWORK_TERRITORIAL_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.cbr.methods.actions.network:interpret"),
            TERRITORIAL_OFFICES_TABLE, Applicability(source_ids=frozenset({TERRITORIAL_OFFICES_PUBLICATION.series_id})),
         parameters=parameter_contracts(('as_of', 'captured_on', 'issue_id', 'official_as_of')), direct_errors=METHODS_ACTIONS_NETWORK_INTERPRET),
    }),
)

