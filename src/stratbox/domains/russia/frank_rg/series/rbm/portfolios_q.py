"""frank rg / series / rbm / portfolios q."""
from stratbox.domains.russia.frank_rg.series._commands import delivery_commands
from stratbox.domains.lifecycle import author_source
from stratbox.domains.russia.frank_rg.series._common import DELIVERED_PROFILE
from stratbox.actions.model.domains import ObservationSemantics, SeriesSpec
from stratbox.domains.russia.frank_rg.common.delivery import DELIVERED_REPORTS
from stratbox.domains.russia.frank_rg.common.delivery_settings import DeliverySettings
from stratbox.domains.russia.frank_rg.common.layouts import TableRules


FRG_RBM_PORTFOLIOS_Q_DELIVERY = DeliverySettings('frg.rbm.portfolios_q')


FRG_RBM_PORTFOLIOS_Q_TABLES = TableRules('frg.rbm.portfolios_q')


FRG_RBM_PORTFOLIOS_Q = author_source(SeriesSpec(id='frg.rbm.portfolios_q', publication=DELIVERED_REPORTS,
    semantics=ObservationSemantics(("metric", "subject_namespace", "subject", "period", "frequency", "perimeter"),
        "Explicit table-declared economic periods; filename identifies the publication only",
        settings={"title": 'Loan portfolios with Q marker', "reviewed_business_layout": False}),
    commands=delivery_commands('frg.rbm.portfolios_q', FRG_RBM_PORTFOLIOS_Q_DELIVERY, FRG_RBM_PORTFOLIOS_Q_TABLES)), DELIVERED_PROFILE)
