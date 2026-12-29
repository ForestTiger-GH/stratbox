"""Build the common statistical table commands from an explicit series declaration."""
from types import MappingProxyType

from stratbox.domains.russia.cbr.common.contracts import MappingRules, SourceRequirement
from stratbox.actions.model.domains import Applicability, CommandSpec
from stratbox.domains.russia.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE, METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_STATISTICS_INTERPRET
from stratbox.domains.russia.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.methods import MethodRef


def statistics_commands(publication, table, *, interpretation_parameters, source_requirement=None):
    if source_requirement is None:
        source_requirement = SourceRequirement(
            publication.series_id, publication.formats, issue_required=publication.issue_model == 'dated',
            locator=publication.locator, filename_pattern=publication.filename_pattern,
            publication_kind=publication.kind,
        )
    return MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"),
            publication, Applicability(source_ids=frozenset({publication.series_id})),
            direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"),
            publication, Applicability(source_ids=frozenset({publication.series_id})),
            parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"),
            publication, Applicability(source_ids=frozenset({publication.series_id})),
            direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"),
            publication, Applicability(source_ids=frozenset({publication.series_id})),
            parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            source_requirement, Applicability(source_ids=frozenset({publication.series_id})),
            parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.validation.observations:validate"),
            source_requirement, Applicability(source_ids=frozenset({publication.series_id})),
            direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.alignment.observations:align"),
            MappingRules(publication.series_id), Applicability(source_ids=frozenset({publication.series_id})),
            direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.statistics.extraction:extract"),
            table, Applicability(source_ids=frozenset({publication.series_id})),
            parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.interpretation.statistics:interpret"),
            table, Applicability(source_ids=frozenset({publication.series_id})),
            parameters=parameter_contracts(interpretation_parameters), direct_errors=METHODS_INTERPRETATION_STATISTICS_INTERPRET),
    })
