"""Standard workbook bindings for rolling regional issuance publications."""
from types import MappingProxyType

from stratbox.actions.model.domains import Applicability, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.domains.russia.cbr.common.contracts import (
    MappingRules, Publication, SourceRequirement, StatisticalSettings, TableVariant,
)
from stratbox.domains.russia.cbr.errors.bindings.publications import (
    METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_ASSESSMENT_ASSESS,
    METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST,
    METHODS_PUBLICATIONS_SELECTION_SELECT,
)
from stratbox.domains.russia.cbr.errors.bindings.statistics import (
    CODECS_DECODE, CODECS_ENCODE, METHODS_ALIGNMENT_OBSERVATIONS_ALIGN,
    METHODS_INTERPRETATION_STATISTICS_INTERPRET, METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT,
    METHODS_VALIDATION_OBSERVATIONS_VALIDATE,
)

_UNIT = 'Keep the published unit. Amounts and loan counts are separate series.'
_SCOPE = 'Currency groups overlap the total. Keep perimeters and dates separate.'
_AXES = ('territory', 'denomination_group', 'lending_perimeter')


def variants(prefix: str = '') -> tuple[TableVariant, ...]:
    return tuple(
        TableVariant(code, prefix + pattern, 'statistics', 'flow', 'source_interval',
                     _AXES, _UNIT, _SCOPE)
        for code, pattern in (
            ('total', 'итого'), ('rub', r'в\s+рублях'), ('fx', r'в\s+(?:инвалюте|иностранной\s+валюте)'),
        )
    )


def commands(publication: Publication, table: StatisticalSettings):
    scope = Applicability(source_ids=frozenset({publication.series_id}))
    requirement = SourceRequirement(publication.series_id, publication.formats, issue_required=False,
                                    locator=publication.locator, filename_pattern=publication.filename_pattern,
                                    publication_kind=publication.kind)
    return MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"),
            publication, scope,
            direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"),
            publication, scope,
            parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"),
            publication, scope,
            direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"),
            publication, scope,
            parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            requirement, scope,
            parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.validation.observations:validate"),
            requirement, scope,
            direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.alignment.observations:align"),
            MappingRules(publication.series_id), scope,
            direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.statistics.extraction:extract"),
            table, scope,
            parameters=parameter_contracts(('asset_id', 'issue_id')), direct_errors=METHODS_TABLES_STATISTICS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.interpretation.statistics:interpret"),
            table, scope,
            parameters=parameter_contracts(('issue_id', 'period_bindings', 'row_bindings')), direct_errors=METHODS_INTERPRETATION_STATISTICS_INTERPRET),
    })
