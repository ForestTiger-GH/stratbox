"""frank rg / series / rbm / volumes cards q."""
from stratbox.domains.russia.frank_rg.series._commands import delivery_commands
from stratbox.domains.lifecycle import author_source
from stratbox.domains.russia.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import ObservationSemantics, SeriesSpec
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


FRG_RBM_VOLUMES_CARDS_Q_DELIVERY = DeliverySettings('frg.rbm.volumes_cards_q')


FRG_RBM_VOLUMES_CARDS_Q_TABLES = TableRules('frg.rbm.volumes_cards_q')


FRG_RBM_VOLUMES_CARDS_Q = author_source(SeriesSpec(id='frg.rbm.volumes_cards_q', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Credit card volumes with Q marker', "reviewed_business_layout": False}),
    commands=delivery_commands('frg.rbm.volumes_cards_q', FRG_RBM_VOLUMES_CARDS_Q_DELIVERY, FRG_RBM_VOLUMES_CARDS_Q_TABLES)), DELIVERED_PROFILE)
