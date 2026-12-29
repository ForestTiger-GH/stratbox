"""Index-only publication monitoring for domrf."""
from stratbox.actions.model.domains import CommandSpec, DomainSpec, PublicationSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import SourceProfile, assemble_domain, author_source
from stratbox.domains.russia.domrf.common.publications import INDEX_URL, LANDING_URL, SETTINGS, SOURCE_ID, TITLE
from stratbox.domains.russia.domrf.errors._manifest import DEFINITIONS
from stratbox.shared.data.publication_indexes import DATE_BASIS

_METHODS = "stratbox.domains.russia.domrf.methods.publications:"
PUBLICATION = author_source(PublicationSpec(
    SOURCE_ID, title=TITLE, publisher_id="domrf", purpose="observation_only",
    landing_url=LANDING_URL, index_url=INDEX_URL, formats=frozenset({"json"}),
    artifact_category="page", issue_model="dated", settings=SETTINGS,
    commands={
        "command.request.prepare": CommandSpec(MethodRef(_METHODS + "prepare_request"), SETTINGS),
        "command.publication.scan": CommandSpec(MethodRef(_METHODS + "scan"), SETTINGS),
        "command.issue.select": CommandSpec(MethodRef(_METHODS + "select"), SETTINGS),
        "command.source.assess": CommandSpec(MethodRef(_METHODS + "assess"), SETTINGS),
    }),
    SourceProfile(DATE_BASIS, "File dates across every returned year of each topic in the unfiltered report archive",
        ("A topic range is a coverage check, never a publication date.",), status="observed_only"))

DOMAIN = assemble_domain(DomainSpec("domrf", common={"publications": {SOURCE_ID: PUBLICATION}},
    series={}, errors=DEFINITIONS))
