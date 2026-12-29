"""Index-only publication monitoring for mineconomy."""
from stratbox.actions.model.domains import CommandSpec, DomainSpec, PublicationSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.lifecycle import SourceProfile, assemble_domain, author_source
from stratbox.domains.russia.mineconomy.common.publications import INDEX_URL, LANDING_URL, SETTINGS, SOURCE_ID, TITLE
from stratbox.domains.russia.mineconomy.errors._manifest import DEFINITIONS
from stratbox.shared.data.publication_indexes import DATE_BASIS

_METHODS = "stratbox.domains.russia.mineconomy.methods.publications:"
PUBLICATION = author_source(PublicationSpec(
    SOURCE_ID, title=TITLE, publisher_id="mineconomy", purpose="observation_only",
    landing_url=LANDING_URL, index_url=INDEX_URL, formats=frozenset({"html"}),
    artifact_category="page", issue_model="dated", settings=SETTINGS,
    commands={
        "command.request.prepare": CommandSpec(MethodRef(_METHODS + "prepare_request"), SETTINGS),
        "command.publication.scan": CommandSpec(MethodRef(_METHODS + "scan"), SETTINGS),
        "command.issue.select": CommandSpec(MethodRef(_METHODS + "select"), SETTINGS),
        "command.source.assess": CommandSpec(MethodRef(_METHODS + "assess"), SETTINGS),
    }),
    SourceProfile(DATE_BASIS, "Publication dates of forecasts and scenario conditions in the section",
        ("Only dated cards in the exposed section are observed.",), status="observed_only"))

DOMAIN = assemble_domain(DomainSpec("mineconomy", common={"publications": {SOURCE_ID: PUBLICATION}},
    series={}, errors=DEFINITIONS))
