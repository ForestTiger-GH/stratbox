"""Caller-selected delivered reports; no automatic publisher web download."""
from stratbox.domains.lifecycle import SourceProfile, author_source
from stratbox.domains.russia.frank_rg.errors.contracts.publications import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, PublicationSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings

DELIVERY = DeliverySettings()

PROFILE = SourceProfile("content_declared_period_separate_from_delivery_and_filename", "Delivered file identity, recognition, preservation and explicit caller-reviewed numerical layouts.", (
    "Recognized file families do not imply reviewed publisher business cell maps.",
    "Filename periods and weekly or quarterly labels are conditional identity evidence only.",
    "Missing local files do not establish absent delivery under failed or incomplete access.",
    "Multiple same-family issues need qualified revision evidence or explicit ambiguity.",
    "Original preservation remains usable when numerical interpretation fails.",
    "Public polling calendars and publication due windows remain unqualified."), status="observed_only")

DELIVERED_REPORTS = author_source(PublicationSpec(
    id="frank_rg.delivered_reports",
    title="Delivered Frank RG workbooks",
    formats=frozenset({"xlsx", "xlsm", "xls", "xlsb"}),
    issue_model="dated", publisher_id="frank_rg", delivery_mode="delivered_inventory",
    artifact_category="workbook", family_ids=("frank_rg.delivered_reports",), settings=DELIVERY,
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.publications.inventory:scan"), DELIVERY, Applicability(), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.publications.selection:select"), DELIVERY, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.russia.frank_rg.methods.publications.assessment:assess"), DELIVERY, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
    },
), PROFILE)
