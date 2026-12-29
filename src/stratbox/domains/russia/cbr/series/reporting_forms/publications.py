"""cbr.reporting_forms.publications source definition and explicit competence scope."""
from stratbox.domains.russia.cbr.errors.bindings.publications import METHODS_PUBLICATIONS_ASSESSMENT_ASSESS, METHODS_MATERIALS_IDENTIFICATION_IDENTIFY, METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST, METHODS_PUBLICATIONS_DISCOVERY_SCAN, METHODS_PUBLICATIONS_SELECTION_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import PublicationSpec, CommandSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.cbr.common.contracts import Publication, SourceRequirement
from stratbox.domains.russia.cbr.common.publications import FORMS_INDEX
from stratbox.domains.lifecycle import SourceProfile, author_source
from ._common import FAMILY_ID
from .f101 import F101_PUBLICATION
from .f102 import F102_PUBLICATION
from .f123 import F123_PUBLICATION
from .f134 import F134_PUBLICATION
from .f135 import F135_PUBLICATION
from .f802 import F802_PUBLICATION
from .f803 import F803_PUBLICATION
from .f805 import F805_PUBLICATION

FORM_PUBLICATIONS = (F101_PUBLICATION, F102_PUBLICATION, F123_PUBLICATION, F134_PUBLICATION,
    F135_PUBLICATION, F802_PUBLICATION, F803_PUBLICATION, F805_PUBLICATION)

PUBLICATIONS_SETTINGS = Publication(
    "cbr.reporting_forms.publications", FAMILY_ID, "Observed reporting-form archives",
    "dated", ("rar", "zip", "dbf"), "forms_index", FORMS_INDEX,
    r"(?P<form>\d{3})-(?P<date>\d{8})\.(?:rar|zip|dbf)", archive_mode="dbf_collection",
    memberships=tuple((item.feed_asset_id, item.series_id) for item in FORM_PUBLICATIONS),
)

PUBLICATIONS = author_source(PublicationSpec(
    id=PUBLICATIONS_SETTINGS.series_id, title=PUBLICATIONS_SETTINGS.title,
    landing_url=FORMS_INDEX, formats=frozenset(PUBLICATIONS_SETTINGS.formats),
    issue_model="dated", publisher_id="cbr", artifact_category="archive",
    family_ids=(FAMILY_ID,), settings=PUBLICATIONS_SETTINGS,
    commands={
        "command.request.prepare": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.publications.requests:prepare_request"), PUBLICATIONS_SETTINGS, direct_errors=METHODS_PUBLICATIONS_REQUESTS_PREPARE_REQUEST),
        "command.publication.scan": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.publications.discovery:scan"), PUBLICATIONS_SETTINGS, parameters=parameter_contracts(('max_links',)), direct_errors=METHODS_PUBLICATIONS_DISCOVERY_SCAN),
        "command.issue.select": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.publications.selection:select"), PUBLICATIONS_SETTINGS, direct_errors=METHODS_PUBLICATIONS_SELECTION_SELECT),
        "command.source.assess": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.publications.assessment:assess"), PUBLICATIONS_SETTINGS, parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESSMENT_ASSESS),
        "command.material.identify": CommandSpec(MethodRef("stratbox.domains.russia.cbr.methods.materials.identification:identify"),
            SourceRequirement(PUBLICATIONS_SETTINGS.series_id, PUBLICATIONS_SETTINGS.formats, True,
                locator=PUBLICATIONS_SETTINGS.locator, filename_pattern=PUBLICATIONS_SETTINGS.filename_pattern, publication_kind=PUBLICATIONS_SETTINGS.kind), parameters=parameter_contracts(('issue_id',)), direct_errors=METHODS_MATERIALS_IDENTIFICATION_IDENTIFY),
    },
), SourceProfile(
    measurement='archive_issue_and_asset_identity_only',
    scientific_scope='Observed reporting-form archives, including raw formats outside reviewed analytical models.',
    limitations=('Public issue absence requires independent closed membership and a current complete observation.', 'No publication due window or authoritative revision ordering is declared for this source.', 'Current reference contents do not prove historical subject or classification membership.', 'The known asset families are alternatives across issues, not a closed mandatory set per issue.'),
    quantities=(),
    expected_members=('form-0409101', 'form-0409102', 'form-0409123', 'form-0409134', 'form-0409135', 'form-0409802', 'form-0409803', 'form-0409805'),
    references=(),
    status='partial_scope',
    expected_scope='observed_only',
 ))
