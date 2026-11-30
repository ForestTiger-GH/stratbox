"""Caller-selected delivered reports; no automatic publisher web download."""
from stratbox.domains.frank_rg._error_contracts import METHODS_PUBLICATIONS_ASSESS, METHODS_PUBLICATIONS_SCAN, METHODS_PUBLICATIONS_SELECT
from stratbox.actions.model.parameter_profiles import parameter_contracts
from stratbox.actions.model.domains import Applicability, CommandSpec, PublicationSpec
from stratbox.actions.model.methods import MethodRef
from stratbox.domains.frank_rg.methods.publications import DeliverySettings

DELIVERY = DeliverySettings()
DELIVERED_REPORTS = PublicationSpec(
    id="frank_rg.delivered_reports",
    title="Delivered Frank RG workbooks",
    formats=frozenset({"xlsx", "xlsm", "xls", "xlsb"}),
    issue_model="dated", publisher_id="frank_rg", delivery_mode="delivered_inventory",
    artifact_category="workbook", family_ids=("frank_rg.delivered_reports",), settings=DELIVERY,
    commands={
        "command.publication.scan": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:scan"), DELIVERY, Applicability(), parameters=parameter_contracts(('max_items',)), direct_errors=METHODS_PUBLICATIONS_SCAN),
        "command.issue.select": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:select"), DELIVERY, Applicability(), direct_errors=METHODS_PUBLICATIONS_SELECT),
        "command.source.assess": CommandSpec(
            MethodRef("stratbox.domains.frank_rg.methods.publications:assess"), DELIVERY, Applicability(), parameters=parameter_contracts(('comparison_scope',)), direct_errors=METHODS_PUBLICATIONS_ASSESS),
    },
)
