"""frank rg / series / regional / portfolios."""
from stratbox.domains.russia.frank_rg.series._commands import delivery_commands
from stratbox.domains.lifecycle import author_source
from stratbox.domains.russia.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import ObservationSemantics, SeriesSpec
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


FRG_REGIONAL_PORTFOLIOS_DELIVERY = DeliverySettings('frg.regional.portfolios')


FRG_REGIONAL_PORTFOLIOS_TABLES = TableRules('frg.regional.portfolios')


FRG_REGIONAL_PORTFOLIOS = author_source(SeriesSpec(id='frg.regional.portfolios', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional loan portfolios', "reviewed_business_layout": False}),
    commands=delivery_commands('frg.regional.portfolios', FRG_REGIONAL_PORTFOLIOS_DELIVERY, FRG_REGIONAL_PORTFOLIOS_TABLES)), DELIVERED_PROFILE)
