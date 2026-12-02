"""Finite direct declarations; catalog assembly performs no discovery."""
from stratbox.domains.rosstat.series.population import POPULATION
from stratbox.domains.rosstat.series.regional_industry import REGIONAL_INDUSTRY
from stratbox.domains.rosstat.series.kep2 import KEP2

SERIES = (
    POPULATION,
    REGIONAL_INDUSTRY,
    KEP2,
)
