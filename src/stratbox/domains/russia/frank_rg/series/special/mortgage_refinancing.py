"""frank rg / series / special / mortgage refinancing."""
from stratbox.domains.russia.frank_rg.series._commands import delivery_commands
from stratbox.domains.lifecycle import author_source
from stratbox.domains.russia.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import ObservationSemantics, SeriesSpec
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY = DeliverySettings('frg.special.mortgage_refinancing')


FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES = TableRules('frg.special.mortgage_refinancing')


FRG_SPECIAL_MORTGAGE_REFINANCING = author_source(SeriesSpec(id='frg.special.mortgage_refinancing', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Mortgage refinancing', "reviewed_business_layout": False}),
    commands=delivery_commands('frg.special.mortgage_refinancing', FRG_SPECIAL_MORTGAGE_REFINANCING_DELIVERY, FRG_SPECIAL_MORTGAGE_REFINANCING_TABLES)), DELIVERED_PROFILE)
