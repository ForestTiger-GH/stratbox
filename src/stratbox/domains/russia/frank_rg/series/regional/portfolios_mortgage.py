"""frank rg / series / regional / portfolios mortgage."""
from stratbox.domains.russia.frank_rg.series._commands import delivery_commands
from stratbox.domains.lifecycle import author_source
from stratbox.domains.russia.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import ObservationSemantics, SeriesSpec
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


FRG_REGIONAL_PORTFOLIOS_MORTGAGE_DELIVERY = DeliverySettings('frg.regional.portfolios_mortgage')


FRG_REGIONAL_PORTFOLIOS_MORTGAGE_TABLES = TableRules('frg.regional.portfolios_mortgage')


FRG_REGIONAL_PORTFOLIOS_MORTGAGE = author_source(SeriesSpec(id='frg.regional.portfolios_mortgage', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional mortgage portfolios', "reviewed_business_layout": False}),
    commands=delivery_commands('frg.regional.portfolios_mortgage', FRG_REGIONAL_PORTFOLIOS_MORTGAGE_DELIVERY, FRG_REGIONAL_PORTFOLIOS_MORTGAGE_TABLES)), DELIVERED_PROFILE)
