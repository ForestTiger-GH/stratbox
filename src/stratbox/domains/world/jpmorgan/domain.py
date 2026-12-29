"""Index-only publication monitoring for jpmorgan."""
from stratbox.actions.model.domains import CommandSpec, DomainSpec, PublicationSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import SourceProfile, assemble_domain, author_source
from stratbox.domains.world.jpmorgan.common.publications import INDEX_URL, LANDING_URL, SETTINGS, SOURCE_ID, TITLE
from stratbox.domains.world.jpmorgan.errors._manifest import DEFINITIONS
from stratbox.shared.data.publication_indexes import DATE_BASIS

_METHODS = "stratbox.domains.world.jpmorgan.methods.publications:"
PUBLICATION = author_source(PublicationSpec(
    SOURCE_ID, title=TITLE, publisher_id="jpmorgan", purpose="observation_only",
    landing_url=LANDING_URL, index_url=INDEX_URL, formats=frozenset({"json"}),
    artifact_category="page", issue_model="dated", settings=SETTINGS,
    commands={
        "command.request.prepare": CommandSpec(MethodRef(_METHODS + "prepare_request"), SETTINGS),
        "command.publication.scan": CommandSpec(MethodRef(_METHODS + "scan"), SETTINGS),
        "command.issue.select": CommandSpec(MethodRef(_METHODS + "select"), SETTINGS),
        "command.source.assess": CommandSpec(MethodRef(_METHODS + "assess"), SETTINGS),
    }),
    SourceProfile(DATE_BASIS, "Dates visible in the unfiltered Latest research grid",
        ("Featured and explicitly hidden dates are excluded.",), status="observed_only"))

DOMAIN = assemble_domain(DomainSpec("jpmorgan", common={"publications": {SOURCE_ID: PUBLICATION}},
    series={}, errors=DEFINITIONS))
