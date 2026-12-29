"""frank rg / series / express / issuance weekly."""
from stratbox.domains.russia.frank_rg.series._commands import delivery_commands
from stratbox.domains.lifecycle import author_source
from stratbox.domains.russia.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import ObservationSemantics, SeriesSpec
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


FRG_EXPRESS_ISSUANCE_WEEKLY_DELIVERY = DeliverySettings('frg.express.issuance_weekly')


FRG_EXPRESS_ISSUANCE_WEEKLY_TABLES = TableRules('frg.express.issuance_weekly')


FRG_EXPRESS_ISSUANCE_WEEKLY = author_source(SeriesSpec(id='frg.express.issuance_weekly', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Weekly loan issuance', "reviewed_business_layout": False}),
    commands=delivery_commands('frg.express.issuance_weekly', FRG_EXPRESS_ISSUANCE_WEEKLY_DELIVERY, FRG_EXPRESS_ISSUANCE_WEEKLY_TABLES)), DELIVERED_PROFILE)
