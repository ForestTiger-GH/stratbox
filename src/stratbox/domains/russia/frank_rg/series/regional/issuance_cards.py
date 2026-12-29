"""frank rg / series / regional / issuance cards."""
from stratbox.domains.russia.frank_rg.series._commands import delivery_commands
from stratbox.domains.lifecycle import author_source
from stratbox.domains.russia.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import ObservationSemantics, SeriesSpec
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


FRG_REGIONAL_ISSUANCE_CARDS_DELIVERY = DeliverySettings('frg.regional.issuance_cards')


FRG_REGIONAL_ISSUANCE_CARDS_TABLES = TableRules('frg.regional.issuance_cards')


FRG_REGIONAL_ISSUANCE_CARDS = author_source(SeriesSpec(id='frg.regional.issuance_cards', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Regional credit card issuance', "reviewed_business_layout": False}),
    commands=delivery_commands('frg.regional.issuance_cards', FRG_REGIONAL_ISSUANCE_CARDS_DELIVERY, FRG_REGIONAL_ISSUANCE_CARDS_TABLES)), DELIVERED_PROFILE)
