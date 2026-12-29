"""cbr.reporting_forms.f101 source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import METHODS_TABLES_REPORTING_FORMS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_REPORTING_FORMS_INTERPRET
from stratbox.domains.russia.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE
from stratbox.domains.russia.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, SourceRequirement, MappingRules
from stratbox.domains.russia.cbr.common.publications import FORMS_INDEX
from stratbox.domains.russia.cbr.common.lifecycle import F101_CALENDAR
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID
from stratbox.domains.russia.cbr.common.reporting_forms import F101_TABLE

F101_PUBLICATION = Publication(
    'cbr.reporting_forms.f101', FAMILY_ID, 'Credit institution reporting form 101',
    'dated', ('rar', 'zip', 'dbf'), 'index', FORMS_INDEX, '101-(?P<date>\\d{8})\\.(?:rar|zip)',
    archive_mode="dbf_collection", calendar_rule=F101_CALENDAR,
    feed_id="cbr.reporting_forms.publications", feed_asset_id="form-0409101",
)

F101 = author_source(SeriesSpec(
    id=F101_PUBLICATION.series_id,
    publication=F101_PUBLICATION,
    semantics=Semantics('reporting_period', ('report_date', 'credit_institution', 'form', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"),
            F101_PUBLICATION, Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"),
            F101_PUBLICATION, Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"),
            F101_PUBLICATION, Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"),
            F101_PUBLICATION, Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            SourceRequirement(F101_PUBLICATION.series_id, F101_PUBLICATION.formats, issue_required=F101_PUBLICATION.issue_model == 'dated', feed_id=F101_PUBLICATION.feed_id, feed_asset_id=F101_PUBLICATION.feed_asset_id, locator=F101_PUBLICATION.locator, filename_pattern=F101_PUBLICATION.filename_pattern, publication_kind=F101_PUBLICATION.kind), Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.validation.observations:validate"),
            SourceRequirement(F101_PUBLICATION.series_id, F101_PUBLICATION.formats, issue_required=F101_PUBLICATION.issue_model == 'dated', feed_id=F101_PUBLICATION.feed_id, feed_asset_id=F101_PUBLICATION.feed_asset_id, locator=F101_PUBLICATION.locator, filename_pattern=F101_PUBLICATION.filename_pattern, publication_kind=F101_PUBLICATION.kind), Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.alignment.observations:align"),
            MappingRules(F101_PUBLICATION.series_id), Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.reporting_forms.extraction:extract"),
            F101_TABLE, Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_REPORTING_FORMS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.interpretation.reporting_forms:interpret"),
            F101_TABLE, Applicability(source_ids=frozenset({F101_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period', 'scale', 'unit', 'subject_selection')), direct_errors=METHODS_INTERPRETATION_REPORTING_FORMS_INTERPRET),
    }),
), SourceProfile(
    measurement='published_balances_and_reporting_interval_turnover',
    scientific_scope='Declared DBF geometry and published fields for form 101; per-bank membership is separately qualified.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Opening and turnover require a bank period register or checked interval. The balance model uses closing total only.'),
    quantities=('stock', 'flow'),
    expected_members=('form-0409101',),
    references=('banks',),
    status='partial_scope',
    expected_scope='observed_only',
    calendar=F101_CALENDAR,
 ))
