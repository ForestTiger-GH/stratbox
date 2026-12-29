"""cbr.reporting_forms.f134 source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.errors.bindings.reporting_forms import METHODS_TABLES_REPORTING_FORMS_EXTRACTION_EXTRACT, METHODS_INTERPRETATION_REPORTING_FORMS_INTERPRET
from stratbox.domains.russia.cbr.errors.bindings.statistics import METHODS_ALIGNMENT_OBSERVATIONS_ALIGN, METHODS_VALIDATION_OBSERVATIONS_VALIDATE, CODECS_DECODE, CODECS_ENCODE
from stratbox.domains.russia.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from types import MappingProxyType
from stratbox.actions.model.domains import SeriesSpec, CommandSpec, Applicability
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.contracts import Publication, Semantics, SourceRequirement, MappingRules
from stratbox.domains.russia.cbr.common.publications import FORMS_INDEX
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID
from stratbox.domains.russia.cbr.common.reporting_forms import F134_TABLE

F134_PUBLICATION = Publication(
    'cbr.reporting_forms.f134', FAMILY_ID, 'Credit institution reporting form 134',
    'dated', ('rar', 'zip', 'dbf'), 'index', FORMS_INDEX, '134-(?P<date>\\d{8})\\.(?:rar|zip)',
    archive_mode="dbf_collection",
    feed_id="cbr.reporting_forms.publications", feed_asset_id="form-0409134",
)

F134 = author_source(SeriesSpec(
    id=F134_PUBLICATION.series_id,
    publication=F134_PUBLICATION,
    semantics=Semantics('reporting_period', ('report_date', 'credit_institution', 'form', 'record', 'field'), 'Source-local complete physical evidence; semantic coverage is independently qualified.'),
    commands=MappingProxyType({
        "command.value.encode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:encode"), direct_errors=CODECS_ENCODE),
        "command.value.decode": CommandSpec(MethodRef("stratbox.domains.russia.cbr.codecs:decode"), direct_errors=CODECS_DECODE),
        "command.request.prepare": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"),
            F134_PUBLICATION, Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"),
            F134_PUBLICATION, Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"),
            F134_PUBLICATION, Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"),
            F134_PUBLICATION, Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            SourceRequirement(F134_PUBLICATION.series_id, F134_PUBLICATION.formats, issue_required=F134_PUBLICATION.issue_model == 'dated', feed_id=F134_PUBLICATION.feed_id, feed_asset_id=F134_PUBLICATION.feed_asset_id, locator=F134_PUBLICATION.locator, filename_pattern=F134_PUBLICATION.filename_pattern, publication_kind=F134_PUBLICATION.kind), Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
        "command.observations.validate": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.validation.observations:validate"),
            SourceRequirement(F134_PUBLICATION.series_id, F134_PUBLICATION.formats, issue_required=F134_PUBLICATION.issue_model == 'dated', feed_id=F134_PUBLICATION.feed_id, feed_asset_id=F134_PUBLICATION.feed_asset_id, locator=F134_PUBLICATION.locator, filename_pattern=F134_PUBLICATION.filename_pattern, publication_kind=F134_PUBLICATION.kind), Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         direct_errors=METHODS_VALIDATION_OBSERVATIONS_VALIDATE),
        "command.observations.align": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.alignment.observations:align"),
            MappingRules(F134_PUBLICATION.series_id), Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         direct_errors=METHODS_ALIGNMENT_OBSERVATIONS_ALIGN),
        "command.table.extract": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.tables.reporting_forms.extraction:extract"),
            F134_TABLE, Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_TABLES_REPORTING_FORMS_EXTRACTION_EXTRACT),
        "command.table.interpret": CommandSpec(
            MethodRef("stratbox.domains.russia.cbr.methods.interpretation.reporting_forms:interpret"),
            F134_TABLE, Applicability(source_ids=frozenset({F134_PUBLICATION.series_id})),
         parameters=parameter_contracts(('issue_id', 'period', 'scale', 'unit', 'subject_selection')), direct_errors=METHODS_INTERPRETATION_REPORTING_FORMS_INTERPRET),
    }),
), SourceProfile(
    measurement='explicit_published_measurement_required',
    scientific_scope='Declared DBF geometry and published fields for form 134; per-bank membership is separately qualified.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'Published period, unit and scale are required; no unreviewed financial formula is claimed.'),
    quantities=('stock',),
    expected_members=('form-0409134',),
    references=('banks',),
    status='partial_scope',
    expected_scope='observed_only',
 ))
