"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.russia.rosstat.series.population import POPULATION, OPERATIVE
from stratbox.domains.russia.rosstat.series.regional_industry import REGIONAL_INDUSTRY
from stratbox.domains.russia.rosstat.series.kep2 import KEP2

SERIES = (
    POPULATION, OPERATIVE,
    REGIONAL_INDUSTRY,
    KEP2,
)
