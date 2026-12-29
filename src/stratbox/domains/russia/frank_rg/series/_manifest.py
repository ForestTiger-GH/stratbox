"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.russia.frank_rg.series.express.issuance_cards import FRG_EXPRESS_ISSUANCE_CARDS
from stratbox.domains.russia.frank_rg.series.express.portfolios import FRG_EXPRESS_PORTFOLIOS
from stratbox.domains.russia.frank_rg.series.express.issuance import FRG_EXPRESS_ISSUANCE
from stratbox.domains.russia.frank_rg.series.express.passives import FRG_EXPRESS_PASSIVES
from stratbox.domains.russia.frank_rg.series.express.issuance_weekly import FRG_EXPRESS_ISSUANCE_WEEKLY
from stratbox.domains.russia.frank_rg.series.rbm.portfolios_q import FRG_RBM_PORTFOLIOS_Q
from stratbox.domains.russia.frank_rg.series.rbm.volumes_q import FRG_RBM_VOLUMES_Q
from stratbox.domains.russia.frank_rg.series.rbm.volumes_cards_q import FRG_RBM_VOLUMES_CARDS_Q
from stratbox.domains.russia.frank_rg.series.regional.issuance_cards import FRG_REGIONAL_ISSUANCE_CARDS
from stratbox.domains.russia.frank_rg.series.regional.portfolios import FRG_REGIONAL_PORTFOLIOS
from stratbox.domains.russia.frank_rg.series.regional.issuance import FRG_REGIONAL_ISSUANCE
from stratbox.domains.russia.frank_rg.series.regional.portfolios_mortgage import FRG_REGIONAL_PORTFOLIOS_MORTGAGE
from stratbox.domains.russia.frank_rg.series.regional.issuance_mortgage import FRG_REGIONAL_ISSUANCE_MORTGAGE
from stratbox.domains.russia.frank_rg.series.special.mortgage_refinancing import FRG_SPECIAL_MORTGAGE_REFINANCING

SERIES = (
    FRG_EXPRESS_ISSUANCE_CARDS,
    FRG_EXPRESS_PORTFOLIOS,
    FRG_EXPRESS_ISSUANCE,
    FRG_EXPRESS_PASSIVES,
    FRG_EXPRESS_ISSUANCE_WEEKLY,
    FRG_RBM_PORTFOLIOS_Q,
    FRG_RBM_VOLUMES_Q,
    FRG_RBM_VOLUMES_CARDS_Q,
    FRG_REGIONAL_ISSUANCE_CARDS,
    FRG_REGIONAL_PORTFOLIOS,
    FRG_REGIONAL_ISSUANCE,
    FRG_REGIONAL_PORTFOLIOS_MORTGAGE,
    FRG_REGIONAL_ISSUANCE_MORTGAGE,
    FRG_SPECIAL_MORTGAGE_REFINANCING,
)
